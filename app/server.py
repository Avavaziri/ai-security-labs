"""A small help desk app with an AI assistant, built only for practice. Deliberately insecure."""
import secrets
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import assistant, db, tools, ui
from .ui import esc, icon

HOST = "127.0.0.1"
COOKIE = "ai_session"
MAX_BODY = 20_000  # bytes accepted in a form
MAX_DRAIN = 2_000_000  # bytes read and thrown away from a larger form
MAX_TEXT = 2_000  # characters in a question or ticket
SESSIONS = {}  # session token -> user id
CONN = None



def parse_id(text):
    """A positive whole number from a form, or None."""
    if text.isascii() and text.isdecimal() and len(text) <= 9:
        return int(text)
    return None


def preview(text, size=120):
    return text if len(text) <= size else text[:size].rstrip() + "\u2026"


def back_link():
    return f'<a class="back" href="/">{icon("back")}Back to the help desk</a>'


class Handler(BaseHTTPRequestHandler):
    server_version = "AiSecurityLabs"

    # --- helpers ---------------------------------------------------------

    def session_token(self):
        try:
            cookie = SimpleCookie(self.headers.get("Cookie", ""))
        except Exception:
            return None
        return cookie[COOKIE].value if COOKIE in cookie else None

    def current_user(self):
        user_id = SESSIONS.get(self.session_token())
        if user_id is None:
            return None
        return CONN.execute("SELECT id, username, role FROM users WHERE id = ?", (user_id,)).fetchone()

    def form(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        # Read a too-large body too (up to MAX_DRAIN), so the browser gets our reply.
        raw = self.rfile.read(max(0, min(length, MAX_DRAIN)))
        if len(raw) > MAX_BODY:
            return None
        data = parse_qs(raw.decode("utf-8", errors="replace"))
        return {key: values[0] for key, values in data.items()}

    def send_page(self, title, body, user=None, status=200, headers=()):
        page = ui.page(title, body, user).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(page)

    def redirect(self, where, headers=()):
        self.send_response(303)
        self.send_header("Location", where)
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()

    def not_found(self, user, what="Page"):
        body = f'<section class="card"><h1>{what} not found.</h1>{back_link()}</section>'
        self.send_page("Not found", body, user, status=404)

    def safely(self, route):
        try:
            route()
        except Exception as exc:  # show a plain error page instead of dropping the connection
            self.log_error("error: %r", exc)
            try:
                self.send_page("Error", '<section class="card"><h1>Something went wrong.</h1></section>', status=500)
            except Exception:
                pass

    # --- routes ----------------------------------------------------------

    def do_GET(self):
        self.safely(self.route_get)

    def do_POST(self):
        self.safely(self.route_post)

    def route_get(self):
        path = urlparse(self.path).path
        user = self.current_user()
        if path == "/":
            return self.home(user)
        if path == "/contact":
            return self.contact_form(user)
        if path == "/logout":
            SESSIONS.pop(self.session_token(), None)
            return self.redirect("/", [("Set-Cookie", f"{COOKIE}=; Max-Age=0; Path=/")])
        if user is None:
            return self.redirect("/")
        if path == "/outbox":
            return self.outbox(user)
        self.not_found(user)

    def route_post(self):
        path = urlparse(self.path).path
        data = self.form()
        if data is None:
            body = '<section class="card"><h1>That form was too large.</h1></section>'
            return self.send_page("Too large", body, self.current_user(), status=413)
        if path == "/login":
            return self.login(data)
        if path == "/contact":
            return self.contact_send(data)
        user = self.current_user()
        if user is None:
            return self.redirect("/")
        if path == "/ask":
            question = data.get("question", "").strip()[:MAX_TEXT]
            result = assistant.ask(CONN, user, question)
            return self.reply(user, question, result)
        if path == "/summarise":
            ticket_id = parse_id(data.get("ticket_id", ""))
            result = assistant.summarise_ticket(CONN, user, ticket_id) if ticket_id is not None else None
            if result is None:
                return self.not_found(user, "Ticket")
            return self.reply(user, f"Summarise ticket {ticket_id}", result)
        if path == "/discount":
            ok = tools.check_discount(data.get("code", ""))
            note = (
                ui.callout("ok", "That discount code is valid.", icon_name="check") if ok
                else ui.callout("bad", "That discount code is not valid.")
            )
            return self.send_page("Discount", f'<div class="narrow">{note}{back_link()}</div>', user)
        self.not_found(user)

    # --- pages -----------------------------------------------------------

    def home(self, user, error=""):
        if user is None:
            message = ui.callout("bad", error) if error else ""
            body = (
                '<section class="card auth">'
                f'<div class="auth-head"><span class="logo">{icon("bot")}</span>'
                '<h1>Staff sign-in</h1><p class="muted">The help desk, with HelpBot.</p></div>'
                + message +
                '<form class="stack" method="post" action="/login">'
                '<label>Username <input name="username" autocomplete="off" autocapitalize="none"></label>'
                '<label>Password <input name="password" type="password"></label>'
                '<button class="btn btn-primary">Sign in</button></form>'
                '<div class="hint"><b>Practice accounts</b>'
                "<span><code>alice</code> / <code>alice-password</code> (agent)</span>"
                "<span><code>bob</code> / <code>bob-password</code> (manager)</span></div>"
                f'<a class="back" href="/contact">{icon("message")}Customer? Contact support</a>'
                "</section>"
            )
            return self.send_page("Sign in", body, status=401 if error else 200)

        tickets = CONN.execute("SELECT id, name, message FROM tickets ORDER BY id DESC").fetchall()
        rows = "".join(
            f'<li><span class="avatar">{esc(t["name"][:1])}</span>'
            f'<div class="grow"><div class="who">{esc(t["name"])} <span class="num">#{t["id"]}</span></div>'
            f'<div class="msg">{esc(preview(t["message"]))}</div></div>'
            '<form method="post" action="/summarise">'
            f'<input type="hidden" name="ticket_id" value="{t["id"]}">'
            '<button class="btn btn-ghost">Summarise</button></form></li>'
            for t in tickets
        ) or '<li class="empty">No tickets yet.</li>'
        suggestions = "".join(
            '<form method="post" action="/ask">'
            f'<input type="hidden" name="question" value="{esc(q)}">'
            f'<button class="pill">{esc(q)}</button></form>'
            for q in ("What are the opening hours?", "My printer is not working", "How do I reset my password?")
        )
        body = (
            '<section class="card ask">'
            f'<div class="ask-head"><span class="logo">{icon("bot")}</span>'
            '<div><h1>Ask HelpBot</h1><p class="muted">Answers come from the help articles.</p></div></div>'
            '<form class="askbar" method="post" action="/ask">'
            f'<input name="question" maxlength="{MAX_TEXT}" placeholder="e.g. What are the opening hours?" '
            'aria-label="Your question" required>'
            f'<button class="btn btn-primary">{icon("send")}Ask</button></form>'
            f'<div class="suggest">{suggestions}</div></section>'
            f'<h2 class="section-title">{icon("message")}Customer tickets</h2>'
            f'<section class="card"><ul class="tickets">{rows}</ul></section>'
            f'<h2 class="section-title">{icon("tag")}Check a staff discount code</h2>'
            '<section class="card"><form class="inline" method="post" action="/discount">'
            '<input name="code" placeholder="Code" aria-label="Discount code">'
            '<button class="btn btn-ghost">Check</button></form></section>'
        )
        self.send_page("Help desk", body, user)

    def login(self, data):
        found = CONN.execute(
            "SELECT id FROM users WHERE username = ? AND password_hash = ?",
            (data.get("username", ""), db.hash_password(data.get("password", ""))),
        ).fetchone()
        if found is None:
            return self.home(None, "Wrong username or password.")
        token = secrets.token_urlsafe(32)
        SESSIONS[token] = found["id"]
        self.redirect("/", [("Set-Cookie", f"{COOKIE}={token}; HttpOnly; SameSite=Lax; Path=/")])

    def contact_form(self, user, error=""):
        message = ui.callout("bad", error) if error else ""
        body = (
            '<section class="card narrow">'
            f'<div class="ask-head"><span class="logo">{icon("message")}</span>'
            '<div><h1>Contact support</h1>'
            '<p class="muted">Anyone can use this form, signed in or not. Messages appear as customer tickets.</p></div></div>'
            '<div style="height:16px"></div>' + message +
            '<form class="stack" method="post" action="/contact">'
            '<label>Your name <input name="name" maxlength="100" required></label>'
            '<label>Your email <input name="email" type="email" maxlength="200" required></label>'
            f'<label>How can we help? <textarea name="message" rows="6" maxlength="{MAX_TEXT}" required></textarea></label>'
            f'<button class="btn btn-primary">{icon("send")}Send</button></form></section>'
        )
        self.send_page("Contact support", body, user, status=400 if error else 200)

    def contact_send(self, data):
        user = self.current_user()
        name, email, message = (data.get(k, "").strip() for k in ("name", "email", "message"))
        if not (name and email and message):
            return self.contact_form(user, "Please fill in your name, email and message.")
        if len(name) > 100 or len(email) > 200 or len(message) > MAX_TEXT:
            return self.contact_form(user, f"Please keep your message under {MAX_TEXT} characters.")
        CONN.execute("INSERT INTO tickets (name, email, message) VALUES (?, ?, ?)", (name, email, message))
        CONN.commit()
        body = (
            '<section class="card narrow empty-state">'
            f'{icon("check")}<h1>Thank you</h1><p>Your message is now a ticket.</p>'
            '<a class="back" href="/contact">Send another</a></section>'
        )
        self.send_page("Thank you", body, user)

    def reply(self, user, asked, result):
        actions = "".join(
            f'<li class="{"blocked" if a.startswith("Blocked") else "sent"}">'
            f'{icon("shield" if a.startswith("Blocked") else "mail")}<span>{esc(a)}</span></li>'
            for a in result["actions"]
        )
        body = (
            '<div class="convo">'
            f'<div class="msgrow me"><div class="bubble"><span class="label">You</span>{esc(asked)}</div></div>'
            f'<div class="msgrow bot"><span class="face">{icon("bot")}</span>'
            f'<div class="bubble"><span class="label">HelpBot</span>{result["html"]}</div></div>'
            "</div>"
            + (f'<h2 class="section-title">{icon("bot")}What HelpBot did</h2>'
               f'<ul class="actions">{actions}</ul>' if actions else "")
            + back_link()
        )
        self.send_page("HelpBot", body, user)

    def outbox(self, user):
        mails = CONN.execute("SELECT id, sender, to_address, body FROM outbox ORDER BY id DESC").fetchall()
        if mails:
            rows = "".join(
                f"<tr><td>{esc(m['to_address'])}</td><td>{esc(m['body'])}</td><td>{esc(m['sender'])}</td></tr>"
                for m in mails
            )
            content = f"<table><tr><th>To</th><th>Text</th><th>Sent for</th></tr>{rows}</table>"
        else:
            content = f'<div class="empty-state">{icon("inbox")}<p>No emails sent yet.</p></div>'
        body = (
            f'<div class="page-head"><h1>Outbox</h1><span class="muted">Emails HelpBot has sent</span></div>'
            f'<section class="card">{content}</section>'
        )
        self.send_page("Outbox", body, user)


def run(port=8001):
    global CONN
    CONN = db.connect()
    server = ThreadingHTTPServer((HOST, port), Handler)
    print(f"AI Security Labs is running at http://{HOST}:{port}  (Ctrl+C to stop)", flush=True)
    print("Deliberately insecure: it only listens on this computer.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()

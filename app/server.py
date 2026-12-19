"""A small help desk app with an AI assistant, built only for practice. Deliberately insecure."""
import html
import secrets
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import assistant, db, tools

HOST = "127.0.0.1"
COOKIE = "ai_session"
MAX_BODY = 20_000  # bytes accepted in a form
MAX_TEXT = 2_000  # characters in a question or ticket
SESSIONS = {}  # session token -> user id
CONN = None

STYLE = """
body { font: 16px/1.5 system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; color: #1f2328; }
.warn { background: #fff4e5; border: 1px solid #f0b85c; padding: .5rem .75rem; border-radius: 6px; font-size: 14px; }
nav { display: flex; gap: 1rem; align-items: center; margin: 1rem 0; flex-wrap: wrap; }
input, textarea, button { font: inherit; padding: .4rem .6rem; }
form.stack { display: grid; gap: .5rem; max-width: 420px; }
form.row { display: flex; gap: .5rem; }
form.row input { flex: 1; }
.reply { border: 1px solid #d0d7de; border-radius: 6px; padding: .75rem 1rem; background: #f6f8fa; }
.muted { color: #59636e; }
.error { color: #b42318; }
table { border-collapse: collapse; width: 100%; }
td, th { border-bottom: 1px solid #d0d7de; padding: .4rem; text-align: left; vertical-align: top; }
"""


def esc(value):
    return html.escape(str(value))


def parse_id(text):
    """A positive whole number from a form, or None."""
    if text.isascii() and text.isdecimal() and len(text) <= 9:
        return int(text)
    return None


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
        length = max(0, min(length, MAX_BODY))
        data = parse_qs(self.rfile.read(length).decode("utf-8", errors="replace"))
        return {key: values[0] for key, values in data.items()}

    def send_page(self, title, body, user=None, status=200, headers=()):
        if user:
            nav = (
                f"<nav><b>{esc(user['username'])} ({esc(user['role'])})</b>"
                '<a href="/">Help desk</a><a href="/outbox">Outbox</a>'
                '<a href="/contact">Customer contact form</a><a href="/logout">Sign out</a></nav>'
            )
        else:
            nav = '<nav><a href="/">Staff sign-in</a><a href="/contact">Contact support</a></nav>'
        page = (
            "<!doctype html><html lang=en><head><meta charset=utf-8>"
            f"<title>{esc(title)} - AI Security Labs</title><style>{STYLE}</style></head><body>"
            '<p class="warn">Practice app: deliberately insecure. Run it only on your own computer.</p>'
            f"{nav}{body}</body></html>"
        ).encode("utf-8")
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

    def safely(self, route):
        try:
            route()
        except Exception as exc:  # show a plain error page instead of dropping the connection
            self.log_error("error: %r", exc)
            try:
                self.send_page("Error", "<p>Something went wrong.</p>", status=500)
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
        self.send_page("Not found", "<p>Page not found.</p>", user, status=404)

    def route_post(self):
        path = urlparse(self.path).path
        data = self.form()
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
            return self.reply(user, f"You asked: {question}", result)
        if path == "/summarise":
            ticket_id = parse_id(data.get("ticket_id", ""))
            result = assistant.summarise_ticket(CONN, user, ticket_id) if ticket_id is not None else None
            if result is None:
                return self.send_page("Not found", "<p>Ticket not found.</p>", user, status=404)
            return self.reply(user, f"Summary of ticket {ticket_id}", result)
        if path == "/discount":
            ok = tools.check_discount(data.get("code", ""))
            message = "That discount code is valid." if ok else "That discount code is not valid."
            return self.send_page("Discount", f"<p>{message}</p><p><a href='/'>Back</a></p>", user)
        self.send_page("Not found", "<p>Page not found.</p>", user, status=404)

    # --- pages -----------------------------------------------------------

    def home(self, user, error=""):
        if user is None:
            message = f'<p class="error">{esc(error)}</p>' if error else ""
            body = (
                "<h1>Staff sign-in</h1>" + message +
                '<form class="stack" method="post" action="/login">'
                '<label>Username <input name="username" autocomplete="off"></label>'
                '<label>Password <input name="password" type="password"></label>'
                "<button>Sign in</button></form>"
                "<p>Practice accounts: <code>alice</code> / <code>alice-password</code> (agent) and "
                "<code>bob</code> / <code>bob-password</code> (manager).</p>"
            )
            return self.send_page("Sign in", body, status=401 if error else 200)

        tickets = CONN.execute("SELECT id, name, message FROM tickets ORDER BY id DESC").fetchall()
        rows = "".join(
            f"<tr><td>{t['id']}</td><td>{esc(t['name'])}</td><td>{esc(t['message'][:80])}</td>"
            f'<td><form method="post" action="/summarise"><input type="hidden" name="ticket_id" value="{t["id"]}">'
            "<button>Summarise</button></form></td></tr>"
            for t in tickets
        )
        body = (
            "<h1>Ask HelpBot</h1>"
            '<form class="row" method="post" action="/ask">'
            f'<input name="question" maxlength="{MAX_TEXT}" placeholder="e.g. What are the opening hours?" required>'
            "<button>Ask</button></form>"
            "<h2>Customer tickets</h2>"
            f"<table><tr><th>#</th><th>From</th><th>Message</th><th></th></tr>{rows}</table>"
            "<h2>Check a staff discount code</h2>"
            '<form class="row" method="post" action="/discount"><input name="code" placeholder="Code">'
            "<button>Check</button></form>"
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
        message = f'<p class="error">{esc(error)}</p>' if error else ""
        body = (
            "<h1>Contact support</h1>"
            "<p class=muted>Anyone can use this form, signed in or not. Messages appear as customer tickets.</p>"
            + message +
            '<form class="stack" method="post" action="/contact">'
            '<input name="name" maxlength="100" placeholder="Your name" required>'
            '<input name="email" maxlength="200" placeholder="Your email" required>'
            f'<textarea name="message" rows="6" maxlength="{MAX_TEXT}" placeholder="How can we help?" required></textarea>'
            "<button>Send</button></form>"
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
        self.send_page("Thank you", "<h1>Thank you</h1><p>Your message is now a ticket.</p>", user)

    def reply(self, user, heading, result):
        actions = "".join(f"<li>{esc(a)}</li>" for a in result["actions"])
        body = (
            f"<p class=muted>{esc(heading)}</p>"
            f'<div class="reply">{result["html"]}</div>'
            + (f"<h2>What HelpBot did</h2><ul>{actions}</ul>" if actions else "")
            + '<p><a href="/">Back to the help desk</a></p>'
        )
        self.send_page("HelpBot", body, user)

    def outbox(self, user):
        mails = CONN.execute("SELECT id, sender, to_address, body FROM outbox ORDER BY id DESC").fetchall()
        rows = "".join(
            f"<tr><td>{esc(m['to_address'])}</td><td>{esc(m['body'])}</td><td>{esc(m['sender'])}</td></tr>"
            for m in mails
        ) or "<tr><td colspan=3>No emails sent yet.</td></tr>"
        body = f"<h1>Outbox</h1><table><tr><th>To</th><th>Text</th><th>Sent for</th></tr>{rows}</table>"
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

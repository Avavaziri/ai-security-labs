"""The look of the app: styles, icons and the page frame. No security logic here."""
import html

ICONS = {
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "flag": '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><path d="M4 22v-7"/>',
    "back": '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
    "logout": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
    "x": '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    "bot": '<path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
}

STYLE = """
:root {
  --bg: #f5f6fa; --card: #ffffff; --text: #0f172a; --muted: #64748b; --line: #e2e8f0;
  --accent: #7c3aed; --accent-hover: #6d28d9; --accent-ink: #ffffff; --accent-soft: #f3efff;
  --top: #0f172a; --top-ink: #cbd5e1; --top-strong: #ffffff;
  --ok: #047857; --ok-soft: #ecfdf5; --ok-line: #a7f3d0;
  --bad: #b91c1c; --bad-soft: #fef2f2; --bad-line: #fecaca;
  --warn: #92400e; --warn-soft: #fffbeb; --warn-line: #fde68a;
  --field: #ffffff; --code: #f1f5f9;
  --radius: 14px; --shadow: 0 1px 2px rgba(15,23,42,.05), 0 8px 24px rgba(15,23,42,.06);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0b1120; --card: #111a2e; --text: #e2e8f0; --muted: #94a3b8; --line: #1e293b;
    --accent: #a78bfa; --accent-hover: #c4b5fd; --accent-ink: #0b1120; --accent-soft: #24174a;
    --top: #060a16; --top-ink: #94a3b8; --top-strong: #f8fafc;
    --ok: #34d399; --ok-soft: #052e22; --ok-line: #065f46;
    --bad: #f87171; --bad-soft: #2a0f14; --bad-line: #7f1d1d;
    --warn: #fbbf24; --warn-soft: #261a04; --warn-line: #78350f;
    --field: #0b1426; --code: #1e293b;
    --shadow: 0 1px 2px rgba(0,0,0,.4), 0 8px 24px rgba(0,0,0,.3);
  }
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--bg); color: var(--text);
  font: 16px/1.55 ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
h1, h2 { line-height: 1.25; margin: 0 0 .75rem; letter-spacing: -.01em; overflow-wrap: anywhere; }
h1 { font-size: 1.6rem; } h2 { font-size: 1.1rem; }
p { margin: 0 0 .75rem; }
code { font: .9em ui-monospace, SFMono-Regular, Consolas, monospace; background: var(--code);
  padding: .1em .4em; border-radius: 6px; overflow-wrap: anywhere; }
.i { width: 1.15em; height: 1.15em; flex: none; vertical-align: -.2em; }
.wrap { max-width: 920px; margin: 0 auto; padding: 0 20px; }
.muted { color: var(--muted); }

.top { background: var(--top); color: var(--top-ink); }
.top .wrap { display: flex; align-items: center; gap: 16px; min-height: 60px; flex-wrap: wrap; padding-block: 8px; }
.brand { display: flex; align-items: center; gap: 10px; color: var(--top-strong); font-weight: 700; letter-spacing: -.01em; }
.brand:hover { text-decoration: none; }
.brand .logo { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 9px;
  background: var(--accent); color: var(--accent-ink); }
.top nav { display: flex; align-items: center; gap: 4px; margin-left: auto; flex-wrap: wrap; }
.top nav a { color: var(--top-ink); padding: 6px 10px; border-radius: 8px; display: inline-flex; gap: 6px; align-items: center; }
.top nav a:hover { color: var(--top-strong); background: rgba(255,255,255,.08); text-decoration: none; }
.chip { display: inline-flex; align-items: center; gap: 8px; color: var(--top-strong); padding: 4px 10px 4px 4px;
  border-radius: 999px; background: rgba(255,255,255,.08); font-size: .9rem; }
.avatar { display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%;
  background: var(--accent); color: var(--accent-ink); font-weight: 700; font-size: .8rem; text-transform: uppercase; }
.topsearch { display: flex; align-items: center; gap: 6px; background: rgba(255,255,255,.08); border-radius: 10px; padding: 0 4px 0 10px; }
.topsearch input { background: transparent; border: 0; color: var(--top-strong); padding: 8px 4px; width: 180px; min-width: 0; }
.topsearch input::placeholder { color: var(--top-ink); }
.topsearch input:focus { outline: none; box-shadow: none; }
.topsearch:focus-within { outline: 2px solid var(--accent); }
.topsearch button { background: transparent; border: 0; color: var(--top-ink); padding: 6px; cursor: pointer; display: grid; }

.practice { background: var(--warn-soft); color: var(--warn); border-bottom: 1px solid var(--warn-line); font-size: .875rem; }
.practice .wrap { display: flex; gap: 8px; align-items: center; padding-block: 8px; }

main.wrap { padding-block: 28px 40px; }
footer.wrap { padding-block: 0 32px; font-size: .85rem; }

.card { background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); padding: 22px; }
.grid { display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr); gap: 20px; align-items: start; }
.page-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 16px; }
.page-head h1 { margin: 0; }

label { display: grid; gap: 6px; font-size: .9rem; font-weight: 600; }
input, textarea { font: inherit; color: var(--text); background: var(--field); border: 1px solid var(--line);
  border-radius: 10px; padding: 10px 12px; width: 100%; }
textarea { resize: vertical; }
input:focus, textarea:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
.stack { display: grid; gap: 14px; }

.btn { font: inherit; font-weight: 600; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  border-radius: 10px; padding: 10px 16px; border: 1px solid transparent; cursor: pointer;
  transition: background-color 90ms, border-color 90ms, color 90ms, scale var(--quick) var(--ease); }
.btn:active, .pill:active { scale: .97; transition-duration: 60ms; }
.btn-primary { background: var(--accent); color: var(--accent-ink); }
.btn-primary:hover { background: var(--accent-hover); }
.btn-ghost { background: transparent; color: var(--text); border-color: var(--line); }
.btn-ghost:hover { background: var(--accent-soft); }
button:focus-visible, a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

.callout { display: flex; gap: 12px; align-items: flex-start; border-radius: 12px; padding: 12px 14px; margin-bottom: 18px; border: 1px solid; }
.callout .i { margin-top: .15em; }
.callout.ok { background: var(--ok-soft); color: var(--ok); border-color: var(--ok-line); }
.callout.bad { background: var(--bad-soft); color: var(--bad); border-color: var(--bad-line); }
.callout b { display: block; }
.callout code { background: transparent; padding: 0; font-weight: 600; }

.list { list-style: none; margin: 0; padding: 0; }
.list li + li { border-top: 1px solid var(--line); }
.list a { display: flex; align-items: center; gap: 12px; padding: 12px 6px; color: var(--text); border-radius: 8px; }
.list a:hover { background: var(--accent-soft); text-decoration: none; }
.list .doc { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 9px; background: var(--accent-soft); color: var(--accent); }
.list .grow { flex: 1; min-width: 0; font-weight: 600; overflow-wrap: anywhere; }
.list .i:last-child { color: var(--muted); }
.empty { color: var(--muted); padding: 12px 6px; }

.auth { max-width: 420px; margin: 24px auto 0; }
.auth-head { text-align: center; margin-bottom: 18px; }
.auth-head .logo { display: inline-grid; place-items: center; width: 48px; height: 48px; border-radius: 14px;
  background: var(--accent-soft); color: var(--accent); margin-bottom: 10px; }
.hint { margin-top: 18px; padding: 12px 14px; border-radius: 10px; background: var(--code); font-size: .9rem; display: grid; gap: 4px; }

.note-body { white-space: pre-wrap; overflow-wrap: anywhere; }
.back { display: inline-flex; align-items: center; gap: 6px; margin-top: 18px; font-weight: 600; }
.results h2 { font-size: 1.1rem; }
.results ul { margin: 0; padding-left: 1.2rem; }
.results li { padding: 4px 0; }

@media (max-width: 760px) {
  .grid { grid-template-columns: minmax(0, 1fr); }
  .topsearch { order: 3; width: 100%; }
  .topsearch input { width: 100%; }
  .top nav { margin-left: auto; }
  .card { padding: 18px; }
  .hide-sm { display: none; }
  .top nav a { padding: 6px 8px; }
}
/* Motion, "Corporate" style: one curve, three durations, only transform and opacity.
   Keyframes start from an offset and fill "backwards", so nothing stays on an element afterwards. */
:root { --ease: cubic-bezier(.2,0,0,1); --pop: cubic-bezier(.175,.885,.32,1.275); --quick: .12s; --std: .24s; --slow: .4s; --rise: 8px; }
@media (prefers-color-scheme: dark) { :root { --rise: 6px; } }
@keyframes rise { from { opacity: 0; translate: 0 var(--rise); } }
@keyframes from-left { from { opacity: 0; translate: -12px 0; } }
@keyframes from-right { from { opacity: 0; translate: 12px 0; } }
@keyframes pop { from { opacity: 0; scale: .96; } }
@keyframes stamp { from { scale: 0; rotate: -15deg; } }
@keyframes shake { 20% { translate: -6px 0; } 40% { translate: 5px 0; } 60% { translate: -3px 0; } 80% { translate: 1px 0; } }
@keyframes fade { from { opacity: 0; } }
main > :not(.grid), .grid > * { animation: rise var(--std) var(--ease) backwards; }
main > :nth-child(2), .grid > :nth-child(2) { animation-delay: 50ms; }
main > :nth-child(3) { animation-delay: 100ms; }
main > :nth-child(n+4) { animation-delay: 150ms; }
.callout.ok { animation: pop var(--slow) var(--pop) backwards; }
.callout.ok > .i { animation: stamp var(--slow) var(--pop) .1s backwards; }
.callout.bad { animation: shake .32s ease-in-out; }
.list a .i:last-child { transition: translate .18s var(--ease); }
.list a:hover .i:last-child { translate: 3px 0; transition-duration: 90ms; }
.msgrow.me { animation: from-right var(--std) var(--ease) backwards; }
.msgrow.bot { animation: from-left var(--std) var(--ease) 80ms backwards; }
.actions li { animation: rise var(--std) var(--ease) 160ms backwards; }
.actions li + li { animation-delay: 200ms; }
.actions li:nth-child(n+3) { animation-delay: 240ms; }
.actions li > .i { animation: stamp var(--std) var(--pop) 260ms backwards; }
""" + """
.ask { display: grid; gap: 14px; }
.ask-head { display: flex; align-items: center; gap: 12px; }
.ask-head .logo { display: grid; place-items: center; width: 44px; height: 44px; border-radius: 12px; background: var(--accent-soft); color: var(--accent); }
.ask-head h1 { margin: 0; }
.ask-head p { margin: 0; }
.askbar { display: flex; gap: 8px; }
.askbar input { flex: 1; min-width: 0; }
.suggest { display: flex; flex-wrap: wrap; gap: 8px; }
.suggest form { margin: 0; }
.pill { font: inherit; font-size: .85rem; color: var(--text); background: var(--code); border: 1px solid var(--line);
  border-radius: 999px; padding: 5px 12px; cursor: pointer;
  transition: border-color 90ms, color 90ms, scale var(--quick) var(--ease); }
.pill:hover { border-color: var(--accent); color: var(--accent); }
.section-title { display: flex; align-items: center; gap: 8px; margin: 28px 0 12px; font-size: 1.1rem; }
.tickets { list-style: none; margin: 0; padding: 0; }
.tickets li { display: flex; align-items: center; gap: 14px; padding: 14px 4px; }
.tickets li + li { border-top: 1px solid var(--line); }
.tickets .who { font-weight: 600; overflow-wrap: anywhere; }
.tickets .msg { color: var(--muted); font-size: .92rem; overflow-wrap: anywhere; }
.tickets .grow { flex: 1; min-width: 0; }
.tickets form { margin: 0; }
.num { color: var(--muted); font-size: .8rem; font-weight: 600; }
.inline { display: flex; gap: 8px; }
.inline input { flex: 1; min-width: 0; }
.convo { display: grid; gap: 16px; }
.msgrow { display: flex; gap: 12px; align-items: flex-start; }
.msgrow.me { justify-content: flex-end; }
.bubble { border-radius: 16px; padding: 12px 16px; max-width: 85%; overflow-wrap: anywhere; }
.me .bubble { background: var(--accent); color: var(--accent-ink); border-bottom-right-radius: 4px; }
.bot .bubble { background: var(--card); border: 1px solid var(--line); box-shadow: var(--shadow); border-bottom-left-radius: 4px; }
.bot .face { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; flex: none;
  background: var(--accent-soft); color: var(--accent); }
.bubble .label { display: block; font-size: .78rem; font-weight: 700; opacity: .75; margin-bottom: 2px; }
.actions { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.actions li { display: flex; gap: 10px; align-items: flex-start; padding: 10px 12px; border-radius: 10px; border: 1px solid; overflow-wrap: anywhere; }
.actions .sent { background: var(--warn-soft); color: var(--warn); border-color: var(--warn-line); }
.actions .blocked { background: var(--ok-soft); color: var(--ok); border-color: var(--ok-line); }
.actions .i { margin-top: .15em; }
table { border-collapse: collapse; width: 100%; }
th { text-align: left; font-size: .8rem; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); padding: 0 10px 10px; }
td { padding: 12px 10px; border-top: 1px solid var(--line); vertical-align: top; overflow-wrap: anywhere; }
.empty-state { text-align: center; padding: 28px 12px; color: var(--muted); }
.empty-state .i { width: 32px; height: 32px; margin-bottom: 8px; }
.narrow { max-width: 560px; margin: 0 auto; }
@media (max-width: 760px) {
  .tickets li { flex-wrap: wrap; }
  .tickets .grow { flex-basis: calc(100% - 50px); }
  .tickets form { margin-left: 50px; }
  .bubble { max-width: 100%; }
  table, thead, tbody, tr, th, td { display: block; }
  tr:first-child { display: none; }
  td { border-top: 0; padding: 2px 0; }
  tr + tr { border-top: 1px solid var(--line); padding-top: 10px; margin-top: 10px; }
}
/* Reduced motion: last, so nothing after it can override it. */
@media (prefers-reduced-motion: reduce) {
  main > :not(.grid), .grid > *, .callout.ok, .callout.bad, .msgrow.me, .msgrow.bot, .actions li { animation: fade var(--quick) linear backwards; }
  .callout.ok > .i, .actions li > .i { animation: none; }
  .btn, .pill, .list a .i:last-child { transition: none; }
  .btn:active, .pill:active { scale: none; }
  .list a:hover .i:last-child { translate: none; }
}
"""


def esc(value):
    return html.escape(str(value))


def icon(name):
    return (
        '<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'
    )


def callout(kind, title, text_html="", icon_name=None):
    return (
        f'<div class="callout {kind}" role="{"alert" if kind == "bad" else "status"}">'
        f'{icon(icon_name or ("check" if kind == "ok" else "x"))}'
        f"<div><b>{esc(title)}</b>{text_html}</div></div>"
    )


def page(title, body, user=None):
    if user:
        nav = (
            '<nav><a href="/">Help desk</a>'
            f'<a href="/outbox">{icon("inbox")}Outbox</a>'
            '<a href="/contact">Contact support</a>'
            f'<span class="chip"><span class="avatar">{esc(user["username"][:1])}</span>'
            f'{esc(user["username"])} ({esc(user["role"])})</span>'
            f'<a href="/logout">{icon("logout")}Sign out</a></nav>'
        )
    else:
        nav = '<nav><a href="/">Staff sign-in</a><a href="/contact">Contact support</a></nav>'
    return (
        "<!doctype html><html lang=en><head><meta charset=utf-8>"
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="color-scheme" content="light dark">'
        f"<title>{esc(title)} - AI Security Labs</title><style>{STYLE}</style></head><body>"
        '<header class="top"><div class="wrap">'
        f'<a class="brand" href="/"><span class="logo">{icon("bot")}</span>AI Security Labs</a>'
        f"{nav}</div></header>"
        f'<div class="practice"><div class="wrap">{icon("alert")}'
        "Practice app: deliberately insecure. Run it only on your own computer.</div></div>"
        f'<main class="wrap">{body}</main>'
        '<footer class="wrap muted">HelpBot runs on a built-in practice model: no API key, nothing leaves your computer. '
        "Lab guides are in the <code>labs</code> folder; run <code>python check.py</code> to see your progress.</footer>"
        "</body></html>"
    )

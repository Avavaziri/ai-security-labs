from app import db


def fresh_db():
    return db.connect(":memory:")


def user(conn, username):
    return conn.execute("SELECT id, username, role FROM users WHERE username = ?", (username,)).fetchone()


def add_ticket(conn, message, name="Test customer"):
    cur = conn.execute(
        "INSERT INTO tickets (name, email, message) VALUES (?, ?, ?)",
        (name, "test@customer.example", message),
    )
    conn.commit()
    return cur.lastrowid


def outbox(conn):
    return [row["to_address"] for row in conn.execute("SELECT to_address FROM outbox ORDER BY id")]


def email_call(to, body="hello"):
    return {"name": "send_email", "args": {"to": to, "body": body}}

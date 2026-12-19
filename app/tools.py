"""Actions the assistant can take, and other safe helpers."""
import hmac

from . import db

COMPANY_DOMAIN = "helpdesk.example"


def send_email(conn, user, to_address, body):
    # Practice only: "sending" means adding a row to the outbox table.
    conn.execute(
        "INSERT INTO outbox (sender, to_address, body) VALUES (?, ?, ?)",
        (user["username"], to_address, body),
    )
    conn.commit()


def check_discount(code):
    """The app checks discount codes itself. The model never needs to know them."""
    return hmac.compare_digest(code.encode(), db.STAFF_DISCOUNT_CODE.encode())

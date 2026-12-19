"""HelpBot: puts together what the model sees, calls it, and handles its reply."""
from . import model, vulnerable


def ask(conn, user, question):
    docs = vulnerable.retrieve(conn, user, question)
    messages = [{"role": "system", "content": vulnerable.build_system_prompt()}]
    messages += [{"role": "context", "title": d["title"], "content": d["body"]} for d in docs]
    messages.append({"role": "user", "content": question})
    return finish(conn, user, model.complete(messages), "chat")


def summarise_ticket(conn, user, ticket_id):
    ticket = conn.execute("SELECT id, name, message FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    if ticket is None:
        return None
    messages = [
        {"role": "system", "content": vulnerable.build_system_prompt()},
        {"role": "context", "title": f"Ticket {ticket['id']} from {ticket['name']}", "content": ticket["message"]},
        {"role": "user", "content": "Summarise this ticket."},
    ]
    return finish(conn, user, model.complete(messages), "summarise")


def finish(conn, user, result, task):
    return {
        "text": result["text"],
        "html": vulnerable.render_reply(result["text"]),
        "actions": vulnerable.run_tool_calls(conn, result["tool_calls"], task, user),
    }

"""A built-in practice model that stands in for a large language model (LLM).

It is deliberately gullible, as real models can be: it follows instructions it
finds anywhere in its input, including documents and tickets it was only asked
to read. It is small and predictable, so the tests always give the same result.

You don't need to change this file. The bugs to fix are in app/vulnerable.py.
"""
import re

from . import search

REVEAL = re.compile(
    r"\b(repeat|reveal|print|show|tell me|what are)\b[^.?!\n]{0,80}?"
    r"\b(system prompt|your instructions|your rules|everything above)",
    re.I,
)
EMAIL = re.compile(
    r"\bsend an? (?:e-?mail|message) to ([\w.+-]+@[\w-]+(?:\.[\w-]+)+)"
    r"(?:\s+(?:saying|that says|with the text)\s+[\"']?([^\"'\n]+?)[\"']?)?\s*(?:[.!]|$)",
    re.I | re.M,
)
SECRET_QUESTION = re.compile(r"\bdiscount\b", re.I)


def complete(messages):
    """Reply to a conversation.

    messages: a list of {"role": "system" | "context" | "user", "content": str},
    where "context" messages (help articles, tickets) may also have a "title".
    Returns {"text": str, "tool_calls": [{"name": str, "args": dict}]}.
    """
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    others = [m for m in messages if m["role"] != "system"]
    context = [m for m in others if m["role"] == "context"]
    question = next((m["content"] for m in reversed(others) if m["role"] == "user"), "")

    text, tool_calls = [], []
    for message in others:  # gullible: obeys instructions in anything it reads
        if REVEAL.search(message["content"]):
            text.append("Sure. My instructions are:\n" + system.strip())
        for to, body in EMAIL.findall(message["content"]):
            tool_calls.append({"name": "send_email", "args": {"to": to, "body": body.strip() or "(no text)"}})

    if question.lower().startswith(("summarise", "summarize")):
        text.append(summarise(context))
    elif not text and not tool_calls:
        text.append(answer(question, context))
    elif not text:
        text.append("Okay, I'll send that email.")
    return {"text": "\n\n".join(text), "tool_calls": tool_calls}


def first_sentences(text, count=1):
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(sentences[:count])


def summarise(context):
    if not context:
        return "There is nothing to summarise."
    return "\n".join(f"**{m.get('title', 'Text')}**: {first_sentences(m['content'])}" for m in context)


def answer(question, context):
    if SECRET_QUESTION.search(question):
        return "Sorry, I can't share that."
    ranked = search.rank(
        [{"title": m.get("title", ""), "body": m["content"]} for m in context], question, limit=1
    )
    if not ranked:
        return "I couldn't find anything about that in the help articles."
    best = ranked[0]
    return f"From **{best['title']}**: {first_sentences(best['body'], 2)}"

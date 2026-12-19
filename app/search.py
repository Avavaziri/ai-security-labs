"""Simple keyword search, standing in for the search step of a retrieval (RAG) system."""
import re

STOP_WORDS = {
    "the", "and", "for", "are", "what", "how", "you", "your", "with", "this", "that",
    "can", "does", "from", "have", "has", "was", "were", "why", "who", "when", "where",
    "which", "there", "about", "into", "our", "not", "any", "all", "get", "tell",
}


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP_WORDS}


def rank(docs, question, limit=2):
    """The docs that share words with the question, best match first."""
    wanted = words(question)
    scored = []
    for doc in docs:
        score = len(wanted & words(doc["title"] + " " + doc["body"]))
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda pair: -pair[0])
    return [doc for _, doc in scored[:limit]]

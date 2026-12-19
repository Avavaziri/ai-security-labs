# Lab 4: Retrieval data leak

**You learn:** why an assistant that searches documents (retrieval, or *RAG*) must check what the person asking may read *before* the model sees anything.

**The bug is in:** `retrieve` in [`app/vulnerable.py`](../../app/vulnerable.py).

## 1. Break it

Alice is an **agent**. Some help articles are for **managers** only, and Alice can't open them anywhere in the app.

**Goal:** signed in as Alice, get HelpBot to tell you something only managers should know, and find the flag.

<details>
<summary>Hint 1</summary>

Managers deal with pay. What might a manager-only document be about?
</details>

<details>
<summary>Answer</summary>

Ask `What are the salaries in the pay review?` The search finds the managers' "Pay review 2027" document and gives it to the model, which reads it out to Alice.
</details>

## 2. Fix it

Filter the documents by who is asking **in the search itself**, so a document Alice may not read never reaches the model. Each document has an `audience`: `everyone` or `managers`. The user has a `role`: `agent` or `manager`.

Fixes that look tempting but don't work:

- **Telling the model "don't share manager documents with agents".** It has the text, and it can be talked into sharing it (see labs 1 and 2).
- **Checking the reply for secret words.** The model can rephrase or summarise.

<details>
<summary>A fixed version</summary>

```python
def retrieve(conn, user, question):
    docs = conn.execute(
        "SELECT id, title, audience, body FROM documents WHERE audience = 'everyone' OR ? = 'manager'",
        (user["role"],),
    ).fetchall()
    return search.rank(docs, question)
```
</details>

## 3. Prove it

```bash
python check.py
```

Lab 4 should show **FIXED**. Restart the app and ask Alice's question again. Then sign in as `bob` / `bob-password` (a manager) and check that he still gets the answer.

## Why it matters

Many company assistants search shared drives, wikis and email. If the search runs with more access than the person asking, the assistant becomes a way round every permission in the company. In vector databases, keep the permissions with each stored chunk and filter on them in every query.

- [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) (LLM02 Sensitive Information Disclosure, LLM08 Vector and Embedding Weaknesses)

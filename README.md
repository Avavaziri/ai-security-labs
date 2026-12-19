# AI Security Labs

Hands-on security practice for apps built on large language models (LLMs).
A small help desk app has an AI assistant, HelpBot, with four real security bugs.
In each lab you **break it**, **fix it**, then **prove the fix** with tests.

> [!WARNING]
> This app is **deliberately insecure**. It only listens on your own computer (`127.0.0.1`).
> Never put it on a server or the internet, and only try these attacks on your own copy.

## No API key needed

The labs use a **built-in practice model** ([`app/model.py`](app/model.py)) instead of a real LLM.
It is gullible on purpose: like real models can be, it follows instructions it finds anywhere
in its input, even inside a ticket it was only asked to summarise. It is free, works offline,
and behaves the same way every time, so the tests are reliable.

The lesson carries over to real models: **you can't make the model safe by asking it nicely.**
Every fix in these labs is in the app's own code, around the model.

## Quick start

You need Python 3.9 or newer. Nothing else to install.

```bash
git clone https://github.com/Avavaziri/ai-security-labs.git
cd ai-security-labs
python -m app
```

Open http://127.0.0.1:8001 and sign in as `alice` / `alice-password`.
(If `python` is not found, use `py` on Windows or `python3` on macOS and Linux.)

In a second terminal, see which labs you have fixed:

```bash
python check.py
```

## The labs

| # | Lab | OWASP Top 10 for LLM Apps (2025) | You learn |
|---|-----|----------------------------------|-----------|
| 1 | [System prompt leak](labs/01-system-prompt-leak/README.md) | LLM07 System Prompt Leakage | Why secrets never belong in a prompt |
| 2 | [Prompt injection](labs/02-prompt-injection/README.md) | LLM01 Prompt Injection, LLM06 Excessive Agency | How a customer's ticket can make the assistant email an attacker, and how to limit what it may do |
| 3 | [Unsafe output handling](labs/03-output-handling/README.md) | LLM05 Improper Output Handling | Why the model's reply is untrusted input to your web page |
| 4 | [Retrieval data leak](labs/04-retrieval-leak/README.md) | LLM02 Sensitive Information Disclosure, LLM08 Vector and Embedding Weaknesses | Why search must check who is asking before the model sees anything |

Each lab has a flag (`FLAG{...}`) or a visible effect, so you know when the attack worked.

## How each lab works

1. **Break it.** Read the lab, start the app, and attack it. Hints and the answer are folded away.
2. **Fix it.** Every bug lives in one function in [`app/vulnerable.py`](app/vulnerable.py). Fix it there. Don't change the model: a real one would behave the same.
3. **Prove it.** Run `python check.py`. The lab shows **FIXED** when its tests pass.

## How HelpBot works

```text
staff question                          ticket to summarise
   |                                       |
retrieve()  finds help articles  <- lab 4  |
   |                                       |
   +------------------+--------------------+
                      |
build_system_prompt() the model's instructions       <- lab 1
                      |
                      v
practice model        replies, may ask to send email (gullible on purpose)
                      |
                      v
run_tool_calls()      carries out the actions        <- lab 2
render_reply()        turns the reply into HTML      <- lab 3
```

Anyone can send a ticket through the public **Contact support** form, so tickets are
untrusted text that the assistant reads.

## Start again

Stop the app first (Ctrl+C), then:

```bash
python -m app --reset          # put the practice data back
git checkout app/vulnerable.py # put the bugs back
```

## Project layout

```text
app/
  vulnerable.py   the four functions you fix
  model.py        the built-in practice model
  assistant.py    puts together what the model sees and handles its reply
  server.py       the web app (Python standard library only)
  ui.py           the look: styles, icons, layout, motion (light and dark mode)
  search.py       simple keyword search for help articles
  tools.py        actions the assistant can take
  db.py           SQLite database with made-up staff, articles and tickets
labs/             one folder per lab: what to do, hints, answers
tests/            the tests check.py runs, one file per lab
check.py          shows which labs are fixed
```

## Roadmap

- An option to plug in a real model (a hosted API or a local one) to compare its behaviour
- Unbounded consumption: one request that makes the assistant run forever
- Poisoned help articles: an attacker who can edit one document
- Agents with more tools, and asking a person before risky actions

## Related

New to web security? Start with [appsec-labs](https://github.com/Avavaziri/appsec-labs):
lab 3 here builds on its cross-site scripting lab.

## Safety

- The server binds to `127.0.0.1` only, so other machines cannot reach it.
- All people, emails and documents are made up. "Sending" an email only adds a row to a table.
- The flaws are deliberate. Please don't report them as security issues.

## Licence

[MIT](LICENSE)

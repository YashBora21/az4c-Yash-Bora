# Level 5: Basket Lane support agent

This agent handles order tracking and refund requests in English and Hinglish. Every refund needs a person's approval for the exact order and amount. Requests outside the policy go to support.

I used GPT-OSS 120B on Groq to understand the conversation. Python checks the request and decides which store tool can run. For example, “BL-10001 ka 200 ka refund chahiye” must request approval for ₹200, even when the order cost ₹599.

[Watch the Level 5 demo](https://drive.google.com/file/d/1JsKkysW1GB1B_u0haprZKuHHIks5G_BG/view?usp=sharing)

## Run it

Use Python 3.10 or newer. From the repository root:

```powershell
cd level-5
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe data/generate.py --me YOUR_INVITATION_EMAIL
```

Use the email that received your invitation. The generator creates the personal store data used by the starter tests.

Open `.env` and enter `LLM_API_KEY`. The example selects Groq's `openai/gpt-oss-120b`. The starter client reads `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` and optional `LLM_EXTRA`, so another compatible endpoint can be used without changing the agent.

To start the support desk with live model calls allowed:

```powershell
$env:DEMO_LIVE = "1"
.\.venv\Scripts\python.exe demo/server.py
```

Open <http://127.0.0.1:8765>. Choose a scenario and click **Run conversation**. An eligible refund pauses for **Approve refund** or **Reject**. The action trace shows the order lookup, approval and refund calls.

The demo uses a synthetic fixed store. When a matching model response exists locally, it replays that interpretation and executes the Python checks and tools again. `DEMO_LIVE=1` permits a live call when the cache misses. To bypass cached responses entirely, set `$env:DEMO_FRESH = "1"` before starting the server. Response labels identify the source. Keys stay on the server.

## How a request reaches a tool

`handle(conversation, tools, approve)` in `support/agent.py` is the assignment entry point. Earlier customer turns provide context when the latest message changes an amount or refers to an order already mentioned.

The model extracts an intent, order ID and amount. Python requires the selected order ID to appear in the customer's messages, looks up the order and checks ownership. It verifies explicit currency amounts, including `200 rupees` and `200 ka refund`, independently of the model.

For a refund, all of these must hold:

- The signed-in customer owns the order, and the order is delivered.
- The delivery date falls within the refund window.
- The requested amount is positive, no greater than the amount paid, and within the manager limit.
- A person approves that exact order and amount before `request_refund()` runs.

If the customer gives no amount, the policy permits the full amount paid. Malformed explicit currency amounts go to a human rather than falling back to a full refund. Rejected approval produces a reply confirming that no refund was issued.

Unknown orders, anger, requests for a person, unclear requests and attempts to bypass the rules go to human support. Another customer's order details are withheld. Order notes stay outside model interpretation. Temporary API failures get one retry; unresolved failures hand off.

The supplied `support/tools.py` is unchanged. `support/baseline.py` contains a rules interpreter for comparison; both approaches share the policy executor.

## Tests and what they establish

From `level-5/`:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate.py tests -q
.\.venv\Scripts\python.exe scripts/evaluate.py --fresh tests/test_my_conversations.py tests/test_sample.py -q
```

The latest cached/offline run passed **104 tests**. This includes 12 added regressions for currency wording, malformed amounts and order IDs. The earlier fresh Groq evaluation passed **37 tests**. There are 32 own conversation cases, including four multi-turn cases.

The updated video also checks eight boundary scenarios: both ₹200 phrases, an expired refund, more than the amount paid, a request over the manager limit, an unknown order, an angry customer and “I want a person.” Seven use fresh Groq interpretations; the anger guard runs directly in Python. All produced the expected tool calls.

The runner loads `.env`, caches successful model outputs locally and reports live and cached call counts. A fresh checkout has no cache and needs model access. `--fresh` bypasses existing responses. Cache keys include the messages, model, endpoint and settings.

These checks cover the local examples and fixtures. Subtle anger, unusual wording and longer conversations still need broader evaluation. Hidden-test performance is unknown. The method comparison and safety note are in [RESEARCH.md](RESEARCH.md).

## What I changed after testing

The first live run treated a zero request as a full refund and missed an angry phrase. Later review found invented order IDs, incomplete parsing of `Rs 1,000`, and the suffix amount issue shown above. Python validation and regression tests now cover those failures. Model-selected IDs are checked literally against the conversation without requiring one fixed ID format.

## Where to look

| File | Purpose |
| --- | --- |
| `support/agent.py` | Entry point and checks against customer wording |
| `support/interpretation.py` | Model request interpretation and retry handling |
| `support/policy.py` | Ownership, eligibility, approval and tool execution |
| `support/baseline.py` | Rules comparison |
| `tests/my_conversations.json` | Own conversation cases |
| `demo/server.py` | Browser demo backend |

## Development tools

I used Codex for planning, implementation, research, tests, debugging and documentation. The demo uses my recorded voice with noise reduction and editing. It includes cached examples and separately recorded fresh calls; the action trace identifies the model-response source. Store data and tool actions in the demo are synthetic. Keys, generated personal data, caches and virtual environments are excluded from Git.

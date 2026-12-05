# Basket Lane support agent

My submission for the AZ4C Level 5 challenge. It handles order tracking and refund requests in English and Hinglish, with a human approval step before issuing a refund.

I used GPT-OSS 120B on Groq to interpret the conversation. Python checks the order, applies the refund policy and decides which store tool can run. The supplied `support/tools.py` is unchanged.

[Watch the demo](https://drive.google.com/file/d/1JsKkysW1GB1B_u0haprZKuHHIks5G_BG/view?usp=sharing)

## Run it locally

You need Python 3.10 or newer. From the project directory, create an environment and generate the store data with the email that received your invitation.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
python data/generate.py --me YOUR_INVITATION_EMAIL
```

Copy `.env.example` to `.env` and add your API key. The example uses Groq's `openai/gpt-oss-120b`. The starter client, `llm.py`, reads `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` and `LLM_EXTRA`, so the endpoint and model can be changed without editing the agent.

The evaluation runner loads `.env`. If you call `handle()` from another program, set those environment variables in that process.

## Try the support desk

```powershell
python demo/server.py
```

Open `http://127.0.0.1:8765`. The demo includes tracking, refund approval and rejection, another customer's order, an injection attempt, and a refund amount changed across several messages.

The action trace shows the Python tool calls as they happen. Refund scenarios pause until you click Approve or Reject. The demo uses synthetic orders and recorded model responses when a matching local cache exists. Those responses are excluded from the repository. To allow live model calls with your configured key, start it with `DEMO_LIVE=1`.

```powershell
$env:DEMO_LIVE = "1"
python demo/server.py
```

## How a request is handled

`handle(conversation, tools, approve)` is the assignment entry point. The model extracts the intent, order ID and amount from the conversation history. Python then verifies that the customer mentioned the order and owns it.

For a refund, the order must be delivered and within the refund window. The amount must be positive, within the amount paid, and within the manager limit. An eligible request goes to `approve()` before the refund tool receives the same order and amount.

Unknown orders, unclear requests, suspicious instructions and cases outside the policy go to a human. Rejected approval produces a reply confirming that no refund was issued. Order notes stay outside model interpretation. Temporary model failures get one retry before handoff.

`support/baseline.py` contains the rules interpreter used for comparison. It shares the policy executor with the hybrid agent, which keeps the comparison focused on how each approach understands the request.

## Tests and results

```powershell
python scripts/evaluate.py -q
python scripts/evaluate.py --fresh tests/test_my_conversations.py tests/test_sample.py -q
```

The first command reuses matching local model responses and makes live calls for cache misses. A fresh clone has no cache, so configure a model before running it. The second command bypasses the cache. Both report the number of live and cached requests.

The final local runs passed 92 tests in the full cached/offline suite and 37 tests in a fresh Groq run. There are 32 conversation cases, including four multi-turn cases. The starter tests use the personally generated store data. Fixed-store cases make the policy tests repeatable.

Cache keys include the request messages, model, endpoint, settings and prompt text. `.local/`, `.env`, generated store data and the virtual environment are ignored by Git.

The method comparison, results and safety note are in [RESEARCH.md](RESEARCH.md).

## What needed fixing

The first live run caught two mistakes. The model treated a zero refund request as a full refund and missed an angry customer's wording. I added Python checks for explicit currency amounts and common escalation phrases.

Review also found that an invented order ID could reach execution and that `Rs 1,000` could be read as `Rs 1`. The agent now checks order IDs against the customer's messages and validates the complete currency token. Regression tests cover those cases.

Subtle anger, unusual wording and longer conversations still need broader evaluation. Cached tests check recorded interpretations, while fresh runs check current model behavior. Hidden-test performance is unknown. More adversarial conversations and repeated fresh runs would be my next steps.

## AI use

I used Codex for planning, implementation, research, test cases, debugging and documentation. The demo recording uses my voice, with noise reduction and editing assisted by Codex. The support desk replays recorded model interpretations and runs the Python policy checks and store tools again.

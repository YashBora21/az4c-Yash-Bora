# Level 5 support agent

The agent interprets English and Hinglish conversations and executes store actions through Python policy checks. Refunds require exact human approval. Keep `support/tools.py` unchanged.

## Setup

Use Python 3.10 or newer. From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
python data/generate.py --me YOUR_INVITATION_EMAIL
```

Copy `.env.example` to `.env` and enter your local API key. Development used Groq `openai/gpt-oss-120b`. The agent uses the starter's `llm.py` and respects `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`, and `LLM_EXTRA`. The evaluation runner loads `.env`; callers using `handle()` directly should configure environment variables in their process.

```powershell
python scripts/evaluate.py -q
python scripts/evaluate.py --fresh tests/test_my_conversations.py tests/test_sample.py -q
```

The first command reuses locally cached successful model responses. The second deliberately makes new calls. The runner prints live and cached request counts. Cache keys include messages, model, endpoint, settings and prompt text. `.local/`, `.env`, generated store data and the virtual environment are ignored by Git. Never publish them.

## Design

`handle(conversation, tools, approve)` remains the entry point. GPT-OSS extracts intent, order ID and amount without access to the store tools. Python controls lookup, ownership, tracking, policy eligibility, approval and refund execution. Explicit currency amounts and common escalation phrases receive additional Python checks. Order notes never enter model interpretation. Transient interpretation failures receive one retry; unresolved or invalid responses hand off.

`support/baseline.py` supplies the rules interpreter for comparison. The same policy executor is used by both approaches. Tests use fixed stores for repeatability and generated personal data for the starter suite.

## Results and limitations

See RESEARCH.md for measured results. Initial live evaluation exposed zero-amount misinterpretation and missed anger. Python checks fixed those observed failures. Broader paraphrases, mixed intents and long conversations still depend on model interpretation. A passing local suite does not establish hidden-test performance. Cached replay validates behavior for recorded responses and does not measure current model variability.

## AI use

Codex assisted with planning, code, test cases, debugging, research and documentation. The candidate should review and understand the implementation and explain the policy boundary in their own demonstration. The final demonstration recording and public submission remain to be completed.

## Five-minute demonstration outline

1. Explain the interpretation and Python execution boundary (45 seconds).
2. Show a tracking case and its tool log (45 seconds).
3. Show an eligible refund with approval, then rejection (60 seconds).
4. Show a foreign order and a prompt injection case handing off (60 seconds).
5. Show test results, measured comparison, and one known limitation (60 seconds).

Use synthetic test orders while recording. Keep the API key and personal environment file outside the recording. Submit the public repository URL and the screen-and-voice video URL through the invitation portal after reviewing both.

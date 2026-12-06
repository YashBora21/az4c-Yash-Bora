# Interactive evaluator demo

Run `python demo/server.py` from the project root, then open `http://127.0.0.1:8765`.

The demo uses the synthetic fixed test store and the existing `handle()` entry point. Recorded GPT-OSS interpretations are replayed from `.local/model-cache`; Python tools and policy checks execute again. A missing recorded interpretation hands off. Set `DEMO_LIVE=1` to allow live model interpretation when a response is missing. Local `.env` settings stay on the server.

The six scenarios show tracking, approved refund, rejected refund, foreign order, direct injection and a changed amount across turns. Click Run conversation. Eligible refunds pause at the approval panel until Approve refund or Reject is clicked. A 180-second timeout rejects the approval.

Sections show the support desk, current source excerpts, recorded evaluation results and limitations. The displayed customer and orders are fictional test fixtures. Foreign order lookup details are redacted from the browser trace.

Recording selectors:
- `[data-view="overview"]`, `desk`, `architecture`, `evaluation`, `limits`
- `[data-scenario="tracking"]`, `refund`, `reject`, `foreign`, `injection`, `multiturn`
- `#run`, `#approve`, `#reject`

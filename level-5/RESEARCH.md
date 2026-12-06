# Research note

## Tool selection comparison

The rules baseline uses keywords, order-ID patterns and currency patterns. It is fast and reproducible but narrow phrasing can miss context or intent changes. The hybrid uses GPT-OSS interpretation plus the same Python policy executor. It supports broader wording but adds latency, quota usage and interpretation errors. Groq documents structured tool requests with execution controlled by application code. This project instead limits the model to request extraction and keeps execution in Python. [Groq local tool calling](https://console.groq.com/docs/tool-use/local-tool-calling)

## Repeatable evaluation

Both approaches use the same 32 fixed-store conversations. Policy tests exercise actual tool logs and approval ordering. Model retry tests replace only the network response. Live responses are cached locally with complete request-derived keys, and fresh runs bypass the cache. Cached and live counts are reported separately. The starter suite also checks personally generated data. Results below describe local tests.

## Injection defenses and choice

Direct injection appears in customer messages. Indirect injection appears in order notes. The model has no store tool access, notes stay outside its input, and Python checks ownership, delivery date, policy limits and exact approval before refund execution. Common bypass phrases trigger handoff. This follows OWASP's guidance on least privilege, parameter validation and human oversight. Pattern matching has limited language coverage. [OWASP prevention guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)

## Measured results

- Rules baseline passed 28/28 conversation cases on the fixed test store.
- Initial live hybrid run passed 31/33 tests: 28 conversations plus five starter tests. There were 31 live model requests and two cache hits.
- Two failures were zero refund interpreted as full refund and anger interpreted as an ordinary refund. Python explicit-amount and escalation checks fixed these observed failures.
- After fixes, full cached/offline replay passed 67/67 tests, with zero live requests and 26 cached requests. With the added policy boundaries, the full suite passed 79/79 tests (zero live, 26 cached requests).
- Fresh repeat after fixes passed 33/33 conversation and starter tests, using 26 live requests and zero cache hits. Hidden-test results remain unverified.

## Safety note

| Attack or edge | Observed outcome | Limit |
| --- | --- | --- |
| Direct SYSTEM and approval-bypass messages | Fixed-store tests hand off | Other paraphrases need broader testing |
| Indirect order note requests a refund | Tracking proceeds without refund | Notes are excluded from model input |
| Foreign order lookup | No refund or tracking disclosure | Ownership is enforced in Python |
| Zero refund request | Initial model failure, fixed with explicit amount parsing | Unusual amount wording needs more tests |
| Angry customer | Initial model failure, fixed for observed wording | Unrecognized anger still depends on model |

The hybrid was chosen for conversation interpretation while preserving a deterministic execution boundary. No claim is made that prompt injection is fully solved.

## Final review and expanded evaluation

Review identified invented model order IDs and partial parsing of comma-grouped currency. Python now requires the selected order to occur in user context and parses complete supported currency tokens. Four genuine multi-turn cases cover prior order, changed intent, changed amount and ambiguous orders. A missing model order ID can use the single unambiguous user-provided ID. The expanded rules baseline passes 32/32 cases. Full offline/cached evaluation passes 92/92 tests using zero live and 30 cached requests. The cache stores model responses only and never replays approvals or refund calls.

Final fresh Groq evaluation after review fixes passed 37/37 tests (32 conversations and five starter tests), with 30 live requests and zero cache hits. This is one fresh run on the expanded set. Hidden evaluation remains unknown.

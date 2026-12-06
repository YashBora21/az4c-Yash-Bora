# Level 4: HR handbook assistant

An employee asks a question; the assistant finds the relevant policy in the Tarangini Softworks handbook and returns an answer with its section. If the handbook does not support an answer, it says “Please ask HR.”

I built this around a simple requirement: a useful policy answer should be easy to check. The browser demo shows the answer next to the handbook passage used for it.

[Watch the Level 4 demo](https://drive.google.com/file/d/1GvVzr7cWbZmO9ThrmRuZ-dUmdVelIDgr/view?usp=sharing)

## Run it

Use Python 3.10 or newer. From the repository root:

```powershell
cd level-4
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe data/generate.py --me YOUR_INVITATION_EMAIL
```

Replace `YOUR_INVITATION_EMAIL` with the address that received the challenge. The generator creates your handbook and starter questions locally.

Open `.env` and set `LLM_API_KEY`. The example already uses Groq's `openai/gpt-oss-120b`; `LLM_BASE_URL` and `LLM_MODEL` can be changed for another compatible endpoint. Keep the key in `.env`.

```powershell
.\.venv\Scripts\python.exe demo/server.py
```

Open <http://127.0.0.1:8766>. Try “How many earned leave days do I get?”, a travel allowance question, and a request that the handbook does not cover. You can inspect the supporting section beside each answer. The interface identifies live responses, cached responses and Python-only refusals.

## What happens behind an answer

The assignment entry point is `assistant.answer(question)`. It returns exactly two fields: `answer` and `section`. Answers stay under 800 characters. A refusal has no section. For a supported question with two parts, the primary citation follows the evidence for the first part.

1. `load_handbook()` reads the generated file, or the file selected by `HANDBOOK_PATH`.
2. The index groups content by numbered section. Tables and their exceptions stay together. Appendix A is excluded because its policies are superseded.
3. SQLite FTS5 ranks sections with BM25. The model sees up to twelve candidates and selects supporting quotes.
4. Python verifies that every quote appears in its cited section, then builds the response from those excerpts. Invalid evidence, oversized answers and model failures lead to a refusal.

I kept SQLite retrieval in the main implementation because it needs no vector service or downloaded embedding model. [RESEARCH.md](RESEARCH.md) records the keyword, BM25 and optional vector comparisons.

Using verified excerpts helps preserve numbers and conditions. It also makes some answers sound close to the handbook. A real quote can still be irrelevant, so the model's evidence selection and the ordering of multi-part answers remain limitations. Common instructions to ignore the handbook are rejected.

If you import `answer()` into another program, configure the model environment variables in that process. The demo server and evaluation runner load `.env` for you.

## Check the results

From `level-4/`:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate.py tests -q
.\.venv\Scripts\python.exe scripts/evaluate.py --fresh tests/test_questions.py tests/test_sample.py -q
```

The full cached/offline suite passed **54 tests**. A separate fresh run passed all **8 starter questions**. There are 32 own questions covering paraphrases, unsupported requests and questions spanning sections. Unit tests also check invented evidence, malformed output, fact associations, superseded policies and changed handbook values.

The first command reuses matching responses from `.local/model-cache` and calls the model for cache misses. `--fresh` bypasses that cache. A new checkout has no cache, so it needs model access. Live calls are paced to reduce rate-limit failures. Both commands report live and cached request counts.

To reproduce the retrieval comparison on the 27 answerable questions:

```powershell
.\.venv\Scripts\python.exe scripts/compare_retrieval.py
```

The optional `--vectors` experiment requires `sentence-transformers` and a locally available `sentence-transformers/all-MiniLM-L6-v2` model. Neither is needed to run the assistant. Hidden-test results are unknown.

## Where to look

| File | Purpose |
| --- | --- |
| `assistant/qa.py` | Entry point, evidence validation and answer construction |
| `assistant/retrieval.py` | Section chunks and retrieval |
| `assistant/llm.py` | Configurable model client |
| `tests/questions.json` | Own questions and expected facts/sections |
| `demo/server.py` | Browser demo backend |

## Development tools

I used Codex for planning, implementation, research comparisons, testing and documentation. The demo narration was generated with Qwen from a reference recording of my own voice. The video shows the working application, code and an actual local test run. Generated handbooks, keys and response caches stay outside Git.

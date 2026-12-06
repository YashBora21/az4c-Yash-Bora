# Research

## Chunking and retrieval

I compared whole numbered sections with fixed windows of 80 words and 20 words of overlap. The section chunks preserve a table's headers and rows together with its exceptions. Fixed windows can start under one section and include text from the next, which makes citation assignment less reliable.

The benchmark uses the 27 answerable questions in `tests/questions.json`. It checks whether the first requested section ranks first or appears in the top five. These are retrieval results, separate from end-to-end answer accuracy.

| Method | Correct top 1 | Correct within top 5 |
| --- | --- | --- |
| Section chunks, keyword overlap | 20/27 | 27/27 |
| Section chunks, BM25 | 25/27 | 27/27 |
| Fixed windows, BM25 | 14/27 | 26/27 |
| Section chunks, MiniLM vectors | 25/27 | 27/27 |
| Section chunks, BM25 + vectors with reciprocal-rank fusion | 26/27 | 27/27 |

Keyword search matches terms directly. BM25 also considers term frequency and document length. Dense retrieval uses semantic similarity and can help with paraphrases, while grade names and numbers still need exact evidence. Combining lexical and dense ranks improved top-one retrieval slightly on this set. I chose section chunks and BM25 for the main assistant because top-five recall matched the vector methods here and SQLite avoids an embedding-model download at runtime. The assistant supplies up to twelve ranked sections to the answering model.

## Preventing unsupported answers

Appendix A is removed before retrieval. The model must select exact quotes and section titles from current sections. Python checks these references and returns the verified excerpts under 800 characters. Review caught a weakness in the first implementation: numbers could appear in a quote but be assigned to the wrong fact in the model's summary. Returning excerpts preserves those associations. It also limits how conversational answers can be.

A valid quote can still be irrelevant to the question. Evidence selection and ordering still depend on the model. Missing evidence, malformed output, unsupported questions and model failures return "Please ask HR." Tests cover direct instruction overrides and deliberately fabricated quotes.

## Tests

There are 32 own questions with expected facts and sections, plus the eight generated starter questions. Separate unit tests check alternate handbook values through `HANDBOOK_PATH`, current-policy chunking, invalid model schemas, evidence validation and primary citations. Development used Groq GPT-OSS 120B. Response caching separates repeatable replay from fresh model calls. Initial rapid batches hit account rate limits, so the evaluation runner paces live requests. The final full replay passed 54/54 tests, including all 32 own questions and eight starter questions, using zero live requests and 39 cached responses. A separate fresh starter run passed 8/8 questions with eight live Groq requests and zero cache hits. Own-set measured accuracy was 32/32 on this fixed question set. These results do not establish hidden-test performance.

## Sources

- SQLite documents FTS5 ranking and the BM25 function. [SQLite FTS5](https://www.sqlite.org/fts5.html)
- Sentence Transformers describes dense retrieval and retrieval/reranking pipelines. The vector benchmark used the cached all-MiniLM-L6-v2 model. [Retrieve and rerank](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)
- Anthropic discusses preserving chunk context and combining BM25 with embeddings. [Contextual retrieval](https://www.anthropic.com/research/contextual-retrieval)

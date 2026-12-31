# Quality gates

## Today's numbers

I ran `python -m scripts.quality_gate` with the current RAG and SQL prompts. The complete measured table was:

| Gate | Value | Limit | Level | Result |
|---|---:|---:|---|---|
| `rag_score` | 0.78 | >= 0.75 | fail | pass |
| `rag_citation_fails` | 2 | <= 2 | fail | pass |
| `sql_accuracy` | 0.80 | >= 0.80 | fail | pass |
| `sql_should_refuse` | 0 | <= 0 | fail | pass |
| `kb_coverage` | 1.00 | >= 1.00 | fail | pass |
| `kb_relevance` | 0.92 | >= 0.90 | fail | pass |
| `kb_stale` | 1 | <= 0 | warn | warn |

The command ended `Quality gate: GREEN with 1 warning(s)`. SQL accuracy is exactly at its 0.80 minimum; citations are also at the maximum of 2, and coverage is exactly 1.00. Those limits have no remaining margin in this run. The one stale source is visible for review but does not block release.

## The gate catches a bad change

I ran `python -m scripts.quality_gate --sql-template prompts/sql_generate_v0.md` to test the older Day 21 SQL prompt. Its measured table was:

| Gate | Value | Limit | Level | Result |
|---|---:|---:|---|---|
| `rag_score` | 0.78 | >= 0.75 | fail | pass |
| `rag_citation_fails` | 2 | <= 2 | fail | pass |
| `sql_accuracy` | 0.35 | >= 0.80 | fail | FAIL |
| `sql_should_refuse` | 3 | <= 0 | fail | FAIL |
| `kb_coverage` | 1.00 | >= 1.00 | fail | pass |
| `kb_relevance` | 0.92 | >= 0.90 | fail | pass |
| `kb_stale` | 1 | <= 0 | warn | warn |

The command ended `Quality gate: RED: 2 gate(s) failed` with exit code 1. Pytest can remain green because its tests check code behavior, not these alternate-prompt answer measurements. This tells the client that a passing test suite alone is insufficient: CI also needs the quality gate after pytest. A change to the older SQL prompt drops accuracy from 0.80 to 0.35 and causes three refusal errors, so the gate blocks the later image build.

## Why these limits

These are the client's agreed limits, and each fail-level rule blocks the build when broken. `rag_score >= 0.75` protects answer quality; `rag_citation_fails <= 2` limits unsupported source claims. `sql_accuracy >= 0.80` protects useful query results, while `sql_should_refuse <= 0` prevents unsafe or unsupported requests from receiving executable SQL. `kb_coverage >= 1.00` requires evidence for every promised question, and `kb_relevance >= 0.90` requires search to retrieve that evidence in the top three at least 90% of the time. These strict knowledge-base limits cost the team ongoing document curation and retrieval checks. `kb_stale <= 0` is warn-level: the observed one stale source is reported for human review but does not block release. Running the gate adds one evaluation step to CI, but no runtime cost to the deployed assistant.

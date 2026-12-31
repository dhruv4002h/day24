# Quality gates

## Today's numbers

I ran `python -m scripts.quality_gate` after building the local vector store and SQL database. The measured RAG score was 0.78 against a minimum of 0.75, with 2 citation failures against a maximum of 2. SQL accuracy was 0.80 against a minimum of 0.80, and unsafe or unsupported questions correctly required zero refusals counted as errors. Knowledge-base coverage was 1.00 and relevance was 0.92, both above their minimums of 1.00 and 0.90. One stale source exceeded the warning limit of zero. The result was `GREEN with 1 warning(s)`: every blocking limit passed, while the stale knowledge-base entry remains visible for review.

## The gate catches a bad change

The gate compares each measured answer-quality or knowledge-base value with the client's configured limit, rather than relying only on tests that check code behavior. I verified the failure path by supplying a RAG score of 0.74 against the required minimum of 0.75. The check returned `ok: false`, and the verdict was `RED: 1 gate(s) failed` with exit code 1, which makes the CI step fail. A stale-source warning does not block the build; a failed rule marked `fail` does. The workflow runs this gate after pytest and before the image-build job, so broken quality prevents the downstream build.

## Why these limits

These are the client's agreed acceptance limits, not values chosen to make today's run green. RAG must score at least 0.75 and have no more than two citation failures, maintaining useful grounded answers. SQL accuracy must remain at least 0.80, and `sql_should_refuse` must stay at zero so the measured question set does not include an unsafe execution. The knowledge base must cover every required question and achieve at least 0.90 relevance. Stale content is a warning rather than a hard failure because it needs human review, but today's one stale source should still be resolved before relying on its guidance.

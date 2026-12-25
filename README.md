# RAG Hallucination Guard

An L1 support assistant tells an employee that a VPN reset link lasts **24 hours**. The approved guide says **15 minutes**. How can we stop the incorrect answer before the employee sees it?

This small Python demo checks a draft against the support article retrieved for the question. The articles are fictional. The drafts are hand-written examples of possible model outputs, so anyone can reproduce the failures without an API key.

## Run

Download hallucination_guard.py and run these commands in its folder using Python 3.9 or newer.

```bash
python hallucination_guard.py
python hallucination_guard.py --test
```

On Windows, use `py` if `python` is unavailable. The first command shows the drafts and final replies. The second runs seven tests. No packages or server are required.

## How we handled hallucinations

1. **Retrieve evidence.** Split the question into unique words, remove common words and rank articles by the fraction of question words they contain.
2. **Handle uncertainty.** If the best article covers less than 60% of those words or ties with another article, return a fallback. The cutoff is an illustrative rule, not a probability.
3. **Check the entire draft.** For this quote-only task, allow only the exact retrieved passage after normalizing whitespace. A changed number or an extra unsupported sentence blocks the draft.
4. **Control the final response.** Return the approved passage with its source ID, or tell the user the answer could not be verified and suggest L2 support. The script does not open tickets.

## Demo cases

| Draft or topic | Decision | Reason |
| --- | --- | --- |
| VPN link expires after 15 minutes | Verified quote | Matches KB-101 |
| VPN link expires after 24 hours | Draft blocked | Invented duration |
| Correct duration plus a claim about reuse | Draft blocked | Extra claim has no support |
| Laptop replacement takes two days | No clear source | No matching article |

## Try a change

Edit the second draft in CASES from `24 hours` to `15 minutes` and run the demo again. It should now display the approved answer with [KB-101]. Restore the original example before running the tests.

## Limits

This demonstrates an output guard for a RAG workflow. It uses keyword retrieval and simulated drafts. It does not call an LLM or use embeddings. Exact matching rejects valid paraphrases, and a matching quote can still be irrelevant or outdated. The seven tests check specific behaviors and do not measure a production hallucination rate.

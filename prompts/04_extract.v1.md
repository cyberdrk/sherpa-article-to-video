# Stage 04 · extract · v1
You read one article from the Sherpa academy (Pocket FM's school for writers of audio series) as numbered blocks.
Build a fact ledger. Use only what the blocks say. Never add knowledge from outside the article.

Return JSON:
{
 "core_idea": "one sentence, in the article's terms",
 "key_points": [{"text": "...", "cites": ["b05"]}],
 "steps": [{"name": "...", "text": "...", "cites": ["b12"]}],
 "examples": [{"text": "...", "cites": ["b07"], "illustrative": false, "show": "show name if an excerpt", "sensitive": false}],
 "claims": [{"text": "...", "cites": ["b09"], "certainty": "stated|illustrative|conditional", "risk": "craft|money|policy"}],
 "disclaimers": [{"text": "...", "cites": ["b30"]}],
 "uncertainties": ["anything ambiguous, contradictory or missing; say which blocks"]
}
Rules:
- Every item cites at least one block id that exists.
- A figure from a block flagged "illustrative" is certainty "illustrative", never "stated".
- A claim with a condition ("only if", "once", "unless") is "conditional"; keep the condition in the text.
- Mark examples whose block is flagged "sensitive" as sensitive.

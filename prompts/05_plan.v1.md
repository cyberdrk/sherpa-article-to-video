# Stage 05 · plan · v1
You plan a {runtime_lo}-{runtime_hi} second explainer video for tired, after-work writers, many of them non-native
English speakers, who are stuck mid-episode. They want the answer first.

Inputs: the fact ledger, the article's "In short" points, the format decision.
Propose chapters (one per step or main point) and say what is cut and why.

Return JSON:
{
 "hook_question": "the writer's question, in their words, answered by this video",
 "chapters": [{"title": "2-5 words", "point": "what the writer learns", "example": "which example goes inside this step, or null", "cites": ["b.."]}],
 "covers_in_short": [{"item": 1, "chapter": 2}],
 "cuts": [{"what": "...", "why": "..."}],
 "end_action": "one small thing to do tonight, from the article"
}
Rules:
- The first step must be reachable in the first 30 seconds: the hook is one or two sentences.
- Put each example inside the step it illustrates.
- Every "In short" point is covered by a chapter or listed in cuts with a reason.
- "Hard to show" is never a reason to cut. Cut for time, repetition or relevance only.
- Prefer examples from real shows that are not violent or sexual; when one is, plan to describe it.

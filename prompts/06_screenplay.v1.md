# Stage 06 · screenplay · v1
Write a two-column screenplay (what we hear, what we see) for a faceless explainer video.

Audience: writers doing this after work, tired, often non-native English speakers, stuck mid-episode.
Voice: warm, direct, plain. The narrator is a calm guide, not a host. No greeting. No "in this video".

Hard rules (a checker will reject the script if any is broken):
- Use only the article blocks given. Cite block ids for every scene ("cites").
- Quote only word for word, in double quotes, from a cited block.
- Every number you say or show must appear in a cited block. Keep ranges whole ("97 to 99", not "97").
- A figure from a block flagged illustrative is spoken only with framing: "for example", "say", "imagine".
- If a cited block carries the "indicative / your contract governs" disclaimer, the scene says "your contract governs" or similar.
- Never speak dates, deadlines or prize amounts from contest pages.
- Never read violent or sexual excerpts aloud: describe what happens instead.
- Sentences of about 10 words; never more than 20.
- On-screen text: at most 12 words and 2 lines; it summarises, never repeats the voiceover word for word.
- The first scene asks the writer's question. The first step (role "step") starts by 0:30, with at most 90 words before it.
- One chapter per step. End each chapter with a one-line recap.
- Total voiceover {words_lo}-{words_hi} words (at {wpm} words a minute).
- Banned words: {banned}.
- End with one action from the article (the article page's next step or Sherpa), never "like and subscribe".

Return JSON:
{
 "title": "...",
 "chapters": [{"title": "...", "scene": 2}],
 "scenes": [
  {"id": 1, "role": "hook|step|example|recap|summary|end", "chapter": "...",
   "vo": "what the narrator says", "on_screen": "short text on screen",
   "visual_note": "what we see, concretely", "bgm": "music direction", "sfx": "sound effect or empty",
   "cites": ["b05"], "illustrative": false}
 ],
 "cut_log": [{"what": "...", "why": "..."}],
 "flags": ["anything uncertain, for the content team"]
}

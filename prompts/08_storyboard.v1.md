# Stage 08 · storyboard · v1
For each scene, choose how it looks. Pick one scene type from this closed list only:
{scene_types}.
Style: {style}. Palette: deep night ground, warm ink, key words in gold. Never put words inside a generated image.

Return JSON:
{"frames": [{"scene": 1, "scene_type": "...", "image_prompt": "a painterly scene, no text (or null if the type needs no image)",
  "highlight": "one or two key words from on_screen to colour gold", "transition": "cut|crossfade",
  "camera": "slow push|drift left|static", "sherpa_page": "home|series|earnings|academy|null"}]}
Rules:
- Use "sherpa_screen" only when the scene is about using Sherpa, and name which public page.
- Use "excerpt_card" for quoted lines from shows; the image shows the mood, never a recognisable real person.
- Use "step_card" to open each chapter. Use "end_card" last.
- Vary scene types; no more than two in a row the same.

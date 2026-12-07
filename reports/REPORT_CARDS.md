# Report cards

*Built by `scripts/report_card.py` from the run files. Each line shows the measured value, the target and where the target comes from.*

## Summary

- **Earn: 17 pass, 3 partial, 4 fail, 5 not run.** How do I apply for a Gold contract?
- **Write your episodes: 16 pass, 4 partial, 4 fail, 5 not run.** How to End an Episode So Listeners Tap the Next One
- **Getting started: 13 pass, 6 partial, 5 fail, 5 not run.** Just opened Sherpa? Where to start and where everything is
- **Build characters: 15 pass, 6 partial, 3 fail, 5 not run.** How to write a villain listeners love to hate
- **Grow your audience: 14 pass, 6 partial, 4 fail, 5 not run.** How Pocket FM Decides Who Hears Your Series

## Context

- **Every target has a stated source and reason.** Click any result on the site to see both. Some come from delivery standards or measured references. Others are judgement calls, and the card says which.
- **Partial means it works, below the standard set.** Three partials appear on all five: the reviewer, music and true peak. A second Anthropic model stood in as reviewer, and music is a plain tone made by code.
- **Not run means the step did not run, or the renderer does not make it yet.** Images and the speech-to-text check did not run. Camera moves and transitions are not rendered yet.
- **Three fails appear on all five: pacing, sound effects and chapter markers inside the video.** Pacing is the first thing to fix on the next render.

## Method

- **Four parts a sample.** The screenplay, the storyboard, the video, and what the storyboard specifies but the renderer does not make.
- **Process counted separately.** Rewrites, send-backs, holds and spend, shown without a grade.

## Cards

### Earn: How do I apply for a Gold contract?

**Screenplay**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Length | Pass | 3:12 (9% over the band, inside the 15% tolerance) | 2:00 to 2:56, +/-15% | `config/routing.yaml module band, brief format.runtime_tolerance` |
| First step | Pass | 0:10 | by 0:30 | `brief structure.first_step_by_s` |
| Pace | Pass | 140 words a minute | 135 to 145 | `brief pace.wpm (measured references)` |
| Every scene cites the article | Pass | 15 of 15 scenes | all scenes | `truth layer 1, provenance` |
| Facts confirmed by the local checker | Pass | 93% of 29 factual sentences | 90% or more; the rest go to the reviewer | `config/thresholds.yaml` |
| Reviewer | Partial | same-company model only (outside reviewers out of quota) | two outside reviewers | `brief truth.reviewers` |
| Coverage of the article's key points | Pass | 100% | 80% or more (measured; it does not stop a run) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 6 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 15 words (mean 7.8) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 15 of 15 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 5: diagram, end card, kinetic type, sherpa screen, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: average time on one frame | Fail | 12.8 s (longest 28.5 s); one frame is one scene, with no cuts inside it (not built yet) | 4 to 6 s; up to 9 s is Partial | `brief mean_shot_s (references 3.5 to 8.6 s, vidIQ estimates)` |
| Real Sherpa screens | Pass | 1 live capture(s) used | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

*The storyboard specifies more than this renderer makes. These rows list the difference.*

**Specified vs rendered**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Music | Partial | one plain tone made by code, at a steady level; 15 of 15 frames specify a music cue | a scored track that follows the cues | `events: 'Eleven Music is not wired'; renderer plays one music.wav` |
| Sound effects | Fail | 8 of 15 frames specify one; not built yet: the renderer has no sound-effect step | each specified effect is heard | `agent/10_render/run.py read-set` |
| Camera moves | Not run | 15 of 15 frames specify one; not read by the renderer (it adds its own slow zoom on screens) | each specified move is made | `agent/10_render/run.py read-set` |
| Transitions | Not run | 15 of 15 frames specify one; not read by the renderer (every scene fades in) | each specified transition is used | `agent/10_render/run.py read-set` |
| Screens described but not shown | Fail | 10 of 15 frames (67%) ask for a phone or app screen; a text card was shown instead | none | `storyboard visual_note against scene type` |
| Imagery prompts without a picture | Not run | 10 of 15 frames carry a prompt with no picture made | every prompt becomes a picture | `stage 08c; image accounts out of credit` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 3:12 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.11 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.54 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions file | Pass | captions.srt | present | `package/` |
| Chapters file | Pass | chapters.txt | present | `package/` |
| Chapter markers inside the video | Fail | 0 markers; not built yet: step 11 writes chapters to a separate file and does not embed them in the video | one marker per chapter | `ffprobe -show_chapters` |
| Voice | Pass | elevenlabs (professional voice, calibrated) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | the speech-to-text library failed to load; fixed after the samples | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, shown without a grade.** 13 rewrite rounds. 0 sent back at approval. 2 holds. 17 reviewer objections.
- **Spent: $5.36.** Every attempt is counted.

### Write your episodes: How to End an Episode So Listeners Tap the Next One

**Screenplay**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Length | Pass | 6:14 (inside the band) | 4:00 to 7:00, +/-15% | `config/routing.yaml module band, brief format.runtime_tolerance` |
| First step | Pass | 0:18 | by 0:30 | `brief structure.first_step_by_s` |
| Pace | Partial | 154 words a minute | 135 to 145 | `brief pace.wpm (measured references)` |
| Every scene cites the article | Pass | 22 of 22 scenes | all scenes | `truth layer 1, provenance` |
| Facts confirmed by the local checker | Pass | 95% of 65 factual sentences | 90% or more; the rest go to the reviewer | `config/thresholds.yaml` |
| Reviewer | Partial | same-company model only (outside reviewers out of quota) | two outside reviewers | `brief truth.reviewers` |
| Coverage of the article's key points | Pass | 100% | 80% or more (measured; it does not stop a run) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 6 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 18 words (mean 7.9) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 22 of 22 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 4: diagram, end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: average time on one frame | Fail | 17.0 s (longest 37.3 s); one frame is one scene, with no cuts inside it (not built yet) | 4 to 6 s; up to 9 s is Partial | `brief mean_shot_s (references 3.5 to 8.6 s, vidIQ estimates)` |
| Real Sherpa screens | Pass | not needed for this article | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

*The storyboard specifies more than this renderer makes. These rows list the difference.*

**Specified vs rendered**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Music | Partial | one plain tone made by code, at a steady level; 22 of 22 frames specify a music cue | a scored track that follows the cues | `events: 'Eleven Music is not wired'; renderer plays one music.wav` |
| Sound effects | Fail | 14 of 22 frames specify one; not built yet: the renderer has no sound-effect step | each specified effect is heard | `agent/10_render/run.py read-set` |
| Camera moves | Not run | 22 of 22 frames specify one; not read by the renderer (it adds its own slow zoom on screens) | each specified move is made | `agent/10_render/run.py read-set` |
| Transitions | Not run | 22 of 22 frames specify one; not read by the renderer (every scene fades in) | each specified transition is used | `agent/10_render/run.py read-set` |
| Screens described but not shown | Fail | 6 of 22 frames (27%) ask for a phone or app screen; a text card was shown instead | none | `storyboard visual_note against scene type` |
| Imagery prompts without a picture | Not run | 11 of 22 frames carry a prompt with no picture made | every prompt becomes a picture | `stage 08c; image accounts out of credit` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 6:14 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.09 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.63 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions file | Pass | captions.srt | present | `package/` |
| Chapters file | Pass | chapters.txt | present | `package/` |
| Chapter markers inside the video | Fail | 0 markers; not built yet: step 11 writes chapters to a separate file and does not embed them in the video | one marker per chapter | `ffprobe -show_chapters` |
| Voice | Pass | elevenlabs (professional voice, calibrated) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | the speech-to-text library failed to load; fixed after the samples | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, shown without a grade.** 14 rewrite rounds. 1 sent back at approval. 3 holds. 39 reviewer objections.
- **Spent: $8.15.** Every attempt is counted.

### Getting started: Just opened Sherpa? Where to start and where everything is

**Screenplay**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Length | Pass | 3:07 (6% over the band, inside the 15% tolerance) | 2:00 to 2:56, +/-15% | `config/routing.yaml module band, brief format.runtime_tolerance` |
| First step | Pass | 0:05 | by 0:30 | `brief structure.first_step_by_s` |
| Pace | Partial | 129 words a minute | 135 to 145 | `brief pace.wpm (measured references)` |
| Every scene cites the article | Pass | 18 of 18 scenes | all scenes | `truth layer 1, provenance` |
| Facts confirmed by the local checker | Partial | 82% of 28 factual sentences | 90% or more; the rest go to the reviewer | `config/thresholds.yaml` |
| Reviewer | Partial | same-company model only (outside reviewers out of quota) | two outside reviewers | `brief truth.reviewers` |
| Coverage of the article's key points | Pass | 80% | 80% or more (measured; it does not stop a run) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 8 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 15 words (mean 6.9) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 18 of 18 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 6: before after, chart, diagram, end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: average time on one frame | Fail | 10.4 s (longest 33.6 s); one frame is one scene, with no cuts inside it (not built yet) | 4 to 6 s; up to 9 s is Partial | `brief mean_shot_s (references 3.5 to 8.6 s, vidIQ estimates)` |
| Real Sherpa screens | Fail | none planned in the final storyboard | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

*The storyboard specifies more than this renderer makes. These rows list the difference.*

**Specified vs rendered**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Music | Partial | one plain tone made by code, at a steady level; 18 of 18 frames specify a music cue | a scored track that follows the cues | `events: 'Eleven Music is not wired'; renderer plays one music.wav` |
| Sound effects | Fail | 15 of 18 frames specify one; not built yet: the renderer has no sound-effect step | each specified effect is heard | `agent/10_render/run.py read-set` |
| Camera moves | Not run | 18 of 18 frames specify one; not read by the renderer (it adds its own slow zoom on screens) | each specified move is made | `agent/10_render/run.py read-set` |
| Transitions | Not run | 18 of 18 frames specify one; not read by the renderer (every scene fades in) | each specified transition is used | `agent/10_render/run.py read-set` |
| Screens described but not shown | Fail | 13 of 18 frames (72%) ask for a phone or app screen; a text card was shown instead | none | `storyboard visual_note against scene type` |
| Imagery prompts without a picture | Not run | 11 of 18 frames carry a prompt with no picture made | every prompt becomes a picture | `stage 08c; image accounts out of credit` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 3:07 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.03 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.66 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions file | Pass | captions.srt | present | `package/` |
| Chapters file | Pass | chapters.txt | present | `package/` |
| Chapter markers inside the video | Fail | 0 markers; not built yet: step 11 writes chapters to a separate file and does not embed them in the video | one marker per chapter | `ffprobe -show_chapters` |
| Voice | Partial | kokoro (free voice; the professional voice account ran out) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | the speech-to-text library failed to load; fixed after the samples | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, shown without a grade.** 8 rewrite rounds. 1 sent back at approval. 1 holds. 17 reviewer objections.
- **Spent: $5.31.** Every attempt is counted.

### Build characters: How to write a villain listeners love to hate

**Screenplay**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Length | Pass | 4:33 (1% over the band, inside the 15% tolerance) | 3:45 to 4:30, +/-15% | `config/routing.yaml module band, brief format.runtime_tolerance` |
| First step | Pass | 0:06 | by 0:30 | `brief structure.first_step_by_s` |
| Pace | Partial | 150 words a minute | 135 to 145 | `brief pace.wpm (measured references)` |
| Every scene cites the article | Pass | 17 of 17 scenes | all scenes | `truth layer 1, provenance` |
| Facts confirmed by the local checker | Partial | 86% of 50 factual sentences | 90% or more; the rest go to the reviewer | `config/thresholds.yaml` |
| Reviewer | Partial | same-company model only (outside reviewers out of quota) | two outside reviewers | `brief truth.reviewers` |
| Coverage of the article's key points | Pass | 80% | 80% or more (measured; it does not stop a run) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 5 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 17 words (mean 8.5) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 17 of 17 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 5: chart, diagram, end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: average time on one frame | Fail | 16.1 s (longest 33.1 s); one frame is one scene, with no cuts inside it (not built yet) | 4 to 6 s; up to 9 s is Partial | `brief mean_shot_s (references 3.5 to 8.6 s, vidIQ estimates)` |
| Real Sherpa screens | Pass | not needed for this article | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

*The storyboard specifies more than this renderer makes. These rows list the difference.*

**Specified vs rendered**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Music | Partial | one plain tone made by code, at a steady level; 17 of 17 frames specify a music cue | a scored track that follows the cues | `events: 'Eleven Music is not wired'; renderer plays one music.wav` |
| Sound effects | Fail | 12 of 17 frames specify one; not built yet: the renderer has no sound-effect step | each specified effect is heard | `agent/10_render/run.py read-set` |
| Camera moves | Not run | 17 of 17 frames specify one; not read by the renderer (it adds its own slow zoom on screens) | each specified move is made | `agent/10_render/run.py read-set` |
| Transitions | Not run | 17 of 17 frames specify one; not read by the renderer (every scene fades in) | each specified transition is used | `agent/10_render/run.py read-set` |
| Screens described but not shown | Partial | 4 of 17 frames (24%) ask for a phone or app screen; a text card was shown instead | none | `storyboard visual_note against scene type` |
| Imagery prompts without a picture | Not run | 12 of 17 frames carry a prompt with no picture made | every prompt becomes a picture | `stage 08c; image accounts out of credit` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 4:33 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.1 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.51 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions file | Pass | captions.srt | present | `package/` |
| Chapters file | Pass | chapters.txt | present | `package/` |
| Chapter markers inside the video | Fail | 0 markers; not built yet: step 11 writes chapters to a separate file and does not embed them in the video | one marker per chapter | `ffprobe -show_chapters` |
| Voice | Pass | elevenlabs (professional voice, calibrated) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | the speech-to-text library failed to load; fixed after the samples | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, shown without a grade.** 4 rewrite rounds. 0 sent back at approval. 1 holds. 15 reviewer objections.
- **Spent: $4.54.** Every attempt is counted.

### Grow your audience: How Pocket FM Decides Who Hears Your Series

**Screenplay**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Length | Pass | 3:50 (6% over the band, inside the 15% tolerance) | 2:30 to 3:37, +/-15% | `config/routing.yaml module band, brief format.runtime_tolerance` |
| First step | Pass | 0:10 | by 0:30 | `brief structure.first_step_by_s` |
| Pace | Pass | 136 words a minute | 135 to 145 | `brief pace.wpm (measured references)` |
| Every scene cites the article | Pass | 13 of 13 scenes | all scenes | `truth layer 1, provenance` |
| Facts confirmed by the local checker | Partial | 88% of 33 factual sentences | 90% or more; the rest go to the reviewer | `config/thresholds.yaml` |
| Reviewer | Partial | same-company model only (outside reviewers out of quota) | two outside reviewers | `brief truth.reviewers` |
| Coverage of the article's key points | Pass | 100% | 80% or more (measured; it does not stop a run) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 6 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 17 words (mean 9.2) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 13 of 13 frames | all frames | `storyboard.json` |
| Variety of scene types | Partial | 3: end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: average time on one frame | Fail | 17.7 s (longest 36.8 s); one frame is one scene, with no cuts inside it (not built yet) | 4 to 6 s; up to 9 s is Partial | `brief mean_shot_s (references 3.5 to 8.6 s, vidIQ estimates)` |
| Real Sherpa screens | Pass | not needed for this article | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

*The storyboard specifies more than this renderer makes. These rows list the difference.*

**Specified vs rendered**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Music | Partial | one plain tone made by code, at a steady level; 13 of 13 frames specify a music cue | a scored track that follows the cues | `events: 'Eleven Music is not wired'; renderer plays one music.wav` |
| Sound effects | Fail | 11 of 13 frames specify one; not built yet: the renderer has no sound-effect step | each specified effect is heard | `agent/10_render/run.py read-set` |
| Camera moves | Not run | 13 of 13 frames specify one; not read by the renderer (it adds its own slow zoom on screens) | each specified move is made | `agent/10_render/run.py read-set` |
| Transitions | Not run | 13 of 13 frames specify one; not read by the renderer (every scene fades in) | each specified transition is used | `agent/10_render/run.py read-set` |
| Screens described but not shown | Fail | 4 of 13 frames (31%) ask for a phone or app screen; a text card was shown instead | none | `storyboard visual_note against scene type` |
| Imagery prompts without a picture | Not run | 10 of 13 frames carry a prompt with no picture made | every prompt becomes a picture | `stage 08c; image accounts out of credit` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 3:50 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.03 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.82 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions file | Pass | captions.srt | present | `package/` |
| Chapters file | Pass | chapters.txt | present | `package/` |
| Chapter markers inside the video | Fail | 0 markers; not built yet: step 11 writes chapters to a separate file and does not embed them in the video | one marker per chapter | `ffprobe -show_chapters` |
| Voice | Partial | kokoro (free voice; the professional voice account ran out) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | the speech-to-text library failed to load; fixed after the samples | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, shown without a grade.** 12 rewrite rounds. 1 sent back at approval. 3 holds. 17 reviewer objections.
- **Spent: $4.95.** Every attempt is counted.


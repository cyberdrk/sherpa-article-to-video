# Report cards

*Built by `scripts/report_card.py` from the run files. Each line shows the measured value, the target and where the target comes from.*

## The answer

- **Earn: 16 pass, 3 partial, 0 fail, 2 not run.** How do I apply for a Gold contract?
- **Write your episodes: 15 pass, 3 partial, 1 fail, 2 not run.** How to End an Episode So Listeners Tap the Next One
- **Getting started: 13 pass, 5 partial, 1 fail, 2 not run.** Just opened Sherpa? Where to start and where everything is
- **Build characters: 14 pass, 4 partial, 1 fail, 2 not run.** How to write a villain listeners love to hate
- **Grow your audience: 13 pass, 5 partial, 1 fail, 2 not run.** How Pocket FM Decides Who Hears Your Series

## The context

- **Every target comes from the brief or a measured reference.** No grade is a matter of taste.
- **Partial means it works, below the standard set.** The commonest reasons are the reviewer fallback and the free voice.
- **Not run means the step was skipped.** Images and the speech-to-text check did not run on these samples.
- **The commonest fail is pacing.** It is the first thing to fix on the next render.

## What I did

- **I graded three things per sample.** The screenplay, the storyboard and the finished video.
- **I counted the process separately.** Rewrites, send-backs, holds and spend are shown, not graded.

## How it worked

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
| Coverage of the article's key points | Pass | 100% | 80% or more (measured, not gated) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 6 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 15 words (mean 7.8) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 15 of 15 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 5: diagram, end card, kinetic type, sherpa screen, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: median frame length | Partial | 9.7 s (longest 28.5 s); one frame is one scene, with no cuts inside it | 9 s or less | `reference shot lengths 3.5 to 8.6 s (vidIQ)` |
| Real Sherpa screens | Pass | 1 live capture(s) used | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 3:12 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.11 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.54 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions and chapters files | Pass | captions.srt and chapters.txt | both present | `package/` |
| Voice | Pass | elevenlabs (professional voice, calibrated) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | not run | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, not graded.** 13 rewrite rounds. 0 sent back by a person. 2 holds. 17 reviewer objections.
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
| Coverage of the article's key points | Pass | 100% | 80% or more (measured, not gated) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 6 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 18 words (mean 7.9) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 22 of 22 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 4: diagram, end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: median frame length | Fail | 14.6 s (longest 37.3 s); one frame is one scene, with no cuts inside it | 9 s or less | `reference shot lengths 3.5 to 8.6 s (vidIQ)` |
| Real Sherpa screens | Pass | not needed for this article | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 6:14 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.09 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.63 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions and chapters files | Pass | captions.srt and chapters.txt | both present | `package/` |
| Voice | Pass | elevenlabs (professional voice, calibrated) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | not run | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, not graded.** 14 rewrite rounds. 1 sent back by a person. 3 holds. 39 reviewer objections.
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
| Coverage of the article's key points | Pass | 80% | 80% or more (measured, not gated) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 8 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 15 words (mean 6.9) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 18 of 18 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 6: before after, chart, diagram, end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: median frame length | Pass | 8.1 s (longest 33.6 s); one frame is one scene, with no cuts inside it | 9 s or less | `reference shot lengths 3.5 to 8.6 s (vidIQ)` |
| Real Sherpa screens | Fail | none planned in the final storyboard | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 3:07 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.03 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.66 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions and chapters files | Pass | captions.srt and chapters.txt | both present | `package/` |
| Voice | Partial | kokoro (free voice; the professional voice account ran out) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | not run | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, not graded.** 8 rewrite rounds. 1 sent back by a person. 1 holds. 17 reviewer objections.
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
| Coverage of the article's key points | Pass | 80% | 80% or more (measured, not gated) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 5 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 17 words (mean 8.5) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 17 of 17 frames | all frames | `storyboard.json` |
| Variety of scene types | Pass | 5: chart, diagram, end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: median frame length | Fail | 18.0 s (longest 33.1 s); one frame is one scene, with no cuts inside it | 9 s or less | `reference shot lengths 3.5 to 8.6 s (vidIQ)` |
| Real Sherpa screens | Pass | not needed for this article | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 4:33 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.1 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.51 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions and chapters files | Pass | captions.srt and chapters.txt | both present | `package/` |
| Voice | Pass | elevenlabs (professional voice, calibrated) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | not run | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, not graded.** 4 rewrite rounds. 0 sent back by a person. 1 holds. 15 reviewer objections.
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
| Coverage of the article's key points | Pass | 100% | 80% or more (measured, not gated) | `agent/07_verify/checks.coverage` |
| Chapters | Pass | 6 | 3 or more | `brief: chapters always` |
| Longest sentence | Pass | 17 words (mean 9.2) | 20 words or fewer | `code check sentence_length` |

**Storyboard**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Every frame maps to a script scene | Pass | 13 of 13 frames | all frames | `storyboard.json` |
| Variety of scene types | Partial | 3: end card, kinetic type, step card | 4 or more | `style_bible.yaml scene types` |
| Pacing: median frame length | Fail | 15.3 s (longest 36.8 s); one frame is one scene, with no cuts inside it | 9 s or less | `reference shot lengths 3.5 to 8.6 s (vidIQ)` |
| Real Sherpa screens | Pass | not needed for this article | used where the article needs the product | `picture.mocked_screens: never` |
| Generated pictures | Not run | 0 used; image accounts were out of credit | illustrations chosen by a critic | `stage 08c` |

**Video**

| Check | Result | Measured | Target | Source |
|---|---|---|---|---|
| Format | Pass | 1920 by 1080, 30 fps, h264 and aac, 3:50 | 1920 by 1080, H.264 and AAC | `ffprobe` |
| Loudness | Pass | -14.03 LUFS | -14 LUFS, +/-1 | `brief sound.loudness_lufs` |
| True peak | Partial | -0.82 dBTP | -1 dBTP or lower | `brief sound.true_peak_dbtp` |
| Captions and chapters files | Pass | captions.srt and chapters.txt | both present | `package/` |
| Voice | Partial | kokoro (free voice; the professional voice account ran out) | professional voice, calibrated pace | `brief voice` |
| Speech-to-text check | Not run | not run | word error 9% or less | `stage 11` |
| A person approved the final cut | Pass | approved by dipti (delegated), tied to this exact script | approved, same script | `runs/<id>/approvals/final_cut.json` |

- **Process, not graded.** 12 rewrite rounds. 1 sent back by a person. 3 holds. 17 reviewer objections.
- **Spent: $4.95.** Every attempt is counted.


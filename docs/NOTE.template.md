# Article to Video

*Prepared for Pocket FM by Dipti Kulkarni. Updated 15 December 2026. About 12 minutes to read. Figures are counted from the run folders; estimates are labelled.*

## Summary

- **Goal: more earning authors.** Writers who reach 50,000 words and sign for Gold. Leading metric: the next episode published within 7 days of watching.
- **Turns any Sherpa academy article into a cited script, a storyboard and a video.** Five samples, one per module, 3:07 to 6:14.
- **Every fact is checked against the article.** Each scene cites numbered blocks of the article. Code and a second model check each sentence. A person approves the script before any voice or picture is made.
- **${COST_PER_VIDEO} a video, every retry included.** A freelancer charges at least $3,500 for 3.5 minutes.
- **First useful step at {FIRST_STEP_MEDIAN}, the median of the five.** Pocket FM's current cliffhanger video takes 3:24.
- **The samples are voiced animatics.** Script, on-screen text and layouts are rendered. Camera moves, sound effects and illustrations are planned in the storyboard and not yet rendered.

## Context

Writers stuck mid-episode leave the academy for YouTube, where nothing teaches Pocket FM's format. Pocket FM needs a video for each article. It must never contradict the article, and must be cheap to remake.

| Question | Answer |
|---|---|
| Who | Sherpa writers: genre fiction after a day job, often not native English speakers |
| Evidence | Pocket FM's cliffhanger video: 411 views in 15 months. "How to write a cliffhanger": under 750 YouTube searches a month |
| So | The video sits on the article page and teaches one skill in 3 to 4 minutes |
| Constraint | Trust first: a wrong payout figure costs writers' trust. Cost second: articles change |
| Decision it unblocks | Whether to make videos for all 58 articles, and with which rules |
| Metric | Earning authors. Leading: next episode within 7 days of watching |

**The equation.**

```
earning authors = visitors
                × play rate
                × completion
                × next episode within 7 days
                × reach 50,000 words and sign
```

| Term | What the build controls |
|---|---|
| Article visitors | Nothing |
| Play rate | Title and first frame |
| Completion | Length of 3 to 4 minutes, pace, first step by 0:30 |
| Next episode within 7 days | One skill, true to the article, with a worked example |
| 50,000 words and Gold | The Gold contract video |

The academy needs 55 videos: 58 articles, four short reads get an image, one long article runs in two parts.

## Reference videos

Six public videos set 15 of the {N_SETTINGS} settings: pace, first step, shot length, text on screen, music and ending. They were scored, picked and measured once, on 2 and 3 December, with vidIQ.

### How candidates were scored

| Criterion | Weight | Measured by |
|---|---|---|
| Demand | 25% | vidIQ outlier score: views against the channel's usual |
| Format fit | 25% | Faceless, narrated, illustrated, teaches a craft |
| Audience fit | 20% | Judged by eye; each rejection logged |
| Length fit | 15% | Close to 3 to 4 minutes |
| Chapters | 15% | Has chapter markers |

The weights are judgement calls.

### The six picks

| Role | Video | Rule it set |
|---|---|---|
| Format | [TED-Ed, "What makes a hero?"](https://www.youtube.com/watch?v=Hhk4N9A0oCA) | 137 words a minute; sentences of about 10 words |
| Audience | [Jed Herne, "5 Steps to Write Fantasy Villains"](https://www.youtube.com/watch?v=1P89UHMgmn4) | First step at 0:16, after 56 words |
| Structure | [Bookfox, "9 First Chapter Strategies"](https://www.youtube.com/watch?v=w9_4CVLvydQ) | First step at 0:14; one chapter per tip |
| Recaps | [StudioBinder, "Writing Great Villains"](https://www.youtube.com/watch?v=4ZOEPpjll0U) | Example, explanation, then a one-line recap |
| House style | [Pocket Creators, "Writing a Fantasy to Hook Listeners"](https://www.youtube.com/watch?v=2Z9cOi6c-ms) | Palette, and key words highlighted |
| Baseline | [Pocket Creators, "8 Tips for Writing Cliffhangers"](https://www.youtube.com/watch?v=Vx8M3kjQVpY) | First tip at 3:24, after 453 words |

### Measured, and the setting it produced

| Metric | Finding | Setting |
|---|---|---|
| Words a minute | TED-Ed 137; Pocket FM 132 | 135 to 145 |
| Time to first step | Bookfox 0:14; Jed Herne 0:16; Pocket FM 3:24 | By 0:30 |
| Shot length | 3.5 to 8.6 seconds (est.) | 4 to 6 seconds |
| Text on screen | 40% to 90% of the time (est.) | 60% to 80%, at most 12 words |
| Ending | All four end on "subscribe" | One action: the article's next step |

Word counts come from vidIQ transcripts. Estimates are from vidIQ's video model: YouTube blocks downloads from GitHub's machines, so no frame was counted. Each metric sets a value the agent controls and anyone can re-measure.

### Metrics not used

| Metric | Why not |
|---|---|
| Audience retention curve | Private to the channel owner. The first metric to add with Pocket FM's data |
| Average view duration | Private to the owner |
| Thumbnail click-through rate | Private, and measures packaging |
| Raw views | Rewards big channels; the outlier score corrects for size |

## Product metrics

One metric a phase says whether it did its job. Measured on the five samples.

| Phase | Metric | Measured | Target and source |
|---|---|---|---|
| Read | Paragraphs captured; tab count matches the page | 58 articles logged | 100%: a missed paragraph cannot be cited |
| Plan | Every figure listed; length band chosen | $0.37 a video | Band per module, from "3 to 4 minutes" |
| Write | Time to first step; length | First step at 0:05 to 0:18; every length inside its band plus 15% | By 0:30, from the references |
| Check | Factual sentences confirmed by the fact-checker | 82% to 95%; 105 reviewer objections, each rewritten | 90%, uncalibrated; 3 of 5 below |
| Make | Loudness; shot length | All five at -14 LUFS; frames hold 10 to 18 seconds | -14 LUFS, the platform standard; shots 4 to 6 seconds |
| Publish | Report card, 29 checks | 13 to 17 Pass, 3 to 5 Fail, 5 Not run | Every row shown |

| Whole run | Value |
|---|---|
| Cost a video | ${COST_PER_VIDEO}, every retry included |
| Approvals a run | 3.4 |
| Holds | 10 across the five samples |
| Human minutes a video | Not measured yet |
| Freshness | Article fingerprint stored a run |

## Result metrics

**North star: earning authors.** Writers who reach 50,000 words, apply for Gold and sign. Pocket FM confirmed this outcome on the 3 December call.

| Viewpoint | Metrics | Type |
|---|---|---|
| Writer | Play rate; completion; next episode within 7 days; week-4 retention | Leading to primary |
| Listener | Episode-to-episode continuation; D7 retention of new listeners, on watchers' series against matched writers | Lagging |
| Pocket FM | Incremental earning authors; cost an activated writer; cost a published minute | Decision |
| Guardrails | Article helpfulness vote; support questions | Guard |

**The test.**

1. **Unit:** writers, randomised, so each writer always sees the same version.
2. **Arms:** article with video against article alone, 50/50, on the five sample articles.
3. **Primary metric:** next episode published within 7 days of opening the article.
4. **Size:** about 3,700 writers an arm to detect 3 points on a 30% base (est.).
5. **Read-out:** 4 weeks. Earning authors follow over months.

## Other metrics and gaps

| Alternative | Why second best |
|---|---|
| Video views | Measures reach; a video can be watched and change nothing |
| Watch time | Rewards long videos; writers want the fix fast |
| Sherpa sign-ups | Academy readers have already signed up |
| Helpfulness vote alone | Self-reported; kept as a guardrail |
| Revenue from writers' series | Months of lag and many causes; read at 6 months |

| Gap | Fix |
|---|---|
| No writer has seen a video | Watch the five end to end, then run the test |
| Outside review never ran: both accounts had no credit | Add credit, then set `require_independent_review` to true |
| The 90% fact-check floor is uncalibrated | Calibrate on known good and bad scripts |
| Pacing fails on all five | Cut inside scenes at render |
| The $75 cap resets at each approval pause | Save the spend counter between pauses |
| No record of why a run stopped | Write a stop reason on every exit |

## Pipeline

Step details: [How it works](how.html#pipeline).

## Decisions

Ten decisions. "Undo" says how hard each is to reverse later: four are hard, so they got the most thought.

{DECISIONS_TABLE}

**Settings.** Every rule a video follows is one of {N_SETTINGS} settings in `config/brief.yaml`. Each names its source and reason.

{SETTINGS_TABLE}

- **Brand.** Only the Sherpa logo, as Pocket FM asked.
- **Music.** Eleven Music is chosen and not connected yet. The samples carry a plain background tone made by code.

## Learning loop

The agent improves by changing its written rules. No model's weights are retrained; the build calls Claude and the others as they are.

| Source | What it changes | Example |
|---|---|---|
| Reference videos, before the build | 15 settings | Pace of 135 to 145 words a minute |
| A person's send-back notes, after each run | Rules, prompts, the word list | "Sherpa = SHER-pah" goes into `config/pronunciations.yaml` |
| Failed checks and report cards | Rules and prompts | A check that fails on every video becomes a proposed rule change |

1. **Collect.** Code gathers every note, word fix, failed check and weak report card row.
2. **Propose.** One model call suggests up to six changes, each with its evidence.
3. **Sort.** Code applies word fixes and refuses any change to checks, approvals, limits or budgets.
4. **Test.** The regression gate re-writes the 7 approved scripts under the new rules and checks them. One script worse blocks the change.
5. **Merge.** The owner reads the test report and merges, or closes it.

## Results

{RESULTS_TABLE}

- **Scripts meet the brief.** Every scene cites the article. First steps land by 0:18. Every length is inside its band plus 15%.
- **The fact checks caught errors.** Code rules, a local fact-checker and a second model test each sentence. The second model raised {REVIEW_OBJECTIONS} objections, and each scene was rewritten. One caught an invented clause about contracts.
- **None of the fails is about facts or approvals.** 3 checks fail on all five videos: pacing, sound effects and chapter markers inside the video. All three are features not built yet.
- **Not run: 5 checks a video.** Images and the speech-to-text check need accounts or a library that failed; camera moves and transitions are not built yet.
- **Pacing fails on all five.** Each frame holds 10 to 18 seconds; the references cut every 4 to 6. Step 8 makes one frame per scene.

## Cost

| Option | 3.5-minute video | Turnaround |
|---|---|---|
| This agent, measured on five runs | ${COST_PER_VIDEO} | About 45 minutes, plus approvals |
| Upwork freelancer, $18 to $35 an hour at 20 to 30 hours a minute (estimate) | $1,260 to $3,675 | Not published |
| Freelance agency, $1,000 to $3,000 a finished minute | $3,500 to $10,500 | Not published |

- **55 videos cost about ${COST_55}.** An Upwork freelancer at the low end: about $69,300 (estimate). An agency: at least $192,500.
- **The samples are animatics; a freelance quote buys a finished film.**

## Objections

- **"The build graded its own homework."** A script reads the run files and grades each video. It publishes fails on every sample, including the build's own pacing target.
- **"Fifteen steps is over-engineered."** Each step has one input and one output. A failure returns to the step that caused it. A bad sentence rewrites one scene; a wrong length goes back to planning.
- **"Why trust a machine with Pocket FM's content?"** The article stays the source of truth. Every line cites it, and a person approves the script and the final cut. Figures that differ across articles go to the content team.

## Next steps

- **Watch the five videos end to end.** The first check of whether a video teaches; 30 minutes.
- **Restore provider credit and turn on the outside reviewer switch.** Images, outside reviewers and the professional voice return with no code change.
- **Split long scenes into 4 to 6 second shots in step 8.** 37 of 85 frames hold 15 seconds or more; 26 already ask for a camera move.
- **Name an owner at Pocket FM.** A content editor approves videos, clears held runs and re-runs a video when its article changes.
- **Run the 50/50 test.** Primary metric: next episode within 7 days. See [Result metrics](#result-metrics).
- **Move the videos out of the repo.** 7 video files are most of its size.

## Sources

- **Freelance rates.** [Maverickframe, 2026](https://maverickframe.com/blog/explainer-video-cost/): $1,000 to $3,000 a minute. [ContentBeta, 2026](https://www.contentbeta.com/blog/explainer-video-cost/): $950 to $2,500.
- **Studio quotes.** [Yum Yum Videos, July 2026](https://www.yumyumvideos.com/how-much-does-animation-cost-per-minute-of-video): 61 quotes, median $9,680 and 7 weeks.
- **Hourly rates.** [Upwork, motion graphics designers](https://www.upwork.com/hire/motion-graphics-designer/cost/): $18 to $35 an hour, median.
- **Hours a minute.** [Contra, animation service listing](https://contra.com/s/ccPNllEO-animation): 20 to 30 hours of work a finished minute of text animation.
- **Reference measures.** Transcripts and vidIQ estimates: [References](references.html).

## Appendix

### History

| Date | Event |
|---|---|
| 1 December | Brief read; 58 articles audited; prototypes compared. Rough cuts at 170 words a minute set the pace rule. |
| 2 December | Decisions scored against alternatives; references measured; seven questions sent to Pocket FM. |
| 3 December | Pocket FM's answers changed the build. Provider credit ran out. Five samples shipped. |
| 6 to 7 December | Live runs, send-back to the step at fault, Resume button, learning loop, regression gate. |

### Changes to the plan

| Area | First plan | Now | Reason |
|---|---|---|---|
| Review | No person | Two approvals; three on money articles | Pocket FM asked for review at critical stages |
| Visuals | Plain frames | Art-directed frames | No designer works after the agent |
| Budget | No cap | $75 a run | Set by Dipti so one run cannot overspend |

Unchanged: no mocked screens, no text drawn by image models, one video per article.

### Fixes after the five samples

| Problem on the samples | Fix | Checked on |
|---|---|---|
| The speech-to-text library failed to load | Loading fixed | Passed on the 6 December live run |
| A held run opened no GitHub issue: the "held" label was missing | Label added | The 6 December hold opened issue #1 |
| The list of finished videos, `data/library.json`, was never saved | Rebuilt from the run folders after each run | `scripts/rebuild_library.py` |
| The build assistant approved the samples for Dipti | Dipti approves on the run page | Both live runs |

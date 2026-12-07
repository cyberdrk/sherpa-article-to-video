# Article to Video

*Prepared for Pocket FM by Dipti Kulkarni. Updated 7 December 2026. About six minutes to read. Figures are counted from the run folders; estimates are labelled.*

## Summary

- **Turns any Sherpa academy article into a cited script, a storyboard and a video.** Five samples, one per module, 3:07 to 6:14.
- **Every fact is checked against the article.** Each scene cites numbered blocks of the article. Code and a second model check each sentence. A person approves the script before any voice or picture is made.
- **${COST_PER_VIDEO} a video, every retry included.** A freelancer charges at least $3,500 for 3.5 minutes.
- **First useful step at {FIRST_STEP_MEDIAN}, the median of the five.** Pocket FM's current cliffhanger video takes 3:24.
- **The samples are voiced animatics.** Script, on-screen text and layouts are rendered. Camera moves, sound effects and illustrations are planned in the storyboard and not yet rendered.

## Context

- **Writers watch at the end of the day, so the video sits on the article page.** Search will not bring them: "how to write a cliffhanger" draws under 750 YouTube searches a month.
- **Current videos do not reach them.** Pocket FM's cliffhanger video had 411 views in 15 months.
- **The academy needs 55 videos.** 58 articles: four short reads get an image, one long article runs in two parts.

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

- **Restore provider credit and turn on the outside reviewer switch.** Images, outside reviewers and the professional voice return with no code change.
- **Split long scenes into 4 to 6 second shots in step 8.** 37 of 85 frames hold 15 seconds or more; 26 already ask for a camera move.
- **Name an owner at Pocket FM.** A content editor approves videos, clears held runs and re-runs a video when its article changes.
- **Measure what the videos change.** Show the video to half of an article's visitors. Compare first episodes published within 7 days, 30-day retention, play rate and completion. Metrics: [Report cards](report.html#kpi).
- **Move the videos out of the repo.** 7 video files are most of its size.

## Sources

- **Freelance rates.** [Maverickframe, 2026](https://maverickframe.com/blog/explainer-video-cost/): $1,000 to $3,000 a minute. [ContentBeta, 2026](https://www.contentbeta.com/blog/explainer-video-cost/): $950 to $2,500.
- **Studio quotes.** [Yum Yum Videos, July 2026](https://www.yumyumvideos.com/how-much-does-animation-cost-per-minute-of-video): 61 quotes, median $9,680 and 7 weeks.
- **Hourly rates.** [Upwork, motion graphics designers](https://www.upwork.com/hire/motion-graphics-designer/cost/): $18 to $35 an hour, median.
- **Hours a minute.** [Contra, animation service listing](https://contra.com/s/ccPNllEO-animation): 20 to 30 hours of work a finished minute of text animation.
- **Reference measures.** Transcripts and vidIQ estimates: [References](references.html).

## Appendix

### Reference videos

| Role | Video | Rule it set |
|---|---|---|
| Format | [TED-Ed, "What makes a hero?"](https://www.youtube.com/watch?v=Hhk4N9A0oCA) | 137 words a minute; sentences of about 10 words |
| Audience | [Jed Herne, "5 Steps to Write Fantasy Villains"](https://www.youtube.com/watch?v=1P89UHMgmn4) | First step at 0:16, after 56 words |
| Structure | [Bookfox, "9 First Chapter Strategies"](https://www.youtube.com/watch?v=w9_4CVLvydQ) | First step at 0:14; one chapter per tip |
| Recaps | [StudioBinder, "Writing Great Villains"](https://www.youtube.com/watch?v=4ZOEPpjll0U) | Example, explanation, then a one-line recap |
| House style | [Pocket Creators, "Writing a Fantasy to Hook Listeners"](https://www.youtube.com/watch?v=2Z9cOi6c-ms) | Palette, and key words highlighted |
| Baseline | [Pocket Creators, "8 Tips for Writing Cliffhangers"](https://www.youtube.com/watch?v=Vx8M3kjQVpY) | First tip at 3:24, after 453 words |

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

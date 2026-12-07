# Article to Video

*Prepared for Pocket FM by Dipti Kulkarni. Updated 7 December 2026. About six minutes to read. Figures are counted from the run folders; estimates are labelled.*

## Summary

- **Turns any Sherpa academy article into a cited script, a storyboard and a video.** Five samples, one per module, 3:07 to 6:14.
- **Every fact is checked against the article.** Each scene cites numbered blocks of the article. Code and a second model check each sentence. A person approves the script before any voice or picture is made.
- **$5.66 a video, every retry included.** A freelancer charges at least $3,500 for 3.5 minutes.
- **First useful step at 0:10, the median of the five.** Pocket FM's current cliffhanger video takes 3:24.
- **The samples are voiced animatics.** Script, on-screen text and layouts are rendered. Camera moves, sound effects and illustrations are planned in the storyboard and not yet rendered.

## Context

- **Writers watch at the end of the day, so the video sits on the article page.** Search will not bring them: "how to write a cliffhanger" draws under 750 YouTube searches a month.
- **Current videos do not reach them.** Pocket FM's cliffhanger video had 411 views in 15 months.
- **The academy needs 55 videos.** 58 articles: four short reads get an image, one long article runs in two parts.

## Pipeline

Step details: [How it works](how.html#pipeline).

## Decisions

A one-way door is hard to undo; four of the ten are one-way.

| # | Decision | Door | Instead of | What it cost |
|---|---|---|---|---|
| 1 | Let the model write and code check | One-way | The writing model reviewing its own work | Checking and rewrites take most of the run time and most of the screenplay spend |
| 2 | Number every block of the article and cite it in every scene | One-way | Telling the model in the prompt not to invent facts | Text planted in an article becomes a citable block |
| 3 | Ask a person to approve the script, then the final cut | Two-way | Full automation, or a review at every step | A run waits for a person, and nothing measures those minutes yet |
| 4 | Give code every job with one right answer | Two-way | A model at every step | The screenplay step carries 68.9% of the spend |
| 5 | Hold an article before shipping it wrong | Two-way | Shipping the best attempt with warnings | 7 of the 10 holds were outside problems, such as an account out of credit |
| 6 | Keep every rule in one file, with its source | One-way | Numbers written into the code | Nothing validates the file, so a typo can change a video quietly |
| 7 | Use a reviewer from a different company | Two-way | A second model from the same company, cheaper and always available | The outside reviewers never ran, because both accounts had no credit |
| 8 | Build for the article page, with the first step by 0:30 | Two-way | Building for YouTube search, with a greeting and context first | YouTube discovery is not served |
| 9 | Show real product screens and typeset every word on screen | Two-way | Mocked-up screens, and text drawn inside generated images | Signed-in Sherpa screens need a demo account, so only public pages appear |
| 10 | Keep run state in files, in plain Python | One-way | A database, and an agent framework such as LangChain | The repo is about 500 MB with the videos and slows down near 55 videos |

- **Rules come from six measured reference videos.** They set 15 of the 64 settings in `config/brief.yaml`. Listed in the appendix.
- **Brand and music.** Only the Sherpa logo, as Pocket FM asked. Eleven Music was chosen and is not connected, so videos use a generated bed.

## Learning loop

- **Nothing is trained.** Feedback changes rules, prompts or the word list in `config/pronunciations.yaml`.
- **Code collects feedback, a model proposes changes, code sorts them.** Word fixes are applied. Article notes are dropped. Changes to code, checks, approvals, limits or budgets are refused.
- **A regression gate tests each change.** It re-runs the 7 approved articles through step 7 and compares each with its baseline. One article worse fails the gate. A person starts it.

## Results

| Module | Video | Length | First step | Voice | Report card | Spent, all attempts |
|---|---|---|---|---|---|---|
| Earn | How do I apply for a Gold contract? | 3:12 | 0:10 | ElevenLabs | 17 pass, 3 partial, 4 fail, 5 not run | $5.36 |
| Write your episodes | How to End an Episode So Listeners Tap the Next One | 6:14 | 0:18 | ElevenLabs | 16 pass, 4 partial, 4 fail, 5 not run | $8.15 |
| Getting started | Just opened Sherpa? Where to start and where everything is | 3:07 | 0:05 | Kokoro (free) | 13 pass, 6 partial, 5 fail, 5 not run | $5.31 |
| Build characters | How to write a villain listeners love to hate | 4:33 | 0:06 | ElevenLabs | 15 pass, 6 partial, 3 fail, 5 not run | $4.54 |
| Grow your audience | How Pocket FM Decides Who Hears Your Series | 3:50 | 0:10 | Kokoro (free) | 14 pass, 6 partial, 4 fail, 5 not run | $4.95 |

- **Scripts meet the brief.** Every scene cites the article. First steps land by 0:18. Every length is inside its band plus 15%.
- **The checks did work.** The reviewer raised 105 objections; each was rewritten. One caught an invented clause about contracts.
- **Pacing is the main gap.** Frames hold 10 to 18 seconds against 4 to 6 in the references. Step 8 makes one frame per scene.

## Cost

| Option | 3.5-minute video | Turnaround |
|---|---|---|
| This agent, measured on five runs | $5.66 | About 45 minutes, plus approvals |
| Freelancer, $1,000 to $3,000 a finished minute | $3,500 to $10,500 | Not published |

- **55 videos cost about $311.** A freelancer at the low end: at least $192,500.
- **The samples are animatics; a freelance quote buys a finished film.**

## Objections

- **"The build graded its own homework."** A script reads the run files and grades each video. It publishes fails on every sample, including the build's own pacing target.
- **"Fifteen steps is over-engineered."** Each step has one input and one output. A failure returns to the step that caused it. A bad sentence rewrites one scene; a wrong length goes back to planning.
- **"Why trust a machine with Pocket FM's content?"** The article stays the source of truth. Every line cites it, and a person approves the script and the final cut. Figures that differ across articles go to the content team.

## Next steps

- **Restore provider credit and turn on the outside reviewer switch.** Images, outside reviewers and the professional voice return with no code change.
- **Split long scenes into 4 to 6 second shots in step 8.** 37 of 85 frames hold 15 seconds or more; 26 already ask for a camera move.
- **Name an owner at Pocket FM.** A content editor approves videos, clears held runs and re-runs a video when its article changes.
- **Connect viewer data.** Watch time and writers who start a story after watching decide which rules stay.
- **Move the videos out of the repo.** 7 video files are most of its size.

## Sources

- **Freelance rates.** [Maverickframe, 2026](https://maverickframe.com/blog/explainer-video-cost/): $1,000 to $3,000 a minute. [ContentBeta, 2026](https://www.contentbeta.com/blog/explainer-video-cost/): $950 to $2,500.
- **Studio quotes.** [Yum Yum Videos, July 2026](https://www.yumyumvideos.com/how-much-does-animation-cost-per-minute-of-video): 61 quotes, median $9,680 and 7 weeks.
- **Hourly rates.** [Upwork, motion graphics designers](https://www.upwork.com/hire/motion-graphics-designer/cost/): $18 to $35 an hour, median.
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

### Reversals

- **Review.** No human at first; now two approvals, three on money articles, after Pocket FM asked for review at critical stages.
- **Visuals.** Plain at first; now art-directed, because no designer works downstream.
- **Budget.** Unlimited at first; now a priced stack capped at $75 a run.
- **Kept.** No mocked screens, no words drawn by image models, one video per article.

### Gaps closed after the samples

- **Speech-to-text check.** Broken on the samples; passed on the 6 December live run.
- **Hold issues.** The "held" label was missing; the 6 December hold opened issue #1.
- **Library file.** Never saved; now rebuilt from the runs after each run.
- **Approvals.** The build assistant approved the samples on Dipti's behalf. Dipti approved the live runs on the run page.

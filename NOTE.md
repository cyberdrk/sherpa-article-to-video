# Article to Video: decision note

*About seven minutes to read. Figures come from the run files and are rebuilt with `make note`. Estimates are labelled.*

## The answer

- **The agent turns any Sherpa academy article into a cited screenplay, a storyboard and a video.** Five samples are complete, one per module, from 3:07 to 6:14.
- **It does not invent facts.** Every scene cites a numbered block of the article. Code and a second model check each sentence. A person approves the script before any voice or picture is made.
- **It costs $5.66 a video, every retry included.** A freelancer charges at least $3,500 for a 3.5-minute video.
- **The first useful step arrives at 0:10, the median of the five.** Pocket FM's current cliffhanger video takes 3:24.
- **The samples are voiced animatics.** Script, on-screen text and layouts are rendered. Camera moves, sound effects and illustrations are planned in the storyboard and not rendered yet.

## The context

- **Sherpa writers often write after work, tired, and many prefer to watch.** So the video sits on the article page. "How to write a cliffhanger" draws under 750 YouTube searches a month.
- **The current videos do not reach them.** Pocket FM's cliffhanger video had 411 views in 15 months.
- **The academy needs 55 videos.** Its 58 articles take 2 to 14 minutes to read. Four short reads get an image, and one long article runs in two parts.

## What I did

### Ten decisions

A one-way door is hard to undo, so those four got the most thought. The How page shows each decision's context and its good consequences.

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

- **Rules come from measured videos.** Six reference videos, measured with vidIQ, set 15 of the 65 settings in `config/brief.yaml`. The appendix lists them.
- **Brand and music.** Only the Sherpa logo is used, as Pocket FM asked. Pocket FM left music to me. I chose Eleven Music; it is not connected yet, so the videos use a generated bed.

### How it learns

- **No model is trained.** Feedback changes the rules, the prompts or the word list in `config/pronunciations.yaml`.
- **Code collects the feedback, a model proposes, code sorts.** Word fixes are applied. Notes about one article are dropped. Changes to code, checks, approvals, limits or budgets are refused.
- **A regression gate tests each rule change.** It re-runs the 7 approved articles through step 7 and compares each with its baseline. One article worse fails the gate. A person starts it, at about $4.60 an article where no saved answer applies (estimate).

## How it worked

| Module | Video | Length | First step | Voice | Report card | Spent, all attempts |
|---|---|---|---|---|---|---|
| Earn | How do I apply for a Gold contract? | 3:12 | 0:10 | ElevenLabs | 17 pass, 3 partial, 4 fail, 5 not run | $5.36 |
| Write your episodes | How to End an Episode So Listeners Tap the Next One | 6:14 | 0:18 | ElevenLabs | 16 pass, 4 partial, 4 fail, 5 not run | $8.15 |
| Getting started | Just opened Sherpa? Where to start and where everything is | 3:07 | 0:05 | Kokoro (free) | 13 pass, 6 partial, 5 fail, 5 not run | $5.31 |
| Build characters | How to write a villain listeners love to hate | 4:33 | 0:06 | ElevenLabs | 15 pass, 6 partial, 3 fail, 5 not run | $4.54 |
| Grow your audience | How Pocket FM Decides Who Hears Your Series | 3:50 | 0:10 | Kokoro (free) | 14 pass, 6 partial, 4 fail, 5 not run | $4.95 |

- **The scripts meet the brief.** Every scene cites the article and first steps land by 0:18. Every length is inside its band plus the 15% allowed.
- **The checks did real work.** The reviewer raised 105 objections, and each was rewritten. One caught an invented clause about contracts.
- **Pacing is the main gap.** Frames hold 10 to 18 seconds against 4 to 6 in the references. Step 8 makes one frame per scene.

### Cost and time against the market

| Option | Price for a 3.5-minute video | Turnaround |
|---|---|---|
| This agent, measured on five runs | $5.66 | About 45 minutes, plus approvals |
| Freelancer, $1,000 to $3,000 a finished minute | $3,500 to $10,500 | Not published |

- **Across the 55 videos, the agent costs about $311.** A freelancer at the low end costs at least $192,500.
- **The comparison flatters the agent somewhat.** The samples are voiced animatics, and a freelance quote buys a finished film.

<!-- COST_SLIDER -->

## Three objections, answered

- **"You graded your own homework."** A script reads the run files and grades each video. It publishes fails and not-run checks on every sample, including a fail on my own pacing target.
- **"Fifteen steps is over-engineered."** Each step has one input and one output. So a failure goes back to the step that caused it. A bad sentence rewrites one scene, and a wrong length goes back to planning.
- **"Why trust a machine with Pocket FM's content?"** The article stays the source of truth. Every line cites it, and a person approves the script and the final cut. Figures that differ across articles go to the content team.

## Next steps

- **Restore credit, then turn on the outside reviewer switch.** Images, outside reviewers and the professional voice return with no code change.
- **Split long scenes into shots of 4 to 6 seconds, in step 8.** 37 of 85 frames hold 15 seconds or more. 26 of those already ask for a camera move, which the renderer should draw.
- **Name an owner at Pocket FM.** A content editor would approve videos, clear held runs and re-run a video when its article changes.
- **Connect viewer data.** Watch time and writers who start a story after watching decide which rules stay.
- **Move the videos out of the repo.** 7 video files are most of its size, and it slows down near 55 videos.

## Sources

- **Freelance rates.** [Maverickframe, 2026](https://maverickframe.com/blog/explainer-video-cost/): $1,000 to $3,000 a minute. [ContentBeta, 2026](https://www.contentbeta.com/blog/explainer-video-cost/): $950 to $2,500.
- **Studio quotes.** [Yum Yum Videos, July 2026](https://www.yumyumvideos.com/how-much-does-animation-cost-per-minute-of-video): 61 quotes, median $9,680 and 7 weeks.
- **Hourly rates.** [Upwork, motion graphics designers](https://www.upwork.com/hire/motion-graphics-designer/cost/): $18 to $35 an hour, median.
- **Reference measures.** Transcripts and vidIQ estimates, on the site's References page.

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

### How I got here

| Day | What happened |
|---|---|
| 1 December | Read the brief, audited all 58 articles, built prototypes side by side. The rough cuts ran at 170 words a minute, which set the pace rule. |
| 2 December | Scored each decision against its alternatives, measured the references, and sent Pocket FM seven questions. First commit at 20:17 UTC. |
| 3 December | Pocket FM's answers changed the build. Provider credit ran out. Five sample videos shipped, each script reviewed by a second model. |
| 6 to 7 December | Live runs, send-back to the step at fault, a Resume button, the learning loop and the regression gate. |

### Where I held firm, and where I changed course

- **Held firm on accuracy.** No mocked product screens and no words drawn by image models, even where a mock-up was faster.
- **Held firm on one video per article.** Short reads get an image and are never merged.
- **Changed course on review.** From no human anywhere to two approvals, three on money articles, after Pocket FM welcomed review at critical stages.
- **Changed course on visuals.** From plain on purpose to an agent that art-directs, because no designer works downstream.
- **Changed course on budget.** From unlimited to a priced stack with a cap of $75 a run.

### Gaps in the samples that later runs closed

- **The speech-to-text check did not run on the samples.** It passed on the 6 December live run.
- **No hold opened a GitHub issue.** The "held" label was missing. The 6 December hold opened issue #1.
- **The library file was never saved.** It is now rebuilt from the runs after each run.
- **The build assistant made the sample approvals.** Dipti delegated them. She approved the live runs on the run page, which records the name.

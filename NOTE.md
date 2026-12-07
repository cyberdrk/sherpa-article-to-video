# Article to Video: decision note

*Figures come from the run files and are rebuilt with `make note`. Estimates are labelled.*

## The answer

- **The agent turns any Sherpa academy article into a cited screenplay, a storyboard and a video.** Five samples are complete, one per module, from 3:07 to 6:14.
- **It does not invent facts.** Every scene cites the article. Code and a second model check each sentence. A person approves the script before the voice and the render. The public repo stores no article text, so a citation such as b37 is checked against the live article.
- **It costs $5.66 a video, every retry included.** A freelancer charges at least $3,500 for a 3.5-minute video.
- **The first useful step arrives at 0:10, the median of the five.** Pocket FM's current cliffhanger video takes 3:24.
- **The samples are voiced animatics.** Script, on-screen text and layouts are rendered. The storyboard also specifies camera moves, sound effects and illustrations, which the renderer does not make yet.

## The context

- **For many Sherpa writers, writing is an after-work hustle.** They look for help at the end of the day, tired.
- **They lack the time and bandwidth to read an article.** A video is easier to take in, so they would rather watch.
- **The video supplements the article.** It sits on the article page and points back to it.
- **The current videos do not reach them.** Pocket FM's cliffhanger video had 411 views in 15 months.
- **Search will not bring them either.** "How to write a cliffhanger" draws under 750 YouTube searches a month. The video therefore belongs on the article page.
- **The academy is uneven.** Its 58 articles take 2 to 14 minutes to read. 15 need product screens and 9 cover money.
- **It needs 55 videos.** Four short reads get an image, and one long article runs in two parts.

## What I did

### Key decisions, ranked by impact

| # | Decision | Instead of | Basis |
|---|---|---|---|
| 1 | Facts are checked by code and by a second model: another provider's when one is available, and the report card says when it was not | The writing model checking itself | Risk control |
| 2 | A person approves the script and storyboard before voice and rendering, then the final cut. Money articles add a figures check | Full automation, or review at every stage | Pocket FM guidance |
| 3 | Rules come from six measured reference videos | Taste, or copying Pocket FM's current video | Measured: vidIQ transcripts and estimates |
| 4 | The video is built for the article page | Optimising for YouTube search | Measured: under 750 searches a month |
| 5 | The first useful step arrives by 0:30 | A greeting and context first | Measured: best references at 0:14 to 0:16 |
| 6 | Length follows the module, within 15% | One length for every article | Pocket FM guidance + assumption |
| 7 | Narration at 135 to 145 words a minute | The voice's default, up to 170 | Measured: TED-Ed narrates at 137 |
| 8 | Product screens are captured live, or replaced by a designed text card | Mocked screens | Risk control |

- **A rejected cut goes back to the step at fault.** The approver picks the script, storyboard, voice or captions, and that step reads the note. A person can send one run back 3 times; the fourth holds it for the owner.
- **Failures follow five moves, in order.** Repair, fall back, rewind, retry a crash once, then hold. A hold opens a GitHub issue. The How page has each limit and count.
- **No model is trained.** Feedback changes rules, prompts or the shared word list. A word fix in `config/pronunciations.yaml` reaches every later voice. A rule for every video needs the owner's approval and a test.
- **The article is marked as data in every prompt.** Text planted in an article cannot act as an instruction. A test checks all five prompts.
- **Step 6 checks the recap rule on new drafts.** One recap line per step, 15 words or fewer. Two samples have fewer recaps than steps.
- **Four further decisions are on the site.** On-screen words come from the script. The article is the source of truth. Short reads get an image. Premium models run by default. No agent framework, because the path is fixed.
- **Brand and music.** Only the Sherpa logo is used, as Pocket FM asked. Pocket FM left music to me. I chose Eleven Music; it is not connected yet, so videos use a generated bed.
- **The four tools the brief named.** HyperFrames 0.10.10 renders every video. FFmpeg sets loudness and measures each file. faster-whisper listens back to the voice; it passed on the 6 December live run. yt-dlp needs YouTube, which blocks GitHub's machines, so vidIQ supplied the reference data.
- **Every setting lives in one file.** `config/brief.yaml` holds 65 settings, each with its source. The Docs tab lists them all with their reasons, and the tools each step uses.

### Reference videos

- **Six videos set the numbers in the brief.** I chose them from 17, scored on search demand, format, length, audience and chapters.
- **vidIQ supplied demand, transcripts and visual estimates.** Transcripts gave pace and structure. Shot length is vidIQ's estimate and is labelled as one.
- **Done once, before the build.** It used 135 of vidIQ's 150 free-plan credits. The results became 15 rules in `config/brief.yaml`, each with its evidence.
- **Why vidIQ.** Frame-accurate tools (yt-dlp, faster-whisper, PySceneDetect) need YouTube, which blocks GitHub's machines. The YouTube Data API gives views but no transcripts of other channels' videos.
- **Runs never call YouTube.** They read the rules from the brief, so a YouTube outage cannot stop a run. Refreshing the rules is a manual step today.

| Role | Video | Rule it set |
|---|---|---|
| Format | [TED-Ed, "What makes a hero?"](https://www.youtube.com/watch?v=Hhk4N9A0oCA) | 137 words a minute; sentences of about 10 words |
| Audience | [Jed Herne, "5 Steps to Write Fantasy Villains"](https://www.youtube.com/watch?v=1P89UHMgmn4) | First step at 0:16, after 56 words |
| Structure | [Bookfox, "9 First Chapter Strategies"](https://www.youtube.com/watch?v=w9_4CVLvydQ) | First step at 0:14; one chapter per tip |
| Recaps | [StudioBinder, "Writing Great Villains"](https://www.youtube.com/watch?v=4ZOEPpjll0U) | Example, explanation, then a one-line recap |
| House style | [Pocket Creators, "Writing a Fantasy to Hook Listeners"](https://www.youtube.com/watch?v=2Z9cOi6c-ms) | Palette, and key words highlighted |
| Baseline | [Pocket Creators, "8 Tips for Writing Cliffhangers"](https://www.youtube.com/watch?v=Vx8M3kjQVpY) | First tip at 3:24, after 453 words |

## How it worked

| Module | Video | Length | First step | Voice | Report card | Spent, all attempts |
|---|---|---|---|---|---|---|
| Earn | How do I apply for a Gold contract? | 3:12 | 0:10 | ElevenLabs | 17 pass, 3 partial, 4 fail, 5 not run | $5.36 |
| Write your episodes | How to End an Episode So Listeners Tap the Next One | 6:14 | 0:18 | ElevenLabs | 16 pass, 4 partial, 4 fail, 5 not run | $8.15 |
| Getting started | Just opened Sherpa? Where to start and where everything is | 3:07 | 0:05 | Kokoro (free) | 13 pass, 6 partial, 5 fail, 5 not run | $5.31 |
| Build characters | How to write a villain listeners love to hate | 4:33 | 0:06 | ElevenLabs | 15 pass, 6 partial, 3 fail, 5 not run | $4.54 |
| Grow your audience | How Pocket FM Decides Who Hears Your Series | 3:50 | 0:10 | Kokoro (free) | 14 pass, 6 partial, 4 fail, 5 not run | $4.95 |

- **Each sample has a report card.** It grades screenplay, storyboard and video against the brief.
- **The scripts meet the brief.** Every scene cites the article, and first steps land by 0:18. Every length is within its band plus the 15% allowed.
- **The checks did real work.** The reviewer raised 105 objections. One caught an invented clause about contracts, which was cut.
- **Pacing is the main gap.** Frames hold 10 to 18 seconds against 4 to 6 in the references.
- **Three provider accounts ran out of credit.** So a second Anthropic model reviewed, there are no illustrations, and two videos use a free voice.
- **Two steps did not run on the samples.** The speech-to-text check hit a library error; it passed on the 6 December live run. The licensed music service is not connected.

### Cost and time against the market

| Option | Price for a 3.5-minute video | Turnaround |
|---|---|---|
| This agent, measured on five runs | $5.66 | About 45 minutes, plus approvals |
| Freelancer, $1,000 to $3,000 a finished minute | $3,500 to $10,500 | Not published |
| Studio, median of 61 quotes for 60 seconds | $9,680 for one minute | 7 weeks, median |
| Upwork motion designer, median rate | $18 to $35 an hour | Depends on hours |

- **The benchmark is the freelancer low end: $3,500 a video.** It is the most conservative of the four.
- **The sources differ because they price different things.** Upwork prices an hour, freelancers a finished minute, and studios a full service.
- **Read together, they agree.** $1,000 to $3,000 a minute at Upwork's median rate implies 29 to 167 hours a minute. Industry estimates for 2D animation are 80 to 300 hours.
- **At Upwork's median rate, $5.66 buys 10 to 19 minutes of a designer's time.** Across the 55 videos the academy needs, the agent costs about $311, against at least $192,500.
- **The comparison flatters the agent somewhat.** The samples are voiced animatics, while a freelance quote buys a finished film.

<!-- COST_SLIDER -->

### Next steps

- **Restore credit, then re-run.** Images, outside reviewers and the professional voice switch back on with no code change.
- **Render what the storyboard already specifies.** Camera moves, sound effects and chapter markers inside the video.
- **Split long scenes into shots of 4 to 6 seconds, in step 8.** 85 scenes give 85 frames today, and 37 frames hold 15 seconds or more. 26 of those already ask for a camera move. Step 8 gives each shot its own picture and leaves the checked script alone.
- **Name an owner at Pocket FM.** Today I approve each video, or delegate it, and get held runs as GitHub issues. A content editor would take both, and re-run a video when its article changes.
- **Require an outside reviewer.** The switch exists and is off. Turn it on once Google or OpenAI has credit, so a run holds without one.
- **Build a golden set and a regression gate.** About 10 articles with known-good scripts, re-run after every rule or prompt change and compared article by article. Without it, a new rule can make other videos worse unnoticed.
- **Connect viewer data.** Watch time, drop-off and writers who start a story after watching decide which rules stay.
- **Move the videos out of the repo.** 192 MB of the 195 MB under `runs/` is 7 video files. At 55 videos the repo becomes slow to clone.

### Sources

- **Freelance rates.** [Maverickframe, 2026](https://maverickframe.com/blog/explainer-video-cost/): $1,000 to $3,000 a minute. [ContentBeta, 2026](https://www.contentbeta.com/blog/explainer-video-cost/): $950 to $2,500.
- **Studio quotes.** [Yum Yum Videos, July 2026](https://www.yumyumvideos.com/how-much-does-animation-cost-per-minute-of-video): 61 quotes, median $9,680 and 7 weeks.
- **Hourly rates.** [Upwork, motion graphics designers](https://www.upwork.com/hire/motion-graphics-designer/cost/): $18 to $35 an hour, median.
- **Hours per minute.** [Motion the Agency, December 2025](https://www.motiontheagency.com/blog/how-much-does-2d-animation-cost): 80 to 300 hours for one minute of 2D animation.
- **Reference measures.** Transcripts and vidIQ estimates, on the site's reference videos page.

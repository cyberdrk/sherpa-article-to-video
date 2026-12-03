# Article to Video: the note

*Numbers come from the run files (`make note`). Estimates are labelled.*

## The answer

- **I built an agent that turns any Sherpa academy article into a screenplay, storyboard and video.** Five samples are finished, one per module, from 3:07 to 6:14.
- **It does not invent facts.** Every scene cites the article. Code and a second model check each sentence. A person approves before money is spent.
- **It costs about $5.66 a video, every retry included.** A freelancer charges $1,000 to $3,000 per finished minute, so at least $3,500 for one of these.
- **It reaches the first useful step at 0:10 on average.** Pocket FM's current cliffhanger video takes 3:24.
- **The samples are voiced animatics, not finished films.** The script, on-screen text and layouts are rendered. Camera moves, sound effects and illustrations are specified but not yet made.

## The context

- **Writers look for help when they are stuck.** Many write after work, in a second language.
- **The current videos are not reaching them.** The cliffhanger video has 411 views in 15 months.
- **YouTube search will not bring them.** "How to write a cliffhanger" gets under 750 searches a month. So the video belongs on the article page.
- **The academy is uneven.** 58 articles, from 2 to 14 minutes to read. 15 need product screens; 9 are about money.

## What I did

### Reference videos: the numbers behind the brief

- **I measured six videos instead of guessing.** I picked them from a shortlist of 17, scored on search demand, format, length, audience and chapters.
- **vidIQ did the discovery.** Keyword volumes, outlier scores, transcripts, and a model that watched each video.
- **Transcripts gave pace and structure.** Visual measures, such as shot length, are vidIQ's estimates and labelled so.

| Role | Video | What I took from it |
|---|---|---|
| Format twin | TED-Ed, "What makes a hero?" (4:34) | Pace 137 words a minute; sentences about 10 words |
| Audience twin | Jed Herne, fantasy villains | First step at 0:16, after 56 words |
| Structure | Bookfox, "9 First Chapter Strategies" | First step at 0:14; numbered chapters |
| Excerpt twin | StudioBinder, "Writing Great Villains" | Example, explanation, then a one-line recap |
| House style | Pocket Creators, fantasy video (Dec 2025) | Colours, and key words highlighted in gold |
| Baseline to beat | Pocket Creators, cliffhangers (6:43) | First tip at 3:24, after 453 words |

- **This set the rules every video follows.** 135 to 145 words a minute. First step by 0:30. Chapters always. Text on screen that summarises, never repeats.

### Decisions, and who made them

| Decision | Chosen | Rejected | Who decided |
|---|---|---|---|
| Who checks the facts | Code, a local checker and a second model | The writer checking itself | Me |
| When a person steps in | Before money is spent, and the final cut | Nobody, or every line | Hiring team and me |
| Length | A band per module, plus or minus 15% | One length for all | Hiring team and me |
| Short articles | An image, not a video | Merging them | Hiring team |
| Product screens | Captured live, or a designed card | Mocked screens | Me |
| Words on screen | Typed from the script | Drawn by an image model | Me |
| Music | A generated bed for now; a licensed score with credit | Free tracks with unclear rights | Me |
| Brand | The Sherpa logo only | The licensed brand kit | Hiring team |
| Articles that disagree | Quote this article; flag the rest | Pick a winner | Hiring team |

- **Every setting lives in one file.** `config/brief.yaml` holds 62 settings, each with a source and an owner.

## How it worked

| Module | Length | First step | Voice | Report card | Spent, all attempts |
|---|---|---|---|---|---|
| Earn | 3:12 | 0:10 | elevenlabs | 17 pass, 3 partial, 4 fail | $5.36 |
| Write your episodes | 6:14 | 0:18 | elevenlabs | 16 pass, 4 partial, 4 fail | $8.15 |
| Getting started | 3:07 | 0:05 | kokoro | 13 pass, 6 partial, 5 fail | $5.31 |
| Build characters | 4:33 | 0:06 | elevenlabs | 15 pass, 6 partial, 3 fail | $4.54 |
| Grow your audience | 3:50 | 0:10 | kokoro | 14 pass, 6 partial, 4 fail | $4.95 |

- **Each sample has a report card.** It grades screenplay, storyboard and video against the brief. See `reports/REPORT_CARDS.md`.
- **The scripts pass.** Every scene cites the article. First steps arrive by 0:18. Lengths sit inside their bands, allowing 15%.
- **The checks did real work.** The reviewer raised 105 objections. One caught an invented line about contracts, which was cut.
- **The pictures are the weak point.** Frames stay on screen 10 to 18 seconds on average, against 4 to 6 in the references. There are no illustrations, sound effects or chapter markers yet.
- **Three accounts ran out overnight.** OpenAI, Google images and ElevenLabs. So a second Claude model reviewed, and two videos use a free voice.
- **I did not re-render to fix these.** A re-render would have replaced the professional voice on three videos.

<!-- COST_SLIDER -->

| Stack | Per video | 54 videos | By a freelancer | Times cheaper |
|---|---|---|---|---|
| Lean, estimate (one model, free voice) | $1.50 | $81 | $189,000 | 2,333 |
| Premium, measured on these five | $5.66 | $306 | $189,000 | 618 |

- **Next, in order.** Add credit and re-run images and outside reviewers. Wire camera moves, sound effects and chapter markers. Cut long frames into shorter shots.

*Sources for freelance prices: Maverickframe, "How much does an explainer video cost in 2026" ($1,000 to $3,000 per minute, freelancer). ContentBeta, 2026 ($950 to $2,500 per minute, freelancer). Yum Yum Videos, July 2026 survey of 61 quotes (median $9,680 for 60 seconds, studios). Upwork motion graphics designers: $18 to $35 an hour, median. Approvals for these samples were delegated by Dipti to the build session.*

# Article to Video: the note

*Every number here is filled from the run files by `make note`. On the web version, each links to its source.*

## The answer

- **I built an agent, not a video.** It turns any Sherpa academy article into a checked screenplay, storyboard and video.
- **Five samples, five modules, any article on demand.** 5 of 5 finished end to end. Paste any academy URL on the run page to make another.
- **It invents nothing.** Every line cites the article. Five layers check every sentence. All 16 planted errors are caught.
- **A person approves at the cheap point.** Screens, images, voice and render all wait for a yes on the screenplay and storyboard. Money videos get a second check on every figure.
- **It teaches faster than today's video.** First step at 0:10 on average, against 3:24 in Pocket FM's cliffhanger video.
- **It costs a fraction of hand-made.** About $2 per video in the logged runs. A fresh first run cost up to $7. A hand-made video is roughly $1,500 (my estimate). Even at $7, that is over 200 times cheaper. The cost is a slider below.

![The pipeline](docs/img/pipeline.png)

## The context

- **Writers watch when they are stuck.** They write after work, are tired, and are often not native English speakers.
- **Today's videos are not reaching them.** Pocket FM's cliffhanger video has 411 views in 15 months. Its first tip comes at 3:24.
- **YouTube search is not the shop window.** "How to write a cliffhanger" gets under 750 searches a month (vidIQ). So the video lives on the article page first.
- **The academy is large and uneven.** 58 articles. Reads run from 2 to 14 minutes. 15 need product screens. 14 contain made-up examples. 9 are about money.
- **The brief set the bar.** 3 to 4 minutes for most. Nothing invented. Uncertainty flagged.

## What I did

- **I put every decision in one file.** `config/brief.yaml` holds 62 settings. Each has a source and an owner.
- **I measured references instead of guessing.** Six videos, chosen with vidIQ data. Pace 135 to 145 words a minute. First step by 0:30. Chapters always.
- **I let code check what code can check.** Quotes, numbers, dates and disclaimers: 15 code checks.
- **I let other models check meaning.** One model writes. Two from other companies review. A local model checks each factual sentence.
- **A failed check never counts as a pass.** If both outside reviewers fail, a different Claude model reviews. The scorecard labels it less independent. If none can run, the run stops.
- **I never fake the product.** Real Sherpa screens, captured live. Public pages need no login.
- **I made re-renders cheap.** Generated assets are cached by content. A changed article remakes only the scenes it touches.
- **I asked, and changed course.** Balaji's answers cut the scope to five samples. They added human approval and dropped clubbing. Each module now has its own length.

| Decision | Chosen | Rejected | Who decided | Where it lives |
|---|---|---|---|---|
| Who checks truth | Code, a local checker, two outside reviewers | The writer checking itself | Claude, measured | `truth.layers` |
| Human review | Three approval gates | No human, or reviewing every line | Balaji, Dipti | `approvals` |
| Length | A soft band per module, ±15% | One length for all | Balaji, Dipti | `routing.yaml` |
| Short articles | An image instead (out of scope) | Clubbing them together | Balaji | `format.short_articles` |
| Pace | 135 to 145 words a minute | Voice default | Measured | `pace.wpm` |
| First step | By 0:30 | After a long intro | Measured | `structure.first_step_by_s` |
| Made-up figures | Only beside "for example" | Spoken as fact | Claude | `truth.illustrative_framing_words` |
| Violent excerpts | Described, not read | Read aloud | Claude | `truth.excerpts_with_violence` |
| Product screens | Real, captured live | Mocked | Dipti | `picture.mocked_screens` |
| Words in pictures | Rendered from the script | Generated inside images | Claude | `picture.text_in_generated_images` |
| Brand | The Sherpa logo only | Copying the brand kit | Balaji | `brand.logo` |
| Conflicting articles | Quote this article; report the rest | Pick a winner | Balaji | `source_of_truth.conflicts_rule` |

## How it worked

| Module | Runtime | First step | Chapters | Rewrite rounds | Sent back by a person | Voice | Spent (logged) |
|---|---|---|---|---|---|---|---|
| Write your episodes | 6:14 | 0:18 | 6 | 14 | 1 | elevenlabs | $3.12 |
| Earn | 3:12 | 0:10 | 6 | 13 | 0 | elevenlabs | $2.24 |
| Getting started | 3:07 | 0:05 | 8 | 8 | 1 | kokoro | $2.41 |
| Build characters | 4:33 | 0:06 | 5 | 4 | 0 | elevenlabs | $2.58 |
| Grow your audience | 3:50 | 0:10 | 6 | 12 | 1 | kokoro | $2.16 |

- **The agent caught real problems.** It caught quotes that were not word for word in the article. It caught scripts that missed their length band, and replanned them. It flagged figures that other articles state differently.
- **The reviewer layer did real work.** It raised 105 objections over all attempts. One example: Gold added "your contract governs", which the article never says. It was cut.
- **I found and fixed my own bug overnight.** A reviewer that errored was logged as agreeing. Now it counts for nothing, and a test proves it.
- **It found problems in the articles themselves.** Figures differ across articles: "97 of 100" appears four ways. These go to the content team, not into a fix.
- **It changed course when told.** I sent Cliffhangers back as too long. It replanned and came back shorter.
- **We will know it worked at 30 days.** Writers publishing an episode within 7 days of watching, against matched articles without video. Article helpfulness must not fall.
- **Three accounts ran dry overnight.** OpenAI and ElevenLabs ran out of credit. Google's image quota was used up. So a Claude model reviewed, and designed motion graphics replaced generated pictures. Two videos use a free voice. All switch back on with credit, with no code change.
- **What it does not do yet.** No signed-in Sherpa screens. English only. Verticals are designed, not run. Reference shot lengths are model estimates. No real viewer data yet.

<!-- COST_SLIDER -->

| Stack | Per video | 54 videos | Hand-made at $1,500 | Times cheaper |
|---|---|---|---|---|
| Lean | $1.50 | $81 | $81,000 | 1000 |
| Premium, logged runs | $2.50 | $135 | $81,000 | 600 |
| Premium, fresh first run | $7.00 | $378 | $81,000 | 214 |

*Assumptions: no human review beyond the gates; English first; the article is the source of truth. Approvals for these samples were given by Dipti and delegated to Claude for the overnight build.*

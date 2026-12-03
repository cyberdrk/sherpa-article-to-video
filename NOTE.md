# Article to Video: the note

*Every number here is filled from the run files by `make note`. On the web version, each links to its source.*

## The answer

- **I built an agent, not a video.** It turns any Sherpa academy article into a checked screenplay, storyboard and video.
- **Five samples, five modules, any article on demand.** 5 of 5 finished end to end. Paste any academy URL on the run page to make another.
- **It invents nothing.** Every line cites the article. Five layers check every sentence. All 16 planted errors are caught. On these samples, four of the five layers ran as designed. Both outside reviewers hit quota limits, so a labelled same-company model reviewed instead.
- **A person approves at the cheap point.** Screens, images, voice and render all wait for a yes on the screenplay and storyboard. Money videos get a second check on every figure.
- **It teaches faster than today's video.** First step at 0:10 on average, against 3:24 in Pocket FM's cliffhanger video.
- **It costs a fraction of hand-made.** About $5.66 per video, counting every attempt, repair and rewind. That is $28.31 for all five: model calls from the event logs, plus the voice. Voice for earlier, replaced recordings was not logged. Re-rendering an unchanged scene costs almost nothing, because assets are cached by content. A hand-made video is $500 to $1,500 (my estimate). The cost is a slider below.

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
- **I let code check what code can check.** 15 code checks stop a run if they fail. They cover citations, exact quotes, numbers, made-up figures, dates and disclaimers. They also cover repetition, banned words, on-screen text, sentence length and the opening. The rest are the first step, length, chapters and sensitive excerpts.
- **Some things are measured, not gated.** Loudness and true peak, coverage of the article's key points, and the speech-to-text check are reported on the scorecard. They do not stop a run.
- **I let other models check meaning.** One model writes. Two from other companies review. A local model checks each factual sentence.
- **A failed check never counts as a pass.** If both outside reviewers fail, a different Claude model reviews. The scorecard labels it less independent. If none can run, the run stops.
- **I never fake the product.** Real Sherpa screens, captured live. Public pages need no login.
- **I made re-renders cheap.** Generated assets are cached by content. A changed article remakes only the scenes it touches.
- **I asked, and changed course.** Balaji's answers cut the scope to five samples. They added human approval and dropped clubbing. Each module now has its own length.

| Decision | Chosen | Rejected | Who decided | Where it lives |
|---|---|---|---|---|
| Who checks truth | Code, a local checker, two outside reviewers. On these five runs both outside reviewers hit quota limits, so a labelled same-company model reviewed. | The writer checking itself | Claude, measured | `truth.layers` |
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

| Module | Runtime | First step | Chapters | Rewrite rounds | Sent back by a person | Voice | Spent, all attempts |
|---|---|---|---|---|---|---|---|
| Earn | 3:12 | 0:10 | 6 | 13 | 0 | elevenlabs | $5.36 |
| Write your episodes | 6:14 | 0:18 | 6 | 14 | 1 | elevenlabs | $8.15 |
| Getting started | 3:07 | 0:05 | 8 | 8 | 1 | kokoro | $5.31 |
| Build characters | 4:33 | 0:06 | 5 | 4 | 0 | elevenlabs | $4.54 |
| Grow your audience | 3:50 | 0:10 | 6 | 12 | 1 | kokoro | $4.95 |

- **The agent caught real problems.** It caught quotes that were not word for word in the article. It caught scripts that missed their length band, and replanned them. It flagged figures that other articles state differently.
- **Each sample has a report card.** It grades screenplay, storyboard and video against targets from the brief. The commonest fail is pacing: frames hold longer than the reference videos. See `reports/REPORT_CARDS.md`.
- **The reviewer layer did real work.** It raised 105 objections over all attempts. One example: Gold added "your contract governs", which the article never says. It was cut.
- **I found and fixed my own bug overnight.** A reviewer that errored was logged as agreeing. Now it counts for nothing, and a test proves it.
- **It found problems in the articles themselves.** Figures differ across articles: "97 of 100" appears four ways. These go to the content team, not into a fix.
- **It changed course when told.** I sent Cliffhangers back as too long. It replanned and came back shorter.
- **We will know it worked at 30 days.** Writers publishing an episode within 7 days of watching, against matched articles without video. Article helpfulness must not fall.
- **Three accounts ran dry overnight.** OpenAI and ElevenLabs ran out of credit. Google's image quota was used up. So a Claude model reviewed, and designed motion graphics replaced generated pictures. Two videos use a free voice. All switch back on with credit, with no code change.
- **What it does not do yet.** No signed-in Sherpa screens. English only. Verticals are designed, not run. Reference shot lengths are model estimates. No real viewer data yet.
- **Known gaps I left alone, so nothing had to be re-rendered.**
- **The renderer is newer than the videos.** Later fixes, such as no repeated "Step 1" label, are in the code but not in the five videos.
- **The Sherpa logo sits on a dark box.** The captured file has no transparency. Capturing it with transparency fixes it on the next render.
- **Recaps are uneven.** Videos carry from 1 to 8 recap lines, labelled "So:" in some and "Recap:" in others. The next fix is one rule for both.
- **The local checker ran its fallback model.** The stack names a MiniCheck-class checker; every run used `nli-deberta-v3-base`, as the scorecards show.
- **One threshold is unused.** `name_word_error_max` in `config/thresholds.yaml` is not read by any code.
- **One report is stale.** Gold's `flags.md` mentions "your contract governs", a line the final script no longer has.
- **The local checker's 90% floor is a backstop.** With a reviewer on, each unsure sentence goes to the reviewer instead. On these runs that reviewer was the same-company fallback.
- **Length bands are soft.** A run passes up to 15% over its module's band.
- **The repository is large, about 480 MB.** Videos and early snapshots are committed. I did not rewrite history on the day of review.

<!-- COST_SLIDER -->

| Stack | Per video | 54 videos | Hand-made at $1,500 | Times cheaper |
|---|---|---|---|---|
| Lean, estimate (one model, free voice) | $1.50 | $81 | $81,000 | 1000 |
| Premium, measured on these five | $5.66 | $306 | $81,000 | 265 |

*Assumptions: no human review beyond the gates; English first; the article is the source of truth. Approvals for these samples were given by Dipti and delegated to Claude for the overnight build.*

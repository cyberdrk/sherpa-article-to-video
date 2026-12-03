# Sherpa article to video

**An agent that turns any Sherpa academy article into a checked screenplay, storyboard and video. Every line cites the article.**

[▶ Run it on an article](https://cyberdrk.github.io/sherpa-article-to-video/) · [📄 The note](NOTE.md) ([PDF](docs/note.pdf)) · [🧭 How it works](https://cyberdrk.github.io/sherpa-article-to-video/how.html) · [🔍 Replay a run, step by step](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s02_gold)

## The answer

- **Five finished videos, one per academy module.** They run from 3:07 to 6:14. The first useful step comes at 0:10 on average.
- **Nothing is invented.** Every scene cites numbered blocks of the article. Code and a separate reviewer model check each sentence.
- **A person approves before anything costly is made.** Screens, voice and render wait for a yes on the script and storyboard.
- **About $6 a video, measured.** The five cost $28.31 in total, every retry included.
- **Any article, on demand.** Paste a URL on the run page, or start a run from GitHub Actions.

<!-- RESULTS -->
| Module | Article | Format | Runtime | First step | Chapters | Rewrite rounds | Voice | Spent, all attempts | Watch |
|---|---|---|---|---|---|---|---|---|---|
| Earn | [how to apply for a gold contract](https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract) | explainer | 3:12 | 0:10 | 6 | 13 | elevenlabs | $5.36 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/video.mp4) · [screenplay](runs/s02_gold/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s02_gold) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s02_gold) |
| Write your episodes | [cliffhangers](https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers) | long chaptered | 6:14 | 0:18 | 6 | 14 | elevenlabs | $8.15 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/video.mp4) · [screenplay](runs/s01_cliffhangers/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s01_cliffhangers) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s01_cliffhangers) |
| Getting started | [sherpa in five minutes](https://sherpa.pocketfm.com/academy/getting-started/sherpa-in-five-minutes) | explainer | 3:07 | 0:05 | 8 | 8 | kokoro | $5.31 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/video.mp4) · [screenplay](runs/s03_sherpa5/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s03_sherpa5) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s03_sherpa5) |
| Build characters | [villains and rivals listeners love to hate](https://sherpa.pocketfm.com/academy/build-characters/villains-and-rivals-listeners-love-to-hate) | explainer | 4:33 | 0:06 | 5 | 4 | elevenlabs | $4.54 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/video.mp4) · [screenplay](runs/s04_villains/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s04_villains) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s04_villains) |
| Grow your audience | [how listeners find your story](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story) | explainer | 3:50 | 0:10 | 6 | 12 | kokoro | $4.95 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/video.mp4) · [screenplay](runs/s05_listeners/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s05_listeners) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s05_listeners) |
<!-- /RESULTS -->

- **Every number above comes from a run file.** Nothing is typed by hand.
- **Approvals were delegated for these samples.** Dipti delegated them to the build session. It sent three scripts back with notes.
- **Each approval is an audit record.** It holds a timestamp and the hash of the exact script approved.

## The context

- **Writers watch when they are stuck.** Many write after work, tired, in their second language.
- **Today's videos miss them.** Pocket FM's cliffhanger video has 411 views in 15 months. Its first tip comes at 3:24.
- **The academy is large and uneven.** It has 58 articles. Reads run from 2 to 14 minutes. 15 need product screens and 9 are about money.
- **The brief set the bar.** Most videos run 3 to 4 minutes. Nothing invented. Uncertainty flagged.

## What I did

```mermaid
flowchart TB
  subgraph R["1 · Read the article (code)"]
    direction LR
    A["01 fetch<br/>every tab"] --> B["02 structure<br/>numbered blocks"] --> C["03 route<br/>length band"]
  end
  subgraph W["2 · Write and check (models + code)"]
    direction LR
    D["04 extract"] --> E["05 plan"] --> F["06 screenplay"] --> G["07 verify<br/>5 truth layers"] --> H["08 storyboard"]
    G -. "fails: rewrite scene" .-> F
  end
  P{{"3 · A person approves<br/>script + storyboard · money facts"}}
  subgraph M["4 · Make the video (code + models)"]
    direction LR
    I["08b live Sherpa screens"] --> J["08c images + critic"] --> K["09 voice"] --> L["10 render"] --> N["11 master<br/>loudness, captions"]
  end
  Q{{"5 · A person watches the final cut"}}
  O["12 package · 13 library checks"]
  R --> W --> P --> M --> Q --> O
```

- **Failures go back only as far as needed.** A line that fails a check sends only its scene back to 06. A script of the wrong length goes back to 05. A person can send a script back with a note. If repairs run out, the run stops and says why.
- **Code does what must give the same answer every time.** Fetching every tab, numbering blocks, routing, quotes, numbers and loudness.
- **Models do what needs judgement.** What matters, how to say it, which picture fits.
- **A person decides at two points.** The script and storyboard, before money is spent. Then the final cut.

### How each sentence is checked

1. **Provenance.** Every scene cites the article blocks it came from.
2. **Fifteen code checks stop a run if they fail.** They cover citations, exact quotes and numbers in the cited block. They also cover made-up figures, dated details, disclaimers, repetition, banned words and on-screen text. The rest are sentence length, the opening, first step by 0:30, length band, chapters and sensitive excerpts.
3. **A local fact-checker scores each factual sentence.** Lines copied word for word pass at once.
4. **Two reviewer models from other companies check meaning.** They see one passage and its statements, and must quote the support. A reviewer that errors counts for nothing. If both fail, a different Claude model reviews, labelled as less independent. If none runs, the run stops.
5. **A claim registry flags figures that differ across articles.** The video quotes its own article. The rest goes to the content team.

- **Tests prove the checks work.** 68 tests pass in under a second. 16 are planted errors that must each be caught.
- **Audit tests lock the samples in place.** They check citations, storyboard frames, approvals against the exact script, and the report cards.
- **Some things are measured, not gated.** Loudness, coverage of the article's key points and the speech-to-text check are reported. They do not stop a run.

### Where to look first

- **`config/brief.yaml`:** every setting that shapes a video, with its source and owner.
- **`agent/07_verify/`:** the checks.
- **`tests/test_truth_gates.py`:** the errors it must catch.
- **`runs/<sample>/package/`:** each video's screenplay, storyboard, captions and scorecard.
- **`reports/REPORT_CARDS.md`:** the report card for each sample.

## How it worked

- **Each sample has a report card.** It grades the screenplay, storyboard and video against targets from the brief. See [REPORT_CARDS.md](reports/REPORT_CARDS.md) or the [report card page](https://cyberdrk.github.io/sherpa-article-to-video/report.html).
- **The commonest fail is pacing.** Each frame is one scene with no cuts inside it, so frames hold longer than the reference videos.
- **The reviewer did real work.** It raised 105 objections across all attempts. Each was rewritten before approval.
- **The agent repaired itself.** 51 scene rewrites, 42 rewinds and 10 holds across the five runs.
- **It caught an invented line.** Gold's script added "your contract governs". The article never says it. It was cut.
- **On these five, a same-company model reviewed.** Both outside reviewers hit quota limits overnight.
- **On these five, there are no generated pictures.** Both image accounts were empty. The videos use designed graphics and live Sherpa screens.
- **Two videos use a free voice.** The ElevenLabs account ran out partway through.

### What it does not do yet

- **Signed-in Sherpa screens.** Public pages only. The editor needs a demo account.
- **Other languages.** English first, as asked.
- **Vertical cutdowns.** Designed, not run.
- **Frame-counted reference shots.** Shot lengths are model estimates. YouTube blocks GitHub's machines.
- **Viewer data.** It starts when videos ship.
- **The renderer is newer than the videos.** Later fixes are in the code, not in the five videos. Examples: a transparent logo, no repeated "Step 1". Re-rendering would have swapped the voice on three videos.
- **A large repository, about 480 MB.** The videos are committed so they play straight from the site.

## Run it

- **On the web:** paste a Sherpa academy URL on the [run page](https://cyberdrk.github.io/sherpa-article-to-video/). It asks for the demo passcode, sent separately.
- **On GitHub:** Actions, then *Run on an article*, then paste the URL.
- **On your machine:** install Python 3.11 or later and `uv`. Run `make setup`, copy `.env.example` to `.env`, then `make run URL=<article>`. With one model key, add `STACK=lean`.
- **Tests only:** `pip install -e ".[dev]"`, then `pytest`. 68 tests run in under a second.
- **To approve a gate:** `python -m agent approve <run_id> script_and_storyboard`, or `--reject "what to change"`. Then run again with `--run-id <run_id>`.

## Notes

- **No article text is committed.** Articles are fetched live. The text belongs to Pocket FM.
- **The Sherpa logo is the only brand asset used.** All other design is our own.

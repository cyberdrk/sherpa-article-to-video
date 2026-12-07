# Sherpa article to video

**An agent that turns any Sherpa academy article into a cited screenplay, a storyboard and a video, without inventing facts.**

[Guided tour](https://cyberdrk.github.io/sherpa-article-to-video/?tour=1) · [Site and live runs](https://cyberdrk.github.io/sherpa-article-to-video/) · [Full note as a PDF](docs/note.pdf) · [Decision note](https://cyberdrk.github.io/sherpa-article-to-video/note.html) · [Report cards](https://cyberdrk.github.io/sherpa-article-to-video/report.html) · [Reference videos](https://cyberdrk.github.io/sherpa-article-to-video/references.html)

*By Dipti Kulkarni ([@cyberdrk](https://github.com/cyberdrk)), for Pocket FM. Updated 7 December 2026.*

## The answer

- **Five sample videos, one per module.** They are voiced animatics: narrated, with designed frames. They run 3:07 to 6:14 and reach the first useful step at 0:10, the median.
- **Every scene cites the article.** Code and a second model check each sentence. A person approves the script before the voice and the render.
- **$5.66 a video, every retry included.** A freelancer charges at least $3,500 for a 3.5-minute video.
- **The samples are voiced animatics.** Script, on-screen text and layouts are rendered. The storyboard also specifies camera moves, sound effects and illustrations, which the renderer does not make yet.

<!-- RESULTS -->
| Module | Video (links to the article) | Format | Runtime | First step | Chapters | Rewrite rounds | Voice | Spent, all attempts | Watch |
|---|---|---|---|---|---|---|---|---|---|
| Earn | [How do I apply for a Gold contract?](https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract) | explainer | 3:12 | 0:10 | 6 | 13 | ElevenLabs | $5.36 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/video.mp4) · [screenplay](runs/s02_gold/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s02_gold) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s02_gold) |
| Write your episodes | [How to End an Episode So Listeners Tap the Next One](https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers) | long chaptered | 6:14 | 0:18 | 6 | 14 | ElevenLabs | $8.15 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/video.mp4) · [screenplay](runs/s01_cliffhangers/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s01_cliffhangers) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s01_cliffhangers) |
| Getting started | [Just opened Sherpa? Where to start and where everything is](https://sherpa.pocketfm.com/academy/getting-started/sherpa-in-five-minutes) | explainer | 3:07 | 0:05 | 8 | 8 | Kokoro (free) | $5.31 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/video.mp4) · [screenplay](runs/s03_sherpa5/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s03_sherpa5) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s03_sherpa5) |
| Build characters | [How to write a villain listeners love to hate](https://sherpa.pocketfm.com/academy/build-characters/villains-and-rivals-listeners-love-to-hate) | explainer | 4:33 | 0:06 | 5 | 4 | ElevenLabs | $4.54 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/video.mp4) · [screenplay](runs/s04_villains/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s04_villains) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s04_villains) |
| Grow your audience | [How Pocket FM Decides Who Hears Your Series](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story) | explainer | 3:50 | 0:10 | 6 | 12 | Kokoro (free) | $4.95 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/video.mp4) · [screenplay](runs/s05_listeners/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s05_listeners) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s05_listeners) |
<!-- /RESULTS -->

## The context

- **For many Sherpa writers, writing is an after-work hustle.** They look for help at the end of the day, tired.
- **They lack the time and bandwidth to read an article.** A video is easier to take in, so they would rather watch.
- **The video supplements the article.** It sits on the article page and points back to it.
- **The current videos do not reach them.** Pocket FM's cliffhanger video gives its first tip at 3:24 and had 411 views in 15 months.
- **The academy has 58 articles and needs 55 videos.** Four short reads get an image, and one long article runs in two parts. Reads run 2 to 14 minutes, so each module gets its own video length.

## What I did

```mermaid
flowchart TB
  R0["Once, before any run: six reference<br/>videos set 15 rules (vidIQ)"]:::ref
  subgraph W["1 · Write and check"]
    direction LR
    A["Article URL"]:::io --> B["Read and number<br/>every block"]:::code --> C["Plan and write<br/>the screenplay"]:::model --> D["Check every line<br/>against the article"]:::check
    D -->|a line fails| C
  end
  subgraph M["2 · Approve and make"]
    direction LR
    E["Storyboard"]:::model --> F{{"Person approves<br/>script and storyboard"}}:::person --> G["Screens, voice,<br/>render"]:::code --> H{{"Person approves<br/>the final cut"}}:::person --> I["Video, captions,<br/>report card"]:::out
  end
  W --> M
  R0 -.->|rules in brief.yaml| C
  classDef ref fill:#0F4F4B,stroke:#14A39A,color:#fff
  classDef io fill:#2B2128,stroke:#B9AFB3,color:#fff
  classDef code fill:#1F3B66,stroke:#7FA6E8,color:#fff
  classDef model fill:#4A2F73,stroke:#B48CE8,color:#fff
  classDef check fill:#7A3A12,stroke:#F07A3C,color:#fff
  classDef person fill:#E51A4D,stroke:#B5123C,color:#fff
  classDef out fill:#1E6B45,stroke:#5FC08A,color:#fff
  style W fill:transparent,stroke:#7FA6E8
  style M fill:transparent,stroke:#E51A4D
```

Blue is code, purple is a model, orange is the fact check, pink is a person.

- **Decisions are ranked by impact.** Fact checks by code and a second model come first, then approval before production, then building for the article page. The full list is in the [note](https://cyberdrk.github.io/sherpa-article-to-video/note.html).
- **Six reference videos set the numbers.** I measured them once with vidIQ, before the build. They fix the pace, the first-step target and the chapter structure as 15 rules in the brief. Runs never call YouTube. They are on the [reference videos page](https://cyberdrk.github.io/sherpa-article-to-video/references.html).
- **Where it runs is a decision too.** GitHub Actions does the heavy work. A small Cloudflare relay holds the GitHub key and checks the passcode. The site is static. The reasons are on the [How it works page](https://cyberdrk.github.io/sherpa-article-to-video/how.html#infra).
- **A rejected cut goes back to the step at fault.** The approver picks the script, storyboard, voice or captions, and that step reads the note. A voice fix such as Sherpa = SHER-pah changes only the spoken word. A person can send one run back 3 times; the fourth time it holds for the owner. Tests check the whole loop on every push.
- **The four tools the brief named.** HyperFrames 0.10.10 renders every video. FFmpeg sets loudness, masters and measures each file. faster-whisper, a fast Whisper build, is wired for the listen-back check, which did not run. yt-dlp needs YouTube, which blocks GitHub's machines, so vidIQ supplied the reference data.
- **One file holds every setting.** `config/brief.yaml` gives each setting its source.
- **Product screens are captured live or replaced by a designed text card.** They are never mocked.

## How it worked

- **The scripts meet the brief.** Every scene cites the article, and every length is within its band plus the 15% allowed.
- **The reviewer raised 105 objections.** One caught an invented clause about contracts, which was cut.
- **Pacing is the main gap.** Frames hold 10 to 18 seconds on average, against 4 to 6 in the references.
- **Three provider accounts ran out of credit.** So a second Anthropic model reviewed, there are no illustrations, and two videos use a free voice.
- **Each video has a [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html).** It grades the screenplay, storyboard and video against the brief.

## Limits

- **No signed-in Sherpa screens.** The editor needs a demo account.
- **English only, as asked.**
- **Two steps did not run on the samples.** The speech-to-text check hit a library error, so captions come from the script. The fix is in the code for the next run. The licensed music service is not connected, so music is a simple generated bed.
- **The renderer is ahead of the videos.** Later renderer fixes are in the code. These five videos were rendered before them.
- **The repo is about 480 MB.** The videos are committed so they play from the site.

## Run it

- **On the web:** paste an article URL on the [site](https://cyberdrk.github.io/sherpa-article-to-video/). Live runs need the demo passcode.
- **On GitHub:** Actions, then *Run on an article*.
- **On your machine:** Python 3.11 and `uv`, then `make setup` and `make run URL=<article>`.
- **Tests only:** `pip install -e ".[dev]"`, then `pytest`. 93 tests run in about a second. They include the whole run loop with stand-in stages, so a send-back is tested on every push.
- **Smoke test:** Actions, then **Smoke test, send-back**. One real run sends the final cut back to a step you choose and checks the result. About $1 to $4 and 45 minutes (estimate). Nothing is committed.
- **Regression gate:** Actions, then **Regression gate**. Re-runs the 7 approved articles through step 7 and compares each with `reports/golden_baseline.json`. About $4.60 an article where no saved answer applies (estimate). `python scripts/regression_gate.py --dry-run` checks it for free.
- **Learning loop:** Actions, then **Learn from feedback**. Collects send-backs, word fixes, failed checks and weak report rows. One model call proposes changes and code sorts them. The gate runs, then a pull request goes to the owner.

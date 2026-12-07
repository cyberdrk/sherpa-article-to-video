# Sherpa article to video

Turns a Sherpa academy article into a cited screenplay, a storyboard and a video.

[Site and live runs](https://cyberdrk.github.io/sherpa-article-to-video/) · [Decision note](https://cyberdrk.github.io/sherpa-article-to-video/note.html) · [Note as a PDF](docs/note.pdf) · [Report cards](https://cyberdrk.github.io/sherpa-article-to-video/report.html) · [Reference videos](https://cyberdrk.github.io/sherpa-article-to-video/references.html) · [Developer docs](https://cyberdrk.github.io/sherpa-article-to-video/docs/index.html)

*Dipti Kulkarni ([@cyberdrk](https://github.com/cyberdrk)), for Pocket FM. Updated 7 December 2026.*

## Summary

- **Five sample videos, one per module.** Voiced animatics, 3:07 to 6:14. First useful step at 0:10, the median.
- **Every scene cites the article.** Code and a second model check each sentence. A person approves the script before voice and render.
- **$5.66 a video, every retry included.** Summed from the five run folders' cost files.

<!-- RESULTS -->
| Module | Video (links to the article) | Format | Runtime | First step | Chapters | Rewrite rounds | Voice | Spent, all attempts | Watch |
|---|---|---|---|---|---|---|---|---|---|
| Earn | [How do I apply for a Gold contract?](https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract) | explainer | 3:12 | 0:10 | 6 | 13 | ElevenLabs | $5.36 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/video.mp4) · [screenplay](runs/s02_gold/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s02_gold) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s02_gold) |
| Write your episodes | [How to End an Episode So Listeners Tap the Next One](https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers) | long chaptered | 6:14 | 0:18 | 6 | 14 | ElevenLabs | $8.15 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/video.mp4) · [screenplay](runs/s01_cliffhangers/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s01_cliffhangers) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s01_cliffhangers) |
| Getting started | [Just opened Sherpa? Where to start and where everything is](https://sherpa.pocketfm.com/academy/getting-started/sherpa-in-five-minutes) | explainer | 3:07 | 0:05 | 8 | 8 | Kokoro (free) | $5.31 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/video.mp4) · [screenplay](runs/s03_sherpa5/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s03_sherpa5) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s03_sherpa5) |
| Build characters | [How to write a villain listeners love to hate](https://sherpa.pocketfm.com/academy/build-characters/villains-and-rivals-listeners-love-to-hate) | explainer | 4:33 | 0:06 | 5 | 4 | ElevenLabs | $4.54 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/video.mp4) · [screenplay](runs/s04_villains/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s04_villains) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s04_villains) |
| Grow your audience | [How Pocket FM Decides Who Hears Your Series](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story) | explainer | 3:50 | 0:10 | 6 | 12 | Kokoro (free) | $4.95 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/video.mp4) · [screenplay](runs/s05_listeners/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s05_listeners) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s05_listeners) |
<!-- /RESULTS -->

## Context

- **Writers watch at the end of the day, so the video sits on the article page.** It supplements the article and links back to it.
- **The academy has 58 articles and needs 55 videos.** Four short reads get an image; one long article runs in two parts.

## Limits

- **Voiced animatics.** The storyboard specifies camera moves, sound effects and illustrations; the renderer does not draw them yet.
- **Provider credit ran out on the samples.** A second Claude model reviewed, no images were made, and two videos use the free voice.
- **Music is a plain background tone made by code.** Eleven Music is chosen and not connected.
- **Public pages only.** Signed-in Sherpa screens need a demo account.
- **English only.**
- **The repo is about 500 MB.** The videos are committed so they play from the site.

## Pipeline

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

Blue is code, purple a model, orange the fact check, pink a person. Step details: [How it works](https://cyberdrk.github.io/sherpa-article-to-video/how.html).

## Run it

Set up, from the repository root:

```sh
cp .env.example .env
make setup
```

Then set `ANTHROPIC_API_KEY` in `.env`. Other keys are optional; each missing key moves one step to its fallback.

Run one article, from the repository root:

```sh
make run URL=https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers
```

The run writes to `runs/<run_id>/`. It pauses for approval; approve from the run page or with `python -m agent approve`.

Run the tests, from the repository root:

```sh
make test
```

93 tests, about 2 seconds. They include the whole run loop with stand-in stages.

## Workflows

| Workflow | Starts | Does | Cost |
|---|---|---|---|
| Run on an article | Run it tab, or Actions | Runs the pipeline, pauses for approvals, commits the run | $5.66 a video, measured |
| Regression gate | Actions, manual | Re-runs the 7 approved articles to step 7 and compares each with `reports/golden_baseline.json` | About $4.60 an article when no saved answer applies (estimate) |
| Learn from feedback | Actions, manual | Digests feedback, one model call proposes changes, code sorts them, the gate runs, a pull request goes to the owner | Cents, plus the gate |
| Smoke test, send-back | Actions, manual | One real run sends the final cut back to a chosen step | About $1 to $4 (estimate) |
| Tests | Every push | `pytest` | $0 |

Check the gate for free, from the repository root: `python scripts/regression_gate.py --dry-run`.

## Next steps

- **Restore provider credit**, then turn on the outside reviewer switch, `truth.require_independent_review` in `config/brief.yaml`.
- **Split long scenes into 4 to 6 second shots** in `agent/08_storyboard/run.py`.
- **Move the videos out of the repo.**

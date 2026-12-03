# Sherpa article to video

**An agent that turns any Sherpa academy article into a screenplay, a storyboard and a video, without inventing facts.**

[▶ Site and live runs](https://cyberdrk.github.io/sherpa-article-to-video/) · [🧭 Guided tour](https://cyberdrk.github.io/sherpa-article-to-video/?tour=1) · [📄 The note](NOTE.md) ([PDF](docs/note.pdf)) · [📊 Report cards](https://cyberdrk.github.io/sherpa-article-to-video/report.html) · [🎬 Reference videos](https://cyberdrk.github.io/sherpa-article-to-video/references.html)

## The answer

- **Five finished videos, one per module.** They run 3:07 to 6:14 and reach the first useful step at 0:10 on average.
- **Every scene cites the article.** Code and a second model check each sentence. A person approves before money is spent.
- **About $6 a video, every retry included.** A freelancer charges at least $3,500 for one of this length.
- **They are voiced animatics.** Script, on-screen text and layouts are rendered. Camera moves, sound effects and illustrations are planned, not yet made.

<!-- RESULTS -->
| Module | Article | Format | Runtime | First step | Chapters | Rewrite rounds | Voice | Spent, all attempts | Watch |
|---|---|---|---|---|---|---|---|---|---|
| Earn | [how to apply for a gold contract](https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract) | explainer | 3:12 | 0:10 | 6 | 13 | elevenlabs | $5.36 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/video.mp4) · [screenplay](runs/s02_gold/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s02_gold/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s02_gold) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s02_gold) |
| Write your episodes | [cliffhangers](https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers) | long chaptered | 6:14 | 0:18 | 6 | 14 | elevenlabs | $8.15 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/video.mp4) · [screenplay](runs/s01_cliffhangers/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s01_cliffhangers/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s01_cliffhangers) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s01_cliffhangers) |
| Getting started | [sherpa in five minutes](https://sherpa.pocketfm.com/academy/getting-started/sherpa-in-five-minutes) | explainer | 3:07 | 0:05 | 8 | 8 | kokoro | $5.31 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/video.mp4) · [screenplay](runs/s03_sherpa5/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s03_sherpa5/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s03_sherpa5) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s03_sherpa5) |
| Build characters | [villains and rivals listeners love to hate](https://sherpa.pocketfm.com/academy/build-characters/villains-and-rivals-listeners-love-to-hate) | explainer | 4:33 | 0:06 | 5 | 4 | elevenlabs | $4.54 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/video.mp4) · [screenplay](runs/s04_villains/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s04_villains/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s04_villains) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s04_villains) |
| Grow your audience | [how listeners find your story](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story) | explainer | 3:50 | 0:10 | 6 | 12 | kokoro | $4.95 | [video](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/video.mp4) · [screenplay](runs/s05_listeners/package/screenplay.md) · [storyboard](https://cyberdrk.github.io/sherpa-article-to-video/runs/s05_listeners/package/storyboard.html) · [run](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s05_listeners) · [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html#s05_listeners) |
<!-- /RESULTS -->

## The context

- **Writers look for help when they are stuck.** Pocket FM's cliffhanger video gives its first tip at 3:24 and has 411 views.
- **The academy has 58 articles.** Reads run 2 to 14 minutes. Each module gets its own video length.

## What I did

```mermaid
flowchart TB
  subgraph W["1 · Write and check"]
    direction LR
    A["📄 Article URL"]:::input --> B["Read and number<br/>every block"]:::code --> C["Plan and write<br/>the screenplay"]:::model --> D["Check every line<br/>against the article"]:::check
    D -->|a line fails| C
  end
  subgraph M["2 · Approve and make"]
    direction LR
    E["Storyboard"]:::model --> F{{"👤 Person approves"}}:::person --> G["Screens, voice,<br/>render"]:::code --> H{{"👤 Final cut"}}:::person --> I["🎬 Video, captions,<br/>report card"]:::output
  end
  W --> M
  classDef input fill:#1F3B73,stroke:#7FA6E8,color:#fff
  classDef code fill:#24425f,stroke:#7FA6E8,color:#fff
  classDef model fill:#4a2f73,stroke:#B48CE8,color:#fff
  classDef check fill:#6b2132,stroke:#E0566B,color:#fff
  classDef person fill:#F2A93B,stroke:#a8650b,color:#1C1620
  classDef output fill:#1E7A4B,stroke:#5FC08A,color:#fff
  style W fill:transparent,stroke:#7FA6E8
  style M fill:transparent,stroke:#F2A93B
```

Blue is code, purple is a model, red is the fact check, gold is a person.

- **I measured six reference videos with vidIQ.** They set the pace, the first-step target and the chapter structure. Details are on the [reference videos page](https://cyberdrk.github.io/sherpa-article-to-video/references.html).
- **One file holds every decision.** `config/brief.yaml` gives each setting a source and an owner.
- **Facts are checked three ways.** 15 code checks, a local fact-checker, and a reviewer model from another company.
- **Product screens are captured live or replaced by a designed card.** They are never mocked.

## How it worked

- **The scripts pass their checks.** Every scene cites the article, and every length sits inside its band.
- **The reviewer raised 105 objections.** One caught an invented line about contracts, which was cut.
- **Pictures are the weak point.** Frames hold 10 to 18 seconds on average, against 4 to 6 in the references.
- **Three accounts ran out overnight.** So a second Claude model reviewed, there are no illustrations, and two videos use a free voice.
- **Each video has a [report card](https://cyberdrk.github.io/sherpa-article-to-video/report.html).** It grades the screenplay, storyboard and video against the brief.

## Run it

- **On the web:** paste an article URL on the [site](https://cyberdrk.github.io/sherpa-article-to-video/). Live runs need the demo passcode.
- **On GitHub:** Actions, then *Run on an article*.
- **On your machine:** Python 3.11 and `uv`, then `make setup` and `make run URL=<article>`.
- **Tests only:** `pip install -e ".[dev]"`, then `pytest`. 69 tests run in about a second.

## Limits

- **No signed-in Sherpa screens.** The editor needs a demo account.
- **English only, as asked.**
- **No re-renders after the accounts ran out.** Fixes in the code are not yet in the videos.
- **The repo is about 480 MB.** The videos are committed so they play from the site.

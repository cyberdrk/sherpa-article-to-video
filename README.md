# Sherpa article to video

**An agent that turns any Sherpa academy article into a checked screenplay, storyboard and finished explainer video, without inventing a fact.**

[▶ Run it on an article](https://cyberdrk.github.io/sherpa-article-to-video/) · [📄 The note](NOTE.md) · [🔍 Watch a run step by step](https://cyberdrk.github.io/sherpa-article-to-video/track.html?run=s02_gold)

## Results

<!-- RESULTS -->
| Module | Article | Format | Runtime | First step | Chapters | Repairs | Cost | Watch |
|---|---|---|---|---|---|---|---|---|
| Write your episodes | cliffhangers | running | | | | | | |
| Earn | how-to-apply-for-a-gold-contract | running | | | | | | |
| Getting started | sherpa-in-five-minutes | running | | | | | | |
| Build characters | villains-and-rivals-listeners-love-to-hate | running | | | | | | |
| Grow your audience | how-listeners-find-your-story | running | | | | | | |
<!-- /RESULTS -->

- **Every number above comes from a run file.** Nothing is typed by hand.
- **Approvals:** each sample passed a human gate before anything paid was made. For these samples, Dipti delegated approval to the build session, which sent one back with notes.

## How it works

```mermaid
flowchart LR
  A[01 fetch<br/>code] --> B[02 structure<br/>code] --> C[03 route<br/>code] --> D[04 extract<br/>model]
  D --> E[05 plan<br/>model + code] --> F[06 screenplay<br/>model] --> G[07 verify<br/>code + 3 models]
  G --> H[08 storyboard<br/>model + code] --> GATE{{person approves}}
  GATE --> I[08b Sherpa screens<br/>code] --> J[08c images<br/>model + critic] --> K[09 voice] --> L[10 render<br/>code] --> M[11 master + checks<br/>code] --> N[12 package] --> O[13 library checks]
  G -. fails .-> F
  G -. wrong length .-> E
  GATE -. sent back with a note .-> F
```

- **Code** does what must give the same answer every time: fetching every tab, numbering blocks, routing, quotes, numbers, loudness.
- **Models** do what needs judgement: what matters, how to say it, which picture fits.
- **A person** approves the screenplay and storyboard before anything expensive is made, and checks figures on money videos.

## How truth is checked

1. **Provenance:** every scene cites the article blocks it came from.
2. **Code checks:** quotes word for word, every number in its cited block, made-up figures only beside "for example", no dated contest details, disclaimers carried. 16 planted errors in `tests/` must all be caught.
3. **A local fact-checker** scores each factual sentence against its source. Word-for-word lines pass at once.
4. **Two reviewer models** from other companies (Google, OpenAI) see one passage and its factual statements, and must quote the support. A reviewer that errors counts for nothing. If both fail, a different Claude model reviews, labelled "same company as writer". If none runs, the run stops.
5. **A claim registry** flags figures that other articles state differently. The video quotes its own article.

## Run it

- **On the web:** paste a Sherpa academy URL on the [run page](https://cyberdrk.github.io/sherpa-article-to-video/). It asks for the demo passcode, sent separately.
- **On GitHub:** Actions → *Run on an article* → paste the URL.
- **On your machine:** `make setup`, copy `.env.example` to `.env`, then `make run URL=<article>`. With only one model key, add `STACK=lean`.
- **Approve a gate:** `python -m agent approve <run_id> script_and_storyboard` (or `--reject "what to change"`), then run again with `--run-id <run_id>`. An approval is tied to the exact script: if the script changes, it is asked again.

## Where to look first

- `config/brief.yaml`: every setting that decides what a video is like, with its source.
- `agent/07_verify/`: the checks.
- `tests/test_truth_gates.py`: the errors it must catch.
- `references/` and the note: the measured reference videos.

## What it does not do yet

- **Signed-in Sherpa screens.** Public pages only; the editor needs a demo account.
- **Languages.** English first, as Balaji asked.
- **Vertical cutdowns.** Designed, not run.
- **Frame-counted reference shots.** Shot lengths are model estimates; YouTube blocks GitHub's machines.
- **Real viewer data.** It does not exist until videos ship.
- **Generated pictures in these samples.** The OpenAI and Google image accounts ran out of credit during the build, so the samples use designed motion graphics and live Sherpa screens. Add credit and re-run from `08c_imagery`; no code change.

## Notes

- **No article text is committed.** Articles are fetched live; the text belongs to Pocket FM.
- **The Sherpa logo** is used on end cards, as Balaji asked. All other design is our own.

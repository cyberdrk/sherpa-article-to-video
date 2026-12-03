| check | ok | note |
|---|---|---|
| secret ANTHROPIC_API_KEY | yes | present |
| secret OPENAI_API_KEY | yes | present |
| secret GOOGLE_API_KEY | yes | present |
| secret ELEVENLABS_API_KEY | yes | present |
| secret VIDIQ_API_KEY | yes | present |
| secret DEMO_PASSCODE | yes | present |
| secret RELAY_SHARED_SECRET | yes | present |
| secret CLOUDFLARE_API_TOKEN | yes | present |
| secret CLOUDFLARE_ACCOUNT_ID | yes | present |
| secret RELAY_GITHUB_TOKEN | yes | present |
| anthropic writer | yes | claude-opus-5-5: HTTP 200 |
| openai reviewer | NO | gpt-6.1-sol: HTTP 429 {
    "error": {
        "message": "You have no credits remaining. Add credits to continue using the API at https://platform.openai.com/settings/organization/billing/.",
        "type": "insufficient |
| openai models | yes | gpt-5, gpt-5-2025-08-07, gpt-5-mini, gpt-5-mini-2025-08-07, gpt-5-nano, gpt-5-nano-2025-08-07, gpt-5-pro, gpt-5-pro-2025-10-06, gpt-5-search-api, gpt-5-search-api-2025-10-14, gpt-5.1, gpt-5.1-2025-11-13, gpt-5.2, gpt-5.2-2025-12-11, gpt-5.2-pro, gpt-5.2-pro-2025-12-11, gpt-5.3-codex, gpt-5.4, gpt-5.4-2026-03-05, gpt-5.4-mini, gpt-5.4-mini-2026-03-17, gpt-5.4-nano, gpt-5.4-nano-2026-03-17, gpt-5.4-pro, gpt-5.4-pro-2026-03-05, gpt-5.5, gpt-5.5-2026-04-23, gpt-5.5-pro, gpt-5.5-pro-2026-04-23, gpt-5.6-luna, gpt-5.6-sol, gpt-5.6-terra, gpt-6-astra, gpt-6-astra-healthcare, gpt-6-luna, gpt-6-sol, gpt-6.1-sol, gpt-6.1-sol-healthcare, gpt-6.1-terra, gpt-6.2-astra |
| google models | yes | gemini-2.5-flash-image, gemini-3-flash-preview, gemini-3.1-pro-preview, gemini-3.1-pro-preview-customtools, gemini-3.1-flash-lite-preview, gemini-3.1-flash-lite, gemini-3-pro-image-preview, gemini-3-pro-image, gemini-3.1-flash-image-preview, gemini-3.1-flash-image, gemini-3.1-flash-lite-image, gemini-3.5-flash, gemini-3.5-flash-lite, gemini-3.5-transcribe, gemini-3.6-flash, gemini-3.7-flash, gemini-3.8-flash, gemini-4-argon, gemini-4-carbon, gemini-4-hydrogen, gemini-4-neon, gemini-3.1-flash-tts-preview, gemini-3.8-flash-tts, gemini-3.8-flash-lite-tts, gemini-3.5-transcribe-live, gemini-3.1-flash-live-preview, gemini-3.8-live, gemini-3.8-live-extended-thinking, gemini-4-live, gemini-3.5-live-translate-preview, gemini-4-live-translate |
| elevenlabs | yes | plan payg; 23 voices |
| sherpa reachable | yes | HTTP 200, 375726 chars (server HTML; the headless browser renders the rest) |
| youtube reachable | NO | o manually pass cookies. Also see  https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies  for tips on effectively exporting YouTube cookies |
| github pages | yes | HTTP 200 build_type=workflow |
| workflow permissions | NO | HTTP 403  |
| cloudflare token | yes | HTTP 200 |
| relay github token | yes | HTTP 200 |
| image openai | NO | openai:gpt-image-2: HTTP 429: You have no credits remaining. Add credits to continue using the API at https://platform.openai.com/settings/organization/billing/. |
| image google | NO | google:gemini-3-pro-image: HTTP 429: You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g; google:gemini-3.1-flash-image: HTTP 429: You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g; google:gemini-2.5-flash-image: HTTP 429: You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g |

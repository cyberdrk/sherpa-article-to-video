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
| openai reviewer | NO | gpt-6.1-sol: HTTP 401 {
  "error": {
    "message": "Your API key has expired. Create a new API key to continue.",
    "type": "invalid_request_error",
    "code": "expired_secret_key",
    "param": null
  },
  "status": 4 |
| openai models | NO | HTTP 401 |
| google models | yes | gemini-2.5-flash-image, gemini-3-flash-preview, gemini-3.1-pro-preview, gemini-3.1-pro-preview-customtools, gemini-3.1-flash-lite-preview, gemini-3.1-flash-lite, gemini-3-pro-image-preview, gemini-3-pro-image, gemini-3.1-flash-image-preview, gemini-3.1-flash-image, gemini-3.1-flash-lite-image, gemini-3.5-flash, gemini-3.5-flash-lite, gemini-3.5-transcribe, gemini-3.6-flash, gemini-3.7-flash, gemini-3.8-flash, gemini-4-argon, gemini-4-carbon, gemini-4-hydrogen, gemini-4-neon, gemini-3.1-flash-tts-preview, gemini-3.8-flash-tts, gemini-3.8-flash-lite-tts, gemini-3.5-transcribe-live, gemini-3.1-flash-live-preview, gemini-3.8-live, gemini-3.8-live-extended-thinking, gemini-4-live, gemini-3.5-live-translate-preview, gemini-4-live-translate |
| elevenlabs | NO | plan HTTP 401; 0 voices |
| sherpa reachable | yes | HTTP 200, 398926 chars (server HTML; the headless browser renders the rest) |
| youtube reachable | NO | o manually pass cookies. Also see  https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies  for tips on effectively exporting YouTube cookies |
| github pages | yes | HTTP 200 build_type=workflow |
| workflow permissions | NO | HTTP 403  |
| cloudflare token | yes | HTTP 200 |
| cloudflare account | NO | token sees 0 account(s); saved ID is 32 hex characters; matches one: no; KV list: HTTP 401 Authentication error; Workers list: HTTP 401 Authentication error |
| relay github token | yes | HTTP 200 |
| image openai | NO | openai:gpt-image-2: HTTP 401: Your API key has expired. Create a new API key to continue. |
| image google | NO | google:gemini-3-pro-image: HTTP 402: Your prepayment credits are depleted. Please go to AI Studio at https://aistudio.google.com/projects to manage your project and billing. Lea; google:gemini-3.1-flash-image: HTTP 402: Your prepayment credits are depleted. Please go to AI Studio at https://aistudio.google.com/projects to manage your project and billing. Lea; google:gemini-2.5-flash-image: HTTP 402: Your prepayment credits are depleted. Please go to AI Studio at https://aistudio.google.com/projects to manage your project and billing. Lea |

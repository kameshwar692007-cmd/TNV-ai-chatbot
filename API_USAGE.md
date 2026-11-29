# API quick reference — TNV Chatbot MVP

## Endpoints

- `GET /health` — API process health only; **does not** certify that the DeepSeek model is loaded.
- `POST /v1/chat` — model-backed conversation response, requires `Authorization: Bearer <TNV_API_KEY>`.

## Request body

```json
{"messages":[{"role":"user","content":"Explain volunteering in one sentence."}],"max_tokens":128}
```

Allowed roles: `user`, `assistant`. Supply 1–12 messages, max 2,000 characters per message; the final message must be from `user`. `max_tokens` may be 1–256 by default, configurable server-side.

## Success (example schema)

```json
{"reply":"Example model response","model":"DeepSeek-R1-Distill-Qwen-1.5B","request_id":"generated-uuid"}
```

## Errors

- `400` invalid input
- `401` missing/invalid API key
- `413` request too large
- `502` inference returned an error or malformed output
- `503` inference service unavailable or timed out

## Python integration from another trusted backend

```python
import os
import requests

response = requests.post(
    os.environ["TNV_AI_URL"].rstrip("/") + "/v1/chat",
    headers={"Authorization": "Bearer " + os.environ["TNV_AI_KEY"]},
    json={"messages": [{"role": "user", "content": "Hello"}], "max_tokens": 128},
    timeout=240,
)
response.raise_for_status()
print(response.json()["reply"])
```

**Do not put the reusable `TNV_AI_KEY` inside browser JavaScript or a public React environment variable.** Use a trusted application backend to call the API. React's key field in this MVP is solely a private developer-demo shortcut.

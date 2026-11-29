# TNV AI Chatbot — Day 10 acceptance / handover checklist

Status as prepared: **source handover; live completion unverified**. Do not declare full acceptance until the checked items are observed in your environment.

| Acceptance criterion (TNV IEEE 1058 plan) | Current evidence | Status |
| --- | --- | --- |
| Model answers representative prompt | `backend/live_smoke_test.py` provided; actual llama.cpp model not executed here | NOT VERIFIED |
| React completes chat round trip | UI connects to `/v1/chat`; needs browser and running services | NOT VERIFIED |
| Independent authorized client calls the API | `backend/live_smoke_test.py` sends direct requests | NOT VERIFIED |
| Invalid API keys rejected | Unit test exists; cannot execute here without Flask dependencies | SOURCE REVIEWED |
| Repeatable setup steps | `README.md`, `.env.example` and commands supplied | DOCUMENTED |
| Measured latency, memory, quality | Test templates below; no runtime measurements available | NOT MEASURED |
| Oracle deployment | Cloud credentials and VM access not supplied | NOT DEPLOYED |

## Required final verification on your machine

1. Install dependencies and start the local `llama-server` with the specified GGUF model.
2. Start Flask with your generated `TNV_API_KEY` in `backend/.env`.
3. Run `python -m pytest -q` in `backend`; record number passed.
4. Run `python live_smoke_test.py --key YOUR_LOCAL_KEY` in `backend`. Don't share the real key.
5. Start React with `npm run dev`, open `http://localhost:5173`, and ask a question.
6. Confirm the `/v1/chat` test succeeds from another process and invalid keys are rejected.
7. Record observed completion time, estimated memory use, example response quality, and whether hosting is local or cloud.

## Measurements to fill after live testing

- Test date:
- Model file and quantization:
- Runtime/build and operating system:
- Device / VM specifications:
- First successful request (yes/no):
- Representative prompt and quality assessment:
- End-to-end latency (seconds):
- Generation throughput if available (tokens/s):
- Peak process or host RAM:
- API test results:
- Browser test result:
- Hosting status (LOCAL / ORACLE / OTHER):
- Known issues:

## Scope and safety

- This is a **single-model chatbot MVP**, not a custom inference engine or an autonomous agent.
- A browser-entered shared API key is acceptable only during a supervised local demo. Never deploy that key in a public client.
- For public release add HTTPS, trusted server-side authentication, per-client rate limiting and a proper WSGI server.
- Keep the inference server bound to loopback and keep secrets/model files out of Git.
- A local demonstration **does not** satisfy Oracle-hosted delivery; report that difference to the project owner.

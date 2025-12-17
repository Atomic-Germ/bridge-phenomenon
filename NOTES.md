Bridge MCP — Notes & integration guidelines

- Principle: Present workflows to the model as a short, structured ritual with stages (Approach, Threshold, Trial, Revelation). Keep each stage concise (1 sentence) and include an explicit action and metaphor when possible.
- Cicada insights: The server fetches `nexon33/cicada3301` README (public) and summarizes it into short symbolic cues. Avoid quoting verbatim to reduce noise.
- Ollama: The server will try HTTP and then CLI for local Ollama. If neither are available, it returns conservative fallback outputs.
- Mode Manager: Use `mode_manager_prepare_memory` to export memory payloads that can be manually synced with Mode Manager tools. The server does not yet call VS Code Mode Manager APIs directly.
- Simple mode: If `BRIDGE_SIMPLE_MODE=1`, the server produces minimal and explicit outputs to help weaker models follow steps.

Suggested prompt pattern for models:

"You are a ritual guide. Given intent: {intent} and cues: {cues}, return a short INTRO sentence, then N STEPS (one per line), a short SAYING, and a 5-word MOTTO. Keep each line short and actionable."

Security & licensing

- Content fetched from GitHub repositories is public; the server caches readme content locally but does not claim ownership.

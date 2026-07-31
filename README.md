# Claude Haiku Chat

A conversational chatbot built on top of Anthropic's Claude API, with a Flask backend and a streaming, real-time chat interface.

## Features

- 🔄 **Multi-turn conversation** — full chat history is sent with every request for context-aware replies
- ⚡ **Streaming responses** — replies render token-by-token via Server-Sent Events (SSE) for a real-time typing effect
- 📚 **Custom knowledge base** — the system prompt is built from a scraped knowledge file, letting the bot answer questions grounded in specific content
- 🧠 **Powered by Claude** — uses Anthropic's Claude Haiku model for fast, capable responses
- 🎛️ **Configurable system prompt** — easily change the bot's persona, scope, or knowledge source

## Architecture

```mermaid
flowchart TD
    A[User types message<br>in browser UI] --> B[POST /api/chat<br>Flask route]
    B --> C{Build request}
    C --> D[System prompt<br>from config.py]
    C --> E[Conversation history<br>from client]
    D --> F[Anthropic Claude API<br>messages.stream]
    E --> F
    F -->|SSE: content_block_delta| G[Stream tokens back<br>to browser]
    G --> H[UI renders text<br>as it arrives]
    F -->|on completion| I[Final usage stats<br>input / cached / output tokens]
    I --> G

    subgraph Startup
        K[scripts/scrape.py] --> L[data/knowledge.txt]
        L --> D
    end
```

### Request flow, step by step

1. **Startup (one-time):** `scripts/scrape.py` builds `data/knowledge.txt`, which becomes the knowledge base baked into the system prompt.
2. **User sends a message** from the browser UI (`app/templates/index.html`).
3. **Flask route (`/api/chat`)** receives the full message history as JSON.
4. **Request assembly:** the system prompt (with knowledge base + caching) and the message history are combined into a single API call.
5. **Streaming call to Claude:** `client.messages.stream(...)` opens a streaming connection to Anthropic's API.
6. **Tokens stream back** as Server-Sent Events, and the Flask route forwards each text chunk to the browser as it arrives.
7. **On completion**, token usage (input/cached/output) is sent back in a final event for visibility into cost/performance.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| LLM | Anthropic Claude API (`claude-haiku-4-5`) |
| Streaming | Server-Sent Events (SSE) |
| Frontend | HTML (templated via Flask) |
| Config | `python-dotenv` for environment variables |

## Project Structure

```
claude-haiku-chat/
├── app/
│   ├── __init__.py       # Flask app factory
│   ├── config.py         # Model config + system prompt builder
│   ├── routes.py         # /api/chat streaming endpoint
│   └── templates/
│       └── index.html    # Chat UI
├── scripts/
│   ├── chat.py           # CLI chat script
│   └── scrape.py         # Builds the knowledge base
├── run.py                # App entry point
├── requirements.txt
└── .gitignore
```

## Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/sriyakay-cpu/claude-haiku-chat.git
   cd claude-haiku-chat
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Add your API key to a `.env` file in the project root:
   ```
   ANTHROPIC_API_KEY=your_key_here
   ```
4. (Optional) Build the knowledge base:
   ```bash
   python scripts/scrape.py
   ```
5. Run the app:
   ```bash
   python run.py
   ```

## How the Model Can Be Extended

- **Prompt Engineering** — refine `SYSTEM_PROMPT` in `config.py`
- **Few-Shot Examples** — add example exchanges to the system prompt
- **Retrieval-Augmented Generation (RAG)** — extend `scrape.py` / `knowledge.txt` to pull from more sources
- **Fine-Tuning** — for highly specialized use cases beyond prompting

import json
import anthropic
from flask import Blueprint, render_template, request, Response, stream_with_context

from .config import MODEL, SYSTEM_PROMPT

bp = Blueprint("main", __name__)
_client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from environment


@bp.route("/")
def index():
    return render_template("index.html")


@bp.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    messages = data.get("messages", [])

    def generate():
        with _client.messages.stream(
            model=MODEL,
            max_tokens=16000,
            thinking={"type": "adaptive"},
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=messages,
        ) as stream:
            for event in stream:
                if event.type == "content_block_delta" and event.delta.type == "text_delta":
                    yield f"data: {json.dumps({'text': event.delta.text})}\n\n"

            final = stream.get_final_message()
            u = final.usage
            usage = {
                "input_tokens": u.input_tokens,
                "cached_tokens": getattr(u, "cache_read_input_tokens", 0),
                "output_tokens": u.output_tokens,
            }

        yield f"data: {json.dumps({'done': True, 'usage': usage})}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

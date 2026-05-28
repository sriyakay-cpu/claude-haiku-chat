"""CLI chat interface — run from the project root: python scripts/chat.py"""

import sys
import pathlib
import anthropic
from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent.parent / ".env")

MODEL = "claude-haiku-4-5-20251001"
SYSTEM_PROMPT = "You are a helpful assistant."
client = anthropic.Anthropic()


def chat():
    messages = []
    turn = 0
    print(f"Claude Chat  (model: {MODEL})")
    print("Commands: 'quit'/'exit' to end  |  'clear' to reset  |  '/help' for help\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            sys.exit(0)

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit"):
            print("Goodbye!")
            break

        if user_input.lower() == "clear":
            messages.clear()
            turn = 0
            print("Conversation cleared.\n")
            continue

        if user_input.lower() == "/help":
            print(
                "\nCommands:\n"
                "  quit / exit  — end the session\n"
                "  clear        — reset conversation history\n"
                "  /help        — show this message\n"
            )
            continue

        messages.append({"role": "user", "content": user_input})
        turn += 1
        print("Claude: ", end="", flush=True)
        response_text = ""

        with client.messages.stream(
            model=MODEL,
            max_tokens=4096,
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
                    print(event.delta.text, end="", flush=True)
                    response_text += event.delta.text

            if turn % 5 == 0:
                final = stream.get_final_message()
                u = final.usage
                cached = getattr(u, "cache_read_input_tokens", 0)
                print(
                    f"\n\n[Turn {turn} | in: {u.input_tokens} "
                    f"cached: {cached} out: {u.output_tokens}]"
                )

        print()
        messages.append({"role": "assistant", "content": response_text})


if __name__ == "__main__":
    chat()

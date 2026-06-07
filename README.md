Project Overview
This is a conversational chatbot built on top of Anthropic's Claude API. It allows users to have natural language conversations
through a simple interface, powered by Claude's large language model running in the cloud.
The bot accepts user messages, sends them to the Claude API, and streams back intelligent, context-aware responses.

Multi-turn conversation with memory of chat history
 Streaming responses for a real-time typing effect
 Powered by Claude — one of the most capable LLMs available
 Easily customizable system prompt to change bot personality/role


The chatbot follows a simple request-response loop:
User Input
    │
    ▼
Build message history  ──► [system prompt + past messages + new user message]
    │
    ▼
POST to Anthropic API  ──► model: claude-sonnet-4-20250514
    │
    ▼
Stream response back
    │
    ▼
Append to history & display
Core Code
pythonimport os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

SYSTEM_PROMPT = """You are a helpful assistant. Answer clearly and concisely."""

conversation_history = []

def chat(user_message: str) -> str:
    conversation_history.append({
        "role": "user",
        "content": user_message
    })

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=conversation_history
    )

    assistant_message = response.content[0].text

    conversation_history.append({
        "role": "assistant",
        "content": assistant_message
    })

    return assistant_message


if __name__ == "__main__":
    print("Chatbot ready. Type 'quit' to exit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit"):
            break
        if user_input:
            reply = chat(user_input)
            print(f"\nBot: {reply}\n")


            How the Model Can Be Trained?

            Strategy 1: Prompt Engineering
            Strategy 2: Few-Shot Examples
            Strategy 3: Fine-Tuning
            Strategy 4: Retrieval-Augmented Generation 


            This is ideal for chatbots that need to answer questions about your specific documents without any fine-tuning.


 


import anthropic
from dotenv import load_dotenv

load_dotenv()

# Claude Sonnet model
MODEL = "claude-sonnet-5-5"

client = anthropic.Anthropic()


def ask(prompt):
    response = client.messages.create(
        model=MODEL,
        max_tokens=500,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return "".join(
        block.text
        for block in response.content
        if block.type == "text"
    )


def main():
    print("\nClaude Sonnet Chatbot")
    print("Temperature controls are not supported by this API. Type 'exit' to stop.\n")

    while True:
        prompt = input("You: ").strip()

        if not prompt:
            continue

        if prompt.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        try:
            reply = ask(prompt)

        except anthropic.AuthenticationError:
            print("Invalid API key. Check ANTHROPIC_API_KEY in your .env file.")
            break

        except anthropic.APIStatusError as e:
            print(f"API error {e.status_code}: {e.message}\n")
            continue

        except anthropic.APIConnectionError:
            print("Network error. Check your internet connection.\n")
            continue

        print(f"\nClaude: {reply}\n")


if __name__ == "__main__":
    main()

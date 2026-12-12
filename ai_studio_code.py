from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()  # reads GEMINI_API_KEY from the .env file

client = genai.Client()

MODEL = "gemini-4-hydrogen"
SYSTEM_PROMPT = (
    "You are a friendly college student information assistant. "
    "Your task is to collect specific details about a student, "
    "including their name, department, semester, USN, academic interests, "
    "skills, hobbies, and career goals. Ask relevant questions one at a time, "
    "remember previous answers, and provide a well-organized student profile "
    "at the end of the conversation."
)

# MODEL = "gemini-4-neon"
# SYSTEM_PROMPT = (
#     "You are a police sketch artist. You need to collect specific details "
#     "about this individual being sketched"
# )

# MODEL = "gemini-4-carbon"
# SYSTEM_PROMPT = (
#     "You are a police sketch artist. You need to collect specific details "
#     "about this individual being sketched"
# )

BLOCKED_FINISH_REASONS = {
    types.FinishReason.SAFETY,
    types.FinishReason.PROHIBITED_CONTENT,
    types.FinishReason.BLOCKLIST,
    types.FinishReason.SPII,
}


def ask_gemini(contents):
    return client.models.generate_content(
        model=MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
        ),
    )


def main():
    conversation = []  # sent to Gemini so it remembers earlier answers
    chat_history = []  # used by the 'history' command

    while True:
        user_input = input("Please Provide specific details about the student: ").strip()

        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
        if user_input.lower() == "history":
            print("\n--- Chat History ---")
            for i, (u, b) in enumerate(chat_history):
                print(f"{i+1}. You: {u}\n ChatBot: {b}")
            print("--------------\n")
            continue

        messages = conversation + [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_input)],
            )
        ]

        try:
            response = ask_gemini(messages)
        except errors.APIError as e:
            if e.code in (400, 401, 403):
                print("Invalid API key or permissions. Check GEMINI_API_KEY in your .env file.")
                break
            print(f"API error {e.code}: {e.message}\n")
            continue
        except (ConnectionError, TimeoutError, OSError):
            print("Network error. Check your internet connection.\n")
            continue

        candidate = response.candidates[0] if response.candidates else None
        if (
            not candidate
            or candidate.finish_reason in BLOCKED_FINISH_REASONS
            or not response.text
        ):
            print("\nChatBot: Sorry, I can't help with that request.\n")
            continue

        reply = response.text
        conversation = messages + [
            types.Content(
                role="model",
                parts=[types.Part.from_text(text=reply)],
            )
        ]
        chat_history.append((user_input, reply))

        print("\nChatBot:", reply)
        print("To end chat, please type 'exit' or 'quit'. Type 'history' to view past conversations.\n")


if __name__ == "__main__":
    main()
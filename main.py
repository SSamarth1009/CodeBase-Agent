import argparse

from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL
from agent import ask_agent


def main():
    parser = argparse.ArgumentParser(
        description="CodeBase Agent"
    )

    parser.add_argument(
        "--repo",
        required=True,
        help="Path to the repository to investigate.",
    )

    args = parser.parse_args()

    client = OpenAI(api_key=OPENAI_API_KEY)

    print()
    print("Codebase Agent")
    print(f"Repository: {args.repo}")
    print()
    
    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not question:
            continue

        print()
        print("[AGENT] Investigating...")
        
        answer = ask_agent(
            client=client,
            model=OPENAI_MODEL,
            repo_path=args.repo,
            question=question,
        )

        print()
        print("Agent:")
        print(answer)
        print()

if __name__ == "__main__":
    main()
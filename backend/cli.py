"""
Run with: python cli.py
"""

import sys
from dotenv import load_dotenv

load_dotenv()

from github_loader import clone_repository, read_repository_files, _repo_name_from_url
from rag import build_index
from graph import run_graph


def main():
    print("=" * 50)
    print("  RepoPilot Lite (terminal mode)")
    print("=" * 50)

    url = input("\nPaste a GitHub repo URL: ").strip()
    if not url:
        print("No URL provided. Exiting.")
        sys.exit(1)

    repo_name = _repo_name_from_url(url)

    print(f"\nCloning '{repo_name}'...")
    try:
        local_path = clone_repository(url)
    except Exception as e:
        print(f"Failed to clone repo: {e}")
        sys.exit(1)

    print("Reading files...")
    documents = read_repository_files(local_path)
    if not documents:
        print("No indexable files found (.py, .js, .ts, .md, .json). Exiting.")
        sys.exit(1)

    print(f"Indexing {len(documents)} files...")
    build_index(repo_name, documents)

    print(f"\n'{repo_name}' is ready. Ask anything about it.")
    print("Try: 'Summarize this repository' or 'Where should I start as a new contributor?'")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not question:
            continue

        try:
            result = run_graph(repo_name, question)
            print(f"\n[{result['task_type']}] RepoPilot: {result['answer']}\n")
        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()

from manager import run_manager


def main():
    print("=" * 50)
    print(" INTELLIGENT MULTI-AGENT SYSTEM")
    print("=" * 50)

    task = input("\nEnter your task: ")
    state = run_manager(task)

    print("\n" + "=" * 50)
    print(" RESEARCH")
    print("=" * 50)
    print(state["research"])

    print("\n" + "=" * 50)
    print(" CODE")
    print("=" * 50)
    print(state["code"])

    print("\n" + "=" * 50)
    print(" REVIEW")
    print("=" * 50)
    review_out = state["review"]
    if isinstance(review_out, dict):
        print(f"Status: {review_out.get('status', '')}")
        print(review_out.get("feedback", ""))
    else:
        print(review_out)


if __name__ == "__main__":
    main()

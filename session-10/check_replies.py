"""Session 10, Exercise 3: test read_reply on five saved replies.

Run it from the session-10 folder:

    python check_replies.py

saved_replies.json holds five replies to the question "How long do I have
to fight a parking ticket?" They were written for this exercise, to cover
the ways a reply goes wrong. Two should pass your checks and three should
not.

This script gives each reply to read_reply in answer.py and tells you
whether read_reply did the right thing with it. It doesn't call a model.

To read the replies themselves:

    python check_replies.py --show
"""
import argparse
import json
from pathlib import Path

from answer import read_reply
from search import load_chunks, where

FOLDER = Path(__file__).parent
REPLIES_FILE = FOLDER / "saved_replies.json"

# The passages the model was given when it wrote these replies.
GIVEN_IDS = [
    "parking-permit-regulations-p3-c0",
    "parking-permit-regulations-p3-c1",
    "parking-permit-regulations-p1-c1",
    "impact-report-curb-cameras-p4-c0",
]


def main():
    parser = argparse.ArgumentParser(description="Test read_reply on five saved replies.")
    parser.add_argument("--show", action="store_true", help="print each reply")
    args = parser.parse_args()

    chunks_by_id = {chunk["id"]: chunk for chunk in load_chunks()}
    given = [chunks_by_id[chunk_id] for chunk_id in GIVEN_IDS]
    replies = json.loads(REPLIES_FILE.read_text(encoding="utf-8"))

    print("The passages the model was given: " + ", ".join(sorted(set(where(chunk) for chunk in given))))
    print()

    right = 0
    for saved in replies:
        if args.show:
            print(f"----- Reply {saved['name']} -----")
            print(saved["reply"])
            print()
        try:
            result = read_reply(saved["reply"], given)
            problem = None
        except Exception as error:
            result = None
            problem = str(error) or type(error).__name__

        if saved["should_pass"]:
            if result is None:
                print(f"❌ Reply {saved['name']} is a good reply, but read_reply raised an error: {problem}")
                print(f"   Why it is good: {saved['why']}")
            elif not isinstance(result, dict) or set(result) != {"answer", "sources", "covered"}:
                print(f"❌ Reply {saved['name']}: read_reply should return a dictionary with answer, sources and covered.")
            elif result["covered"] is not True or not result["sources"]:
                print(f"❌ Reply {saved['name']} lists a source and says the documents covered the question, "
                      "but read_reply did not pass those on.")
            else:
                print(f"✅ Reply {saved['name']} passed, as it should. Sources: {', '.join(result['sources'])}")
                right += 1
        else:
            if result is None:
                print(f"✅ Reply {saved['name']} was turned away, as it should be. Your error said: {problem}")
                right += 1
            else:
                print(f"❌ Reply {saved['name']} should not pass, but read_reply accepted it.")
                print(f"   What is wrong with it: {saved['why']}")
        if args.show:
            print()

    print()
    if right == len(replies):
        print("All five handled correctly. Now try: python answer.py \"How long do I have to fight a parking ticket?\" --bad-first-reply")
    else:
        print(f"{right} of {len(replies)} handled correctly.")


if __name__ == "__main__":
    main()

"""Session 10: ask several test questions at once and save every answer.

Run it from the session-10 folder, after each change you make to answer.py:

    python try_answers.py --label "starter"
    python try_answers.py --label "answer only from the passages"

It asks six of the questions in questions.csv, prints one line for each,
and saves everything in the runs folder under the label you gave. Two of
the six are questions the documents can't answer.

To ask all 18 questions (about a minute, and 18 calls to the model):

    python try_answers.py --label "starter" --all

To read one saved answer in full, with the passages the model was given:

    python try_answers.py --read runs/starter.json q05

Add --search or --k to change the search, the same as in answer.py.

This is a small version of `python run_eval.py` in your Project 2
repository: change one thing, run the same questions, compare.
"""
import argparse
import csv
import importlib
import json
import re
from pathlib import Path

from search import MODES, NEEDS_EMBEDDINGS, load_chunks, load_vectors, search, where

FOLDER = Path(__file__).parent
QUESTIONS_FILE = FOLDER / "questions.csv"
RUNS_FOLDER = FOLDER / "runs"

# The six questions asked when --all is left off.
SHORT_LIST = ["q01", "q04", "q05", "q13", "q16", "q18"]


def read_questions():
    with open(QUESTIONS_FILE, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def page_was_found(row, chunks):
    """Did the search return a chunk from every place questions.csv says the answer is?

    Returns "yes", "part" (some of the places), "no", or "-" when the
    documents can't answer the question.
    """
    places = []
    for place in row["sources"].split(";"):
        if place.strip():
            source, page = place.strip().split("#")
            places.append((source, int(page)))
    if not places:
        return "-"
    found = [
        (source, page) for source, page in places
        if any(chunk["source"] == source and chunk["page"] <= page <= chunk["last_page"] for chunk in chunks)
    ]
    if len(found) == len(places):
        return "yes"
    return "part" if found else "no"


def one_line(text, length):
    text = " ".join(str(text).split())
    return text if len(text) <= length else text[:length - 3] + "..."


def run(args):
    answer_file = importlib.import_module(Path(args.file).stem)
    rows = read_questions()
    if not args.all:
        rows = [row for row in rows if row["id"] in SHORT_LIST]

    chunks = load_chunks()
    vectors = load_vectors(chunks) if args.search in NEEDS_EMBEDDINGS else None

    print(f"Label:  {args.label}")
    print(f"Search: {args.search}, {args.k} chunks for each question")
    print()
    print("Page found: did the search return the page that holds the answer?")
    print("Phrase:     does the answer contain the expected phrase from questions.csv?")
    print("Covered:    did the assistant say the documents cover the question?")
    print("A dash means the documents can't answer that question, so there is nothing to find.")
    print()
    print(f"{'Id':<5} {'Page found':<11} {'Phrase':<7} {'Covered':<8} Answer")
    print("-" * 120)

    saved = []
    for row in rows:
        found = [chunk for chunk, _ in search(row["question"], args.search, chunks, vectors, args.k)]
        outcome = answer_file.generate_answer(row["question"], found)
        result = outcome["result"]
        page_found = page_was_found(row, found)
        if result is None:
            answer, covered, phrase = "", "", "-"
            shown = "❌ no usable answer: " + outcome["problem"]
        else:
            answer = result["answer"]
            covered = "yes" if result["covered"] else "no"
            phrase = "-" if not row["expected_phrase"] else (
                "yes" if row["expected_phrase"].lower() in answer.lower() else "no")
            shown = answer
        print(f"{row['id']:<5} {page_found:<11} {phrase:<7} {covered:<8} {one_line(shown, 85)}")
        saved.append({
            "id": row["id"],
            "question": row["question"],
            "expected_answer": row["expected_answer"],
            "expected_sources": row["sources"],
            "page_found": page_found,
            "phrase": phrase,
            "answer": answer,
            "sources": result["sources"] if result else [],
            "covered": result["covered"] if result else None,
            "problem": outcome["problem"],
            "replies": outcome["replies"],
            "given": [{"id": chunk["id"], "where": where(chunk), "text": chunk["text"]} for chunk in found],
        })

    RUNS_FOLDER.mkdir(exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", args.label.lower()).strip("-") or "run"
    run_file = RUNS_FOLDER / f"{name}.json"
    run_file.write_text(json.dumps({"label": args.label, "search": args.search, "k": args.k,
                                    "instructions": answer_file.SYSTEM_PROMPT, "answers": saved},
                                   indent=2, ensure_ascii=False), encoding="utf-8")
    print("-" * 120)
    print(f"Saved in runs/{run_file.name}. To read one in full: python try_answers.py --read runs/{run_file.name} {rows[0]['id']}")


def read_one(run_path, question_id):
    path = Path(run_path)
    if not path.exists():
        raise SystemExit(f"❌ There is no file at {run_path}. Look in the runs folder for the name.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    matches = [answer for answer in saved["answers"] if answer["id"] == question_id]
    if not matches:
        ids = ", ".join(answer["id"] for answer in saved["answers"])
        raise SystemExit(f"❌ {question_id} is not in that file. It holds: {ids}")
    answer = matches[0]

    print(f"Run: {saved['label']}   Search: {saved['search']}, {saved['k']} chunks")
    print()
    print(f"Question ({answer['id']}): {answer['question']}")
    print()
    print("The assistant's answer:")
    print(answer["answer"] or f"(no usable answer: {answer['problem']})")
    print()
    if answer["sources"]:
        print("Sources it listed:", ", ".join(answer["sources"]))
    if answer["covered"] is False:
        print("It said the documents don't cover this question.")
    print()
    print("Expected answer:", answer["expected_answer"])
    print("Where the answer is:", answer["expected_sources"] or "nowhere, the documents can't answer this")
    print()
    print(f"The {len(answer['given'])} passages the model was given:")
    for number, chunk in enumerate(answer["given"], start=1):
        print()
        print(f"--- {number}. {chunk['where']} ---")
        print(chunk["text"])


def main():
    parser = argparse.ArgumentParser(description="Ask several test questions and save every answer.")
    parser.add_argument("--label", help="a short name for this run, like \"starter\"")
    parser.add_argument("--all", action="store_true", help="ask all 18 questions, not only six")
    parser.add_argument("--search", default="hybrid", choices=MODES, help="which kind of search finds the chunks")
    parser.add_argument("--k", type=int, default=4, help="how many chunks the model is given")
    parser.add_argument("--file", default="answer.py", help="the file that holds generate_answer (answer.py)")
    parser.add_argument("--read", nargs=2, metavar=("RUN_FILE", "QUESTION_ID"),
                        help="print one saved answer in full, like: --read runs/starter.json q05")
    args = parser.parse_args()

    if args.read:
        read_one(*args.read)
        return
    if not args.label:
        raise SystemExit('❌ Give this run a label, like: python try_answers.py --label "starter"')
    run(args)


if __name__ == "__main__":
    main()

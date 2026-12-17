# Session 10: Building the Full RAG Pipeline & Structured Outputs

Tonight's scripts cover the last two steps of the pipeline, retrieve and
generate, on the three Larkhaven sample documents.

## Setup

1. Check that your key still works. Keys made in Session 1 have expired.
   From the top folder of this repository:

       python setup_check.py

   If it reports a problem with the key, run `python setup_check.py --switch`
   and paste the key you made for Project 2.

2. Install what the search scripts need (skip this if you did it in Session 9
   in this same Codespace):

       pip install fastembed numpy

3. Move into this folder. Run every command below from here.

       cd session-10

## Part 1: Better search

`search.py` and `score.py` are the Session 9 scripts with one more kind of
search added, `rerank`.

    python search.py "How long do I have to fight a parking ticket?" hybrid
    python search.py "How long do I have to fight a parking ticket?" rerank
    python score.py all
    python score.py all --by-question

The first search downloads the embedding model and embeds every chunk. The
first `rerank` search also downloads the reranking model. Both run on your
own computer, with no API key.

## Part 2: From passages to an answer

`answer.py` searches for chunks, gives them to the model with the question,
and prints the answer.

    python answer.py "How long do I have to fight a parking ticket?"
    python answer.py "How long do I have to fight a parking ticket?" --show-prompt

There are three exercises, all in `answer.py`. After each one, run the same
six test questions and compare with the run before:

    python try_answers.py --label "starter"

| Exercise | What you change | What to look for |
| --- | --- | --- |
| 1. The instructions | `SYSTEM_PROMPT` | Answers get shorter and stick to the passages. Check q04: does it say $40 or $50? |
| 2. Label each passage | `build_prompt` | The answer can say which file and page it came from. |
| 3. Check the reply | `SYSTEM_PROMPT` and `read_reply` | `python check_replies.py` shows five ✅ lines, and the Covered column says "no" for q16 and q18. |

When Exercise 3 is done, see what happens when the model's first reply is
not usable:

    python answer.py "How long do I have to fight a parking ticket?" --bad-first-reply

## Part 3: Is the answer right?

`saved_answers.json` holds one answer to each of the 18 questions, from a
finished version of tonight's exercises. To read one in full, next to the
passages the model was given:

    python try_answers.py --read saved_answers.json q08

We score five together: q08, q16, q05, q04 and q01. The other thirteen are
there for practice.

For a wrong answer, look at the passages first. If the passage with the
answer is not there, the search missed it. If it is there, the answer went
wrong.

## The files

- `chunks.json` and `questions.csv` are the same as in Session 9: the three
  sample documents cut every 500 characters, and 18 test questions.
- `saved_replies.json` holds five replies written for Exercise 3. Two are
  good and three have something wrong with them.
- `try_answers.py` saves each run in a `runs` folder.
- `saved_answers.json` holds the 18 saved answers for Part 3.

## In your Project 2 repository

| Tonight | In your project |
| --- | --- |
| `search.py`: `search_hybrid`, `merge_by_rank`, `rerank` | `pipeline/retrieve.py`: `search_improved` |
| `answer.py`: `SYSTEM_PROMPT`, `build_prompt`, `read_reply` | `pipeline/generate.py`: the same three names |
| The second try in `generate_answer` | The second try you build in `generate_answer` |
| `try_answers.py` | `python run_eval.py` |
| Reading a saved answer and its passages | The `runs` folder and `hand_scores.csv` |

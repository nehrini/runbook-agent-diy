import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from pathlib import Path

import anthropic

from agent.main import MODEL, ask
from evals.judge import JUDGE_MODEL, JudgeFailed, judge

HERE = Path(__file__).parent
TRIES = 3  # AI answers vary, so one pass could be luck
AT_ONCE = 5  # how many questions to ask at the same time


def git(*args):
    return subprocess.run(["git", *args], cwd=HERE.parent, capture_output=True, text=True).stdout.strip()


# 1. Mark one answer: what is wrong with it? An empty list means it passed.
def find_problems(case, answer, looks, client):
    problems = [f"did not say {word}" for word in case["must_say"] if word.lower() not in answer.lower()]
    if len(looks) > case["max_looks"]:
        problems.append(f"took {len(looks)} looks, the limit is {case['max_looks']}")
    for statement in case.get("must_be_true", []):  # the AI judge, only for what words cannot settle
        true, reason = judge(statement, answer, client)
        if not true:
            problems.append(f"judge said no to: {statement} ({reason})")
    return problems


# 2. Ask one question once, and mark the answer
def try_once(case, client):
    looks = []
    try:
        answer = ask(case["question"], client, looks)
        problems = find_problems(case, answer, looks, client)
    except (anthropic.APIError, JudgeFailed) as error:  # a connection or judge problem is not a wrong answer
        return {"result": "error", "problems": [str(error)], "looks": looks, "answer": ""}
    return {"result": "fail" if problems else "pass", "problems": problems, "looks": looks, "answer": answer}


# 3. Ask every question several times. A question passes only if every try passes.
def run(cases, client):
    jobs = [case for case in cases for _ in range(TRIES)]
    print(f"Asking {len(cases)} questions, {TRIES} times each...")
    with redirect_stdout(StringIO()):  # hide the "looking:" lines, which would be mixed up. The looks are saved.
        with ThreadPoolExecutor(AT_ONCE) as pool:
            tries = list(pool.map(lambda case: try_once(case, client), jobs))

    results = []
    for i, case in enumerate(cases):
        mine = tries[i * TRIES : (i + 1) * TRIES]
        outcomes = [t["result"] for t in mine]
        result = next((r for r in ("fail", "error") if r in outcomes), "pass")
        looks = ", ".join(str(len(t["looks"])) for t in mine)
        print(f"\n{case['id']}\n  {result.upper()}, passed {outcomes.count('pass')} of {TRIES} tries, looks: {looks}")
        for number, t in enumerate(mine, 1):
            for problem in t["problems"]:
                print(f"    - try {number}: {problem}")
        results.append({"id": case["id"], "result": result, "passed": outcomes.count("pass"), "tries": mine})
    return results


# 4. Save the score, with the exact version of the agent that earned it
def save(results, folder):
    now = datetime.now()
    passed = sum(r["result"] == "pass" for r in results)
    marked = sum(r["result"] != "error" for r in results)
    report = {
        "score": f"{passed} of {marked}",
        "tries_each": TRIES,
        "errors": len(results) - marked,
        "when": now.isoformat(timespec="seconds"),
        "model": MODEL,
        "judge": JUDGE_MODEL,
        "commit": git("rev-parse", "--short", "HEAD"),
        "unsaved_changes": bool(git("status", "--porcelain", "--", "agent", "runbooks", "evals/cases.json", "evals/run.py", "evals/judge.py")),
        "results": results,
    }
    folder.mkdir(exist_ok=True)
    path = folder / f"{now:%Y-%m-%d-%H%M%S}.json"
    path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\nScore: {report['score']} questions passed every try" + (f", {report['errors']} could not be fully marked" if report["errors"] else ""))
    print(f"Saved in {path}")


if __name__ == "__main__":
    cases = json.loads((HERE / "cases.json").read_text())
    save(run(cases, anthropic.Anthropic()), HERE / "results")

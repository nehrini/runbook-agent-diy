import json
import subprocess
from datetime import datetime
from pathlib import Path

import anthropic

from agent.main import MODEL, ask
from evals.judge import JUDGE_MODEL, JudgeFailed, judge

HERE = Path(__file__).parent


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


# 2. Ask every question and mark each answer
def run(cases, client):
    results = []
    for case in cases:
        print(f"\n{case['id']}")
        looks = []
        try:
            answer = ask(case["question"], client, looks)
            problems = find_problems(case, answer, looks, client)
        except (anthropic.APIError, JudgeFailed) as error:  # a connection or judge problem is not a wrong answer
            print(f"  ERROR {error}")
            results.append({"id": case["id"], "result": "error", "problems": [], "looks": looks, "answer": str(error)})
            continue
        result = "fail" if problems else "pass"
        print(f"  {result.upper()}, {len(looks)} looks" + "".join(f"\n    - {problem}" for problem in problems))
        results.append({"id": case["id"], "result": result, "problems": problems, "looks": looks, "answer": answer})
    return results


# 3. Save the score, with the exact version of the agent that earned it
def save(results, folder):
    now = datetime.now()
    passed = sum(r["result"] == "pass" for r in results)
    marked = sum(r["result"] != "error" for r in results)
    report = {
        "score": f"{passed} of {marked}",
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
    print(f"\nScore: {report['score']}" + (f", {report['errors']} could not be marked" if report["errors"] else ""))
    print(f"Saved in {path}")


if __name__ == "__main__":
    cases = json.loads((HERE / "cases.json").read_text())
    save(run(cases, anthropic.Anthropic()), HERE / "results")

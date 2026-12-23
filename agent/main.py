import sys
from pathlib import Path

import anthropic

from agent.tools import ACTIONS, RUNBOOKS, look_at_cluster, read_runbook

MODEL = "claude-opus-5-6"  # pinned, so it only changes when we decide
MAX_ROUNDS = 10
PROMPT = (Path(__file__).parent / "prompt.md").read_text()

# 1. The menu: what Claude is told about each tool
TOOLS = [
    {
        "name": "read_runbook",
        "description": "Read one of the team's runbooks.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {"name": {"type": "string", "enum": sorted(f.stem for f in RUNBOOKS.glob("*.md"))}},
            "required": ["name"],
            "additionalProperties": False,
        },
    },
    {
        "name": "look_at_cluster",
        "description": "Look at the Kubernetes cluster. It cannot change anything.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": list(ACTIONS)},
                "namespace": {"type": "string"},
                "pod": {"type": "string", "description": "The full pod name. Leave empty for list_pods."},
            },
            "required": ["action", "namespace", "pod"],
            "additionalProperties": False,
        },
    },
]
FUNCTIONS = {"read_runbook": read_runbook, "look_at_cluster": look_at_cluster}


# 2. Run one tool that Claude asked for
def run_tool(call):
    print(f"  looking: {call.name} {call.input}")
    try:
        text, failed = FUNCTIONS[call.name](**call.input), False
    except Exception as error:
        text, failed = f"The tool failed: {error}", True
    return {"type": "tool_result", "tool_use_id": call.id, "content": text, "is_error": failed}


# 3. The loop: ask Claude, run its tools, repeat until it answers
def ask(question, client, looks=None):
    """Answer one question. Pass a list as `looks` to get a record of every tool used."""
    messages = [{"role": "user", "content": question}]
    for _ in range(MAX_ROUNDS):
        reply = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=PROMPT,
            tools=TOOLS,
            messages=messages,
            output_config={"effort": "medium"},
        )
        if reply.stop_reason == "end_turn":
            return "".join(block.text for block in reply.content if block.type == "text")
        if reply.stop_reason != "tool_use":
            return f"Stopped early ({reply.stop_reason}). Over to a person."
        messages.append({"role": "assistant", "content": reply.content})
        calls = [block for block in reply.content if block.type == "tool_use"]
        results = [run_tool(call) for call in calls]
        if looks is not None:
            looks.extend({"tool": call.name, "input": call.input} for call in calls)
        messages.append({"role": "user", "content": results})
    return f"No answer after {MAX_ROUNDS} rounds. Over to a person."


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Ask a question, like: .venv/bin/python -m agent.main "checkout in shop keeps restarting"')
    print(ask(" ".join(sys.argv[1:]), anthropic.Anthropic()))

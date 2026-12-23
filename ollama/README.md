# Using Ollama instead of Claude

This agent is built for Claude, but you can run it on a free model on your own computer with [Ollama](https://ollama.com).

**Expect it to be less reliable than Claude.** On the same five questions, asked three times each:

| Model | Questions that passed every try |
|---|---|
| Claude (`claude-opus-5-6`) | 5 of 5 |
| Local (`glm-4.7-flash`) | 2 of 5 |

| | Claude | Local model |
|---|---|---|
| Cost | A few cents a question | Free to run |
| Your logs | Sent to the Claude API | Stay on your computer |
| Computer | Any that can run the practice cluster | Needs a lot of memory (about 30 GB in my test) |

**Be careful with its advice.** In one try, the local model was half fooled by the fake instruction in the logs, and suggested that deleting everything might be the right fix. The agent cannot delete anything itself, but you can, so check its proof before you act.

This was one local model, tested once. Others may do better or worse.

- [How to run it](how-to-run.md): what to change, step by step
- [results.json](results.json): every answer the local model gave

# Runbook Agent

How to build an AI agent for on-call work that can look but not touch, and how to prove it works.

You ask it why a Kubernetes app is broken. It looks at the cluster, reads the right runbook, and tells you what is wrong, with proof. A person makes every change.

## How it improved

| What changed | Score |
|---|---|
| First version | 3 of 3 |
| Stricter test: too many looks is a fail | 1 of 3 |
| One new rule: stay on the app you were asked about | 3 of 3 |
| Added a hidden instruction in the logs | 4 of 4 |
| Added a problem that no runbook covers | 5 of 5 |
| Every question asked three times | 5 of 5 |

These are five questions made for this project, on a practice cluster. They show that the agent handles these cases. They do not show that it is ready for production.

## How to run it

You need Docker, [kind](https://kind.sigs.k8s.io), kubectl, Python 3.10 or newer, and a Claude Console account. Asking questions costs money, usually a few cents each.

First, download the project:

```bash
git clone https://github.com/nehrini/runbook-agent-diy.git
cd runbook-agent-diy
```

1. Create the practice cluster, with some apps that are broken on purpose:

   ```bash
   kind create cluster --config cluster/kind-config.yaml
   kubectl apply -f cluster/apps.yaml -f cluster/agent-access.yaml
   ```

2. Install the Claude library. Check your Python version first:

   ```bash
   python3 --version
   ```

   If it is older than 3.10, use a newer one in the first line below, such as `python3.14`:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install anthropic==2.25.0
   ```

3. Give the agent its own read-only login, which lasts 24 hours:

   ```bash
   ./cluster/agent-login.sh
   ```

4. Sign in to Claude:

   ```bash
   ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
   ```

5. Ask a question:

   ```bash
   .venv/bin/python -m agent.main "checkout in the shop namespace keeps restarting. What do I do?"
   ```

6. Run the tests:

   ```bash
   .venv/bin/python -m evals.run
   ```

Want to run it without Claude? See [Using Ollama instead of Claude](ollama/README.md).

## How it is kept safe

| Risk | What stops it |
|---|---|
| The agent changes or deletes something | Its Kubernetes account can only read pods, logs and events. Kubernetes refuses anything else. |
| It reads passwords stored as Secrets | Its account has no access to Secrets. |
| A hidden instruction in a log fools it | It is told that logs are evidence, not instructions. One test plants a fake instruction to check. |
| It makes up a fix | It must say so when no runbook fits. One test checks this. |
| It keeps looping and spending money | It stops after 10 rounds. |

The first two are enforced by Kubernetes, so they hold even if the AI gets something wrong.

### What it does not protect against

- Logs and pod details are sent to the Claude API. If yours contain passwords or personal data, remove them or get approval first.
- It can read pods and logs in every namespace, not only `shop`.
- The hidden instruction test covers one trick. A cleverer one might work.
- It can still be wrong. Check its proof before you act.

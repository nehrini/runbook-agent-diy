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

1. Create the practice cluster, with some apps that are broken on purpose:

   ```bash
   kind create cluster --config cluster/kind-config.yaml
   kubectl apply -f cluster/apps.yaml -f cluster/agent-access.yaml
   ```

2. Install the Claude library:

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

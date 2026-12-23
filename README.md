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

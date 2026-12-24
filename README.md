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

## What to install first

These steps are for a Mac with [Homebrew](https://brew.sh). On Linux, or on Windows with WSL, follow the links instead.

| Tool | What it does here |
|---|---|
| [Colima](https://github.com/abiosoft/colima) or [Docker Desktop](https://docs.docker.com/desktop/) | Runs containers on your computer. You only need one of them. |
| [kind](https://kind.sigs.k8s.io/docs/user/quick-start/#installation) | Builds a practice Kubernetes cluster inside those containers. |
| [kubectl](https://kubernetes.io/docs/tasks/tools/) | Sends commands to the cluster. |
| Python 3.10 or newer | Runs the agent. |
| [Anthropic CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart), called `ant` | Signs you in to Claude. |

You also need a Claude Console account. Asking questions costs money, usually a few cents each.

### 1. Something to run containers

Pick one.

**Colima** (free, and what I used). The `docker` package here is only the command, so you need both:

```bash
brew install colima docker
colima start --cpu 4 --memory 8
```

**Docker Desktop.** Install it, then open the app and leave it running:

```bash
brew install --cask docker-desktop
```

Check that it is running. This should print details, not an error:

```bash
docker info
```

After you restart your computer, start it again with `colima start`, or by opening Docker Desktop.

### 2. kind and kubectl

```bash
brew install kind kubectl
kind version
kubectl version --client
```

### 3. The Anthropic CLI

**Watch out: two different tools are called `ant`.** Do not run `brew install ant`. That installs Apache Ant, a tool for building Java programs. Use the full name:

```bash
brew install anthropics/tap/ant
```

On Linux or WSL:

```bash
curl -fsSL https://platform.claude.com/install/ant.sh | sh
```

Check that you have the right one:

```bash
ant --version
```

- **Right one:** it prints `ant version` and a number, such as `ant version 2.24.0`.
- **Wrong one:** it says `Unknown argument`, or mentions Apache or `build.xml`.

If you got Apache Ant by accident, hide it, then install the right one. This does not delete Apache Ant:

```bash
brew unlink ant
brew install anthropics/tap/ant
```

Then open a new terminal and check again. If it is still the wrong one, `which -a ant` lists every `ant` on your computer.

You can skip this tool if you use an API key, or [Ollama instead of Claude](ollama/README.md).

## How to run it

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

   If it is older than 3.10, run `brew install python@3.14`, then use `python3.14` instead of `python3` in the first line below:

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
   ant auth login   # or set ANTHROPIC_API_KEY
   ```

   This opens your browser. If it says `build.xml does not exist`, you have the wrong `ant`. See [The Anthropic CLI](#3-the-anthropic-cli).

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

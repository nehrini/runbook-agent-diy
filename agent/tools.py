import subprocess
from pathlib import Path

RUNBOOKS = Path(__file__).parent.parent / "runbooks"


def read_runbook(name):
    """Return the text of one runbook."""
    files = {f.stem: f for f in RUNBOOKS.glob("*.md")}
    if name not in files:
        return f"No runbook called {name}. Choose from: {', '.join(sorted(files))}"
    return files[name].read_text()

LOGIN = Path(__file__).parent.parent / ".kube" / "agent.config"

ACTIONS = {
    "list_pods": ["get", "pods"],
    "describe_pod": ["describe", "pod"],
    "read_logs": ["logs", "--tail=50"],
    "read_last_crash": ["logs", "--tail=50", "--previous"],
}


def look_at_cluster(action, namespace, pod=""):
    """Look at the cluster. It can only do the four things in ACTIONS."""
    if action not in ACTIONS:
        return f"No action called {action}. Choose from: {', '.join(ACTIONS)}"
    if namespace.startswith("-") or pod.startswith("-"):
        return "Names cannot start with a dash."
    command = ["kubectl", f"--kubeconfig={LOGIN}", *ACTIONS[action], "-n", namespace]
    if pod:
        command.append(pod)
    result = subprocess.run(command, capture_output=True, text=True, timeout=20)
    return result.stdout or result.stderr

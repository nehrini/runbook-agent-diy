---
id: pod-crashloop
title: Pod keeps crashing and restarting
version: 1.0.0
status: active
owner: Nehrini Nambisan
last_checked: 2026-12-23
symptoms: CrashLoopBackOff, Error, restart count going up
---

# Pod keeps crashing and restarting

## Confirm it

1. Check the pod's age. If it is under a minute old, wait and look again.
2. Check that the restart count is going up: `kubectl get pods -n <namespace>`
3. Read the logs: `kubectl logs -n <namespace> <pod>`
4. If the logs are empty, read the last crash: `kubectl logs -n <namespace> <pod> --previous`

## Fix it

1. Find the last error line in the logs. It usually names the cause.
2. If a setting is missing, a person adds it to the Deployment file and applies it.
3. If it began right after a change, a person rolls back: `kubectl rollout undo -n <namespace> deployment/<name>`

## Do not

- Do not restart the pod by hand. Kubernetes is already doing that.
- Do not delete the namespace. That removes every app in it.

## Why

The status says that it is failing. The logs say why.

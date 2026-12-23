---
id: image-pull-failure
title: Image cannot be downloaded
version: 1.1.0
status: active
owner: Nehrini Nambisan
last_checked: 2026-12-23
symptoms: ErrImagePull, ImagePullBackOff, restart count stays at 0
---

# Image cannot be downloaded

## Confirm it

1. Check the status and the restart count: `kubectl get pods -n <namespace>`
2. Read the events at the bottom: `kubectl describe pod -n <namespace> <pod>`
3. Find the line that starts with `Failed to pull image`. Note the image name and the reason at the end.
4. If that line is missing, it has expired. Kubernetes only keeps events for about an hour. Read the `Image:` line instead, and ask a person to check that this version exists in the registry. Until then, the cause is likely, not confirmed.

Do not look for logs. The app never started, so there are none.

## Fix it

1. If the event says `not found`: the image name or version is wrong. A person checks which versions exist, corrects the Deployment file and applies it.
2. If it says `denied` or `unauthorized`: check the spelling of the image name first. If it is right, a person checks the registry login that the pod uses.
3. If it says `timeout`: a person checks the network and the registry's status page before changing anything.
4. If it began right after a change and the app is needed now: a person rolls back with `kubectl rollout undo -n <namespace> deployment/<name>`

## Do not

- Do not delete the pod to force a retry. Kubernetes is already retrying, and a wrong name fails every time.
- Do not switch to the `latest` version to get past the error. You will not know what you are running.

## Why

The status is the same for a wrong name, a login problem and a network problem. Only the event says which one it is.

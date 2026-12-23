#!/usr/bin/env bash
# Makes a login file for the agent, using its own read-only account.
# The pass runs out after 24 hours. Run this again to get a new one.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
mkdir -p .kube

ADMIN="--context=kind-runbook-agent"
LOGIN=".kube/agent.config"

# Ask Kubernetes for a pass for the agent's account
TOKEN=$(kubectl $ADMIN create token runbook-agent -n runbook-agent --duration=24h)

# Find the cluster's address and its certificate
SERVER=$(kubectl $ADMIN config view --minify -o jsonpath='{.clusters[0].cluster.server}')
kubectl $ADMIN config view --minify --raw -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d > .kube/ca.crt

# Write a fresh login file with only the agent's pass in it
rm -f "$LOGIN"
export KUBECONFIG="$LOGIN"
kubectl config set-cluster kind --server="$SERVER" --certificate-authority=.kube/ca.crt --embed-certs=true > /dev/null
kubectl config set-credentials agent --token="$TOKEN" > /dev/null
kubectl config set-context agent --cluster=kind --user=agent > /dev/null
kubectl config use-context agent > /dev/null

echo "Agent login saved in $LOGIN"

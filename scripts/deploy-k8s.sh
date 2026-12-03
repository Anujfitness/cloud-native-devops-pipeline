#!/usr/bin/env bash
set -euo pipefail
IMAGE="${1:-anujkhanduri/cloud-native-devops-pipeline:v1}"
NAMESPACE="cloud-native"
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl set image deployment/flask-app flask-container="$IMAGE" -n "$NAMESPACE"
kubectl rollout status deployment/flask-app -n "$NAMESPACE" --timeout=180s
kubectl get pods,svc -n "$NAMESPACE"

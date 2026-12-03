# Cloud-Native DevOps Pipeline

A learning-focused end-to-end DevOps project built around a small Flask service. It includes containerization, Kubernetes manifests, Terraform for AWS EKS, CI/CD examples, image vulnerability scanning, and Prometheus/Grafana monitoring configuration.

**Maintainer:** Anuj Khanduri  
**GitHub:** [Anujfitness](https://github.com/Anujfitness) · **LinkedIn:** [Anuj Khanduri](https://www.linkedin.com/in/anuj-khanduri-70303928b)

> Status: application, Docker build/run, and Docker Hub image publishing have been performed locally by the maintainer. The AWS EKS infrastructure, Kubernetes deployment, Jenkins/GitLab/GitHub Actions pipelines, and monitoring stack must still be run in the target accounts before they can be described as deployed. Do not claim a cloud deployment until you have screenshots/logs proving it.

## Architecture

```text
Git push
   |
   +--> Unit tests
   |
   +--> Docker build --> Trivy image scan --> Docker Hub
   |                                          |
   +--> (optional deployment stage) ----------+--> AWS EKS
                                                     |
                                              Flask Deployment
                                              /health  /metrics
                                                     |
                                            Prometheus --> Grafana

Terraform provisions the VPC, subnets, EKS control plane and managed nodes.
```

## Technology stack

- Python 3.11, Flask, Gunicorn, Prometheus client
- Docker multi-stage image, non-root runtime, health check
- Kubernetes Deployment, ClusterIP Service, probes, resource limits and security context
- AWS VPC and EKS provisioned with Terraform
- CI/CD examples: GitHub Actions (recommended for this GitHub repository), Jenkins, or GitLab CI (choose one to avoid duplicate builds/deployments)
- Trivy image vulnerability scanning
- kube-prometheus-stack (Prometheus and Grafana) via Helm

## Repository layout

```text
app/                     Flask app, Dockerfile and unit tests
k8s/                     Namespace, Deployment and Service manifests
terraform/               AWS VPC and EKS infrastructure
monitoring/               Prometheus/Grafana Helm values
.github/workflows/        GitHub Actions pipeline
Jenkinsfile               Optional Jenkins pipeline
.gitlab-ci.yml            Optional GitLab pipeline
Dockerfile                app/Dockerfile
```

## 1. Run locally

Requirements: Docker Desktop (or Docker Engine) running.

```bash
docker compose up --build -d
```

Open `http://localhost:5000` and `http://localhost:5000/health`. Metrics are at `http://localhost:5000/metrics`.

To stop:

```bash
docker compose down
```

Build and run without Compose:

```bash
docker build -t anujkhanduri/cloud-native-devops-pipeline:v1 ./app
docker run --rm -p 5000:5000 anujkhanduri/cloud-native-devops-pipeline:v1
```

Run unit tests locally (Python 3.11):

```bash
python -m pip install -r app/requirements.txt
python -m unittest discover -s app -p 'test_*.py' -v
```

## 2. Publish to Docker Hub

```bash
docker login
docker build -t anujkhanduri/cloud-native-devops-pipeline:v1 ./app
docker push anujkhanduri/cloud-native-devops-pipeline:v1
```

The Kubernetes manifest initially references this image. CI pipelines publish commit-specific tags and update the Deployment to that exact tag.

## 3. Provision AWS infrastructure with Terraform

Prerequisites: AWS account, AWS CLI configured with an IAM identity allowed to create VPC/EKS/IAM resources, Terraform **1.5.7+**, and a region with at least two available AZs.

1. Copy `terraform/terraform.tfvars.example` to `terraform/terraform.tfvars`.
2. Replace `YOUR_PUBLIC_IP/32` with your current public IPv4 address plus `/32` (example format: `203.0.113.10/32`). Do not leave the API endpoint open to the whole internet for real workloads.
3. Review `node_instance_types`, node counts and region before applying.

```bash
cd terraform
terraform init
terraform fmt -check
terraform validate
terraform plan
# Only after reviewing the plan and estimated charges:
terraform apply
```

The configuration creates a VPC, public/private subnets, one NAT Gateway, an EKS control plane, and two default `t3.medium` worker nodes. **This is not a free setup.** EKS control-plane time, EC2 nodes, NAT Gateway/data processing, storage, and any load balancers can incur charges. Start only when ready to monitor AWS Billing. Do not use `-auto-approve` for the first apply.

Configure kubectl:

```bash
aws eks update-kubeconfig --region ap-south-1 --name anuj-eks-cluster
kubectl get nodes
```

The EKS module version and Kubernetes default are pinned to current upstream module releases available when this project was updated. Confirm that the chosen Kubernetes version is offered in your selected AWS region before applying.

## 4. Deploy the application to Kubernetes

Ensure the image `anujkhanduri/cloud-native-devops-pipeline:v1` exists in Docker Hub (or update the image field in `k8s/deployment.yaml` to a tag you pushed).

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl rollout status deployment/flask-app -n cloud-native
kubectl get pods,svc -n cloud-native
```

The default Service is `ClusterIP` to avoid creating an internet-facing AWS load balancer automatically. For a temporary local check:

```bash
kubectl port-forward -n cloud-native svc/flask-app 8080:80
```

Then open `http://localhost:8080/health`. If you intentionally want an AWS LoadBalancer Service, review the cost and apply `k8s/service-loadbalancer.example.yaml` instead of the default service.

## 5. Monitoring with Prometheus and Grafana

Prerequisites: Helm and a working Kubernetes context. Create a Grafana password locally; do not commit it to Git:

```bash
kubectl create namespace monitoring
kubectl create secret generic grafana-admin-credentials \
  --namespace monitoring \
  --from-literal=admin-user=admin \
  --from-literal=admin-password='REPLACE_WITH_A_LONG_UNIQUE_PASSWORD'
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --values monitoring/prometheus-values.yaml
```

Grafana and Prometheus use ClusterIP by default. Access Grafana locally:

```bash
kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80
```

Open `http://localhost:3000`, sign in with the username/password stored in the Kubernetes Secret. The Flask pod is annotated for Prometheus discovery; check the Prometheus Targets page to confirm it is being scraped.

## 6. CI/CD configuration

Choose **one** pipeline initially.

### GitHub Actions (recommended for this GitHub repository)

The workflow at `.github/workflows/ci-cd.yml` runs tests, builds the image, scans it with Trivy and pushes commit-specific plus `latest` tags on manual dispatch or pushes to `main`.

Add these repository Actions secrets:

- `DOCKERHUB_USERNAME` — Docker Hub username `anujkhanduri`
- `DOCKERHUB_TOKEN` — Docker Hub access token (not your account password)

For optional EKS deployment, also add `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` secrets, set repository variable `ENABLE_EKS_DEPLOY` to `true`, and ensure the IAM identity has EKS access to the cluster. Trigger the workflow manually after infrastructure and kubeconfig access are ready. For production, prefer GitHub OIDC with a narrowly scoped IAM role instead of long-lived AWS keys.

### Jenkins (optional alternative)

Use a Linux Jenkins agent labelled `linux-docker` with Python 3.11, Docker, Trivy, AWS CLI and kubectl installed. Install Pipeline, Credentials Binding and AWS Credentials plugins. Add:

- `dockerhub-creds`: username/password credential containing Docker Hub username and access token.
- `aws-credentials`: AWS Credentials credential with least-privilege permissions.

Run the pipeline. Keep `DEPLOY_TO_EKS` unchecked until Terraform has created the cluster and this Jenkins agent can authenticate to it. The Jenkins agent must be able to run `docker` and `sh` commands.

### GitLab CI (optional alternative)

The `.gitlab-ci.yml` expects a **privileged Docker executor** for Docker-in-Docker. Add masked CI variables `DOCKER_USERNAME`, `DOCKER_PASSWORD` (Docker Hub token), `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY`. Set `DEPLOY_TO_EKS=true` only after EKS is ready. The default pipeline tests, builds, scans and pushes on the default branch; EKS deployment is opt-in.

## 7. Security and operational notes

- Never commit AWS keys, Docker Hub tokens, kubeconfigs, `.tfstate`, or real `.tfvars` files.
- Restrict `cluster_endpoint_public_access_cidrs` to your own IP `/32` before Terraform apply.
- The Grafana password is created as a Kubernetes Secret at deploy time; use a unique password and rotate it if exposed.
- Trivy is configured to fail for unfixed-independent HIGH/CRITICAL findings; review findings and update base images/dependencies rather than bypassing scans.
- The default app Service and Grafana Service are ClusterIP to avoid unexpected public load balancers.
- This is a portfolio/learning project, not a production security certification. Review IAM, network policies, secrets management, backups and observability before production use.

## 8. Cleanup — avoid ongoing AWS charges

First remove the monitoring and application resources:

```bash
helm uninstall monitoring -n monitoring || true
kubectl delete namespace cloud-native
kubectl delete namespace monitoring
```

Then destroy the infrastructure from the Terraform directory:

```bash
cd terraform
terraform destroy
```

Check the AWS console for leftover load balancers, EBS volumes, NAT Gateways, Elastic IPs and other billable resources. Keep Terraform state until destroy has completed successfully.

## Verification checklist

- [ ] Unit tests pass.
- [ ] Docker image builds and `/health` returns `{"status":"healthy"}`.
- [ ] Image is pushed to the intended Docker Hub repository.
- [ ] Terraform plan reviewed and infrastructure applied.
- [ ] `kubectl get nodes` shows Ready nodes.
- [ ] Application Deployment rollout completes and `/health` works through port-forward.
- [ ] Prometheus target is UP and Grafana can query application metrics.
- [ ] At least one CI/CD pipeline run succeeds end to end.
- [ ] AWS resources are destroyed when no longer needed.

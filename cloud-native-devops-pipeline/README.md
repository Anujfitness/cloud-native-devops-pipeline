# Cloud-Native Microservices Deployment with CI/CD & Full Observability

**Author:** Anuj Khanduri  
**GitHub:** [github.com/Anujfitness](https://github.com/Anujfitness) | **LinkedIn:** [linkedin.com/in/anuj-khanduri-70303928b](https://www.linkedin.com/in/anuj-khanduri-70303928b)

## Project Overview
This repository implements a production-grade, end-to-end Cloud & DevOps automation pipeline. It provisions highly available cloud infrastructure on AWS using **Terraform**, automates container builds, security scanning, and deployments via **Jenkins** and **GitLab CI/CD**, orchestrates workloads on **AWS EKS (Kubernetes)**, and provides real-time monitoring through **Prometheus** and **Grafana**.

---

## Architecture Workflow
```text
Developer Push (GitHub / GitLab)
       │
       ▼
CI/CD Pipeline (Jenkins / GitLab CI)
       ├──► 1. Build Multi-Stage Docker Image
       ├──► 2. Security Vulnerability Scan (Trivy)
       ├──► 3. Push Image to Container Registry
       └──► 4. Zero-Downtime Rolling Update on AWS EKS
                   │
                   ▼
     AWS EKS Cluster (Provisioned via Terraform)
       ├──► Python Flask Microservice (/health, /metrics)
       └──► Prometheus & Grafana Stack (Helm)
```

---

## Tech Stack
* **Cloud Provider:** AWS (EKS, VPC, EC2, ELB, IAM)
* **Infrastructure as Code (IaC):** Terraform (Modular VPC & EKS configuration)
* **CI/CD Tools:** Jenkins (`Jenkinsfile`) & GitLab CI (`.gitlab-ci.yml`)
* **Containerization & Security:** Docker (Multi-stage build), Trivy
* **Orchestration:** Kubernetes (Deployments, LoadBalancer Services, Liveness/Readiness Probes)
* **Monitoring & Observability:** Prometheus, Grafana, Helm

---

## Step-by-Step Deployment Guide

### 1. Provision AWS Infrastructure (Terraform)
```bash
cd terraform
terraform init
terraform plan
terraform apply -auto-approve
```

### 2. Configure `kubectl` for AWS EKS
```bash
aws eks update-kubeconfig --region ap-south-1 --name anuj-eks-cluster
kubectl get nodes
```

### 3. Deploy Monitoring Stack (Prometheus & Grafana)
```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace \
  -f monitoring/prometheus-values.yaml
```
* Retrieve Grafana LoadBalancer URL:
  ```bash
  kubectl get svc -n monitoring
  ```
* Login with username `admin` and password `AdminPassword@123`.

### 4. Trigger CI/CD Pipeline
* Configure credentials in Jenkins (`dockerhub-creds` & `aws-creds`) or GitLab CI/CD Variables (`DOCKER_USERNAME`, `DOCKER_PASSWORD`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`).
* Push any code change to `main` branch to trigger automatic build, Trivy scan, and rolling update to EKS.

### 5. Cleanup Resources (Avoid AWS Charges)
```bash
helm uninstall monitoring -n monitoring
kubectl delete -f k8s/
cd terraform && terraform destroy -auto-approve
```

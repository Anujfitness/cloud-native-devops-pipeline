variable "aws_region" {
  description = "AWS region for the EKS cluster."
  type        = string
  default     = "ap-south-1"
}

variable "name_prefix" {
  description = "Prefix used for resource names."
  type        = string
  default     = "anuj-devops"
}

variable "cluster_name" {
  description = "EKS cluster name."
  type        = string
  default     = "anuj-eks-cluster"
}

variable "kubernetes_version" {
  description = "Kubernetes minor version supported by EKS in the selected region."
  type        = string
  default     = "1.36"
}

variable "environment" {
  description = "Resource environment tag."
  type        = string
  default     = "learning"
}

variable "vpc_cidr" {
  description = "VPC CIDR range."
  type        = string
  default     = "10.0.0.0/16"
}

variable "cluster_endpoint_public_access_cidrs" {
  description = "CIDR ranges allowed to reach the public EKS API endpoint. Restrict this to your current public IP/32 before applying."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "node_instance_types" {
  description = "EC2 instance types for the managed node group."
  type        = list(string)
  default     = ["t3.medium"]
}

variable "node_min_size" {
  type    = number
  default = 1
}

variable "node_max_size" {
  type    = number
  default = 3
}

variable "node_desired_size" {
  type    = number
  default = 2
}

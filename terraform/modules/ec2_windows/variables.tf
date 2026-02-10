variable "environment" {
  description = "Environment name"
  type        = string
}

variable "name" {
  description = "Name of the project"
  type        = string
}

variable "instance_type" {
  description = "The instance type to use for the Windows instance"
  type        = string
  default     = "t3.medium"
}

variable "subnet_id" {
  description = "The public subnet ID to deploy the instance in"
  type        = string
}

variable "vpc_security_group_ids" {
  description = "A list of security group IDs to associate with the instance"
  type        = list(string)
}

variable "public_key" {
  description = "SSH public key for the key pair (used to decrypt initial Windows admin password)"
  type        = string
}

variable "volume_size" {
  description = "Root EBS volume size in GB"
  type        = number
  default     = 50
}

variable "route53_zone_name" {
  description = "Route53 zone name"
  type        = string
}

variable "route53_zone_id" {
  description = "Route53 zone ID"
  type        = string
}

variable "additional_tags" {
  description = "Additional tags to add to all resources"
  type        = map(string)
  default     = {}
}

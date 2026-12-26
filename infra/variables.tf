variable "region" {
  type        = string
  description = "Must be the region that holds the ECR repository"
}

variable "image_uri" {
  type        = string
  description = "Full ECR image URI of ecommerce-backend (with tag or digest)"
}

variable "alarm_email" {
  type = string
}

variable "github_repo" {
  type    = string
  default = "sanjaikumarask@157476312/django-devops@1506897491"
}

variable "name" {
  type    = string
  default = "ecommerce"
}

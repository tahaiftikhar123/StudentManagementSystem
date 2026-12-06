variable "app_name" {
  description = "Name prefix for application resources"
  type        = string
  default     = "student-terraform"
}

variable "image_name" {
  description = "Docker image name and version"
  type        = string
  default     = "student-management-terraform:1.0"
}

variable "host_port" {
  description = "Host port for application access"
  type        = number
  default     = 8081

  validation {
    condition     = var.host_port >= 1024 && var.host_port <= 65535
    error_message = "Host port must be between 1024 and 65535."
  }
}
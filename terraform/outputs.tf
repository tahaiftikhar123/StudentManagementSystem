output "application_url" {
  description = "URL of the deployed application"
  value       = "http://localhost:${var.host_port}"
}

output "container_id" {
  description = "ID of the provisioned Docker container"
  value       = docker_container.student_app.id
}

output "container_name" {
  description = "Name of the application container"
  value       = docker_container.student_app.name
}

output "image_name" {
  description = "Name of the Docker image"
  value       = docker_image.student_app.name
}

output "network_name" {
  description = "Name of the Docker network"
  value       = docker_network.student_network.name
}

output "volume_name" {
  description = "Name of the persistent Docker volume"
  value       = docker_volume.student_data.name
}
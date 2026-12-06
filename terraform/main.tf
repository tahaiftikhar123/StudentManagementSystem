terraform {
  required_version = ">= 1.5.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  host = "npipe:////./pipe/dockerDesktopLinuxEngine"
}

resource "docker_image" "student_app" {
  name         = var.image_name
  keep_locally = true
}
resource "docker_network" "student_network" {
  name   = "${var.app_name}-network"
  driver = "bridge"
}

resource "docker_volume" "student_data" {
  name = "${var.app_name}-data"
}

resource "docker_container" "student_app" {
  name  = "${var.app_name}-container"
  image = docker_image.student_app.image_id

  ports {
    internal = 5000
    external = var.host_port
    ip       = "127.0.0.1"
  }

  env = [
    "DATABASE_PATH=/app/data/students.db"
  ]

  networks_advanced {
    name = docker_network.student_network.name
  }

  volumes {
    volume_name    = docker_volume.student_data.name
    container_path = "/app/data"
  }

  restart = "unless-stopped"
}
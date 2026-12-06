## DevOps Implementation

The Student Management System implements an end-to-end DevOps workflow using Git, GitHub Actions, Pytest, Docker, Terraform and Ansible.

### Technology Stack

- Python and Flask
- HTML and CSS
- SQLite
- Git and GitHub
- GitHub Actions
- Pytest
- Docker and Docker Compose
- Terraform
- Ansible

### Application Deployment

Start the application:

`docker compose up -d --build`

Access the application at:

`http://localhost:5000`

Verify container status:

`docker compose ps`

Stop the application:

`docker compose down`

### Automated Testing

`python -m pytest -v`

### Terraform Infrastructure

Build the required local application image:

`docker build -t student-management-terraform:1.0 .`

Navigate to the terraform directory and execute:

`terraform init`

`terraform validate`

`terraform plan`

`terraform apply`

`terraform output`

The Terraform application is accessible at `http://localhost:8081`.

Remove the Terraform-managed infrastructure after verification:

`terraform destroy`

### Ansible Configuration Management

From Ubuntu WSL, navigate to the ansible directory and execute:

`ansible-playbook -i inventory.ini playbook.yml`

Execute the playbook again to verify idempotency.

### Application Update and Redeployment

After modifying the application source code, rebuild and redeploy using:

`docker compose build --no-cache`

`docker compose up -d --force-recreate`

The persistent Docker volume retains student records across application container recreation.

### Current Application Version

Version 2.0
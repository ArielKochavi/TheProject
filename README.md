<div align="center">

# 📝 Task Service

**A lightweight REST API for managing tasks, built with FastAPI and MongoDB, containerized with Docker, and designed for local Kubernetes / Minikube deployment.**

[![pipeline status](https://gitlab.com/ArielKochavii/theproject/badges/main/pipeline.svg)](https://gitlab.com/ArielKochavii/theproject/-/commits/main)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?logo=kubernetes&logoColor=white)
![Helm](https://img.shields.io/badge/Helm-0F1689?logo=helm&logoColor=white)
![Trivy](https://img.shields.io/badge/Scanned%20with-Trivy-1904DA?logo=aqua&logoColor=white)

</div>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [API Reference](#-api-reference)
- [Running Tests](#-running-tests)
- [CI/CD Pipeline](#-cicd-pipeline)
- [Configuration](#%EF%B8%8F-configuration)

---

## ✨ Overview

This project is a small but practical DevOps portfolio project: a FastAPI task service backed by MongoDB, deployed both with Docker Compose and with Kubernetes manifests for local Minikube testing.

It demonstrates the key pieces of a modern SRE/DevOps workflow:

- containerized application deployment
- persistent storage for stateful services
- service discovery and networking inside a cluster
- autoscaling with HPA
- health checking and basic monitoring signals
- CI/CD automation with GitLab

**Features**

- ⚡ **FastAPI** REST API with CRUD logic
- 🍃 **MongoDB** persistence with a Docker volume or Kubernetes PVC
- 🐳 **Docker Compose** for local development and testing
- ☸️ **Helm chart** for Kubernetes deployment with namespace, service exposure, autoscaling, and ingress
- 🧪 **Minikube-ready deployment flow** for local cluster validation
- 🌐 **Ingress** for HTTP routing and external access inside the cluster
- ❤️ **Health endpoint** for service checks and automation
- 🔒 **Trivy security scanning** in the CI pipeline
- 🚀 **Container publishing** to the GitLab registry on `main`

---

## 🏗 Architecture

```mermaid
flowchart LR
    Browser([🌐 Browser]) -->|HTTP| Ingress[Ingress<br/>task-service.local]
    Ingress --> Service[Service<br/>app:8000]
    Service --> API[⚡ FastAPI<br/>task-service]
    API -->|pymongo :27017| DB[(🍃 MongoDB<br/>task_database.tasks)]
    DB --- Vol[[💾 PVC /data/db]]
```

---

## 📂 Project Structure

```
TheProject/
├── .gitlab-ci.yml          # CI/CD: build → test → scan → publish
├── docker-compose.yml      # local Docker Compose stack
├── task-service/           # Helm chart for Kubernetes deployment
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
│       ├── namespace.yaml
│       ├── pvc.yaml
│       ├── mongo-service.yaml
│       ├── mongo-deployment.yaml
│       ├── app-service.yaml
│       ├── app-deployment.yaml
│       ├── HPA.yaml
│       └── ingress.yaml
├── README.md
└── TaskService/
    ├── Dockerfile          # python:3.12-slim image running uvicorn
    ├── .dockerignore
    ├── requirements.txt    # fastapi, pydantic, pymongo, uvicorn, pytest, httpx
    ├── main.py             # API routes and MongoDB connection
    └── tests/
        └── test_api.py     # pytest suite
```

---

## 🚀 Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) with Docker Compose v2
- [Minikube](https://minikube.sigs.k8s.io/docs/start/) for local Kubernetes testing
- [kubectl](https://kubernetes.io/docs/tasks/tools/) for interacting with the cluster

### Run with Docker Compose

```bash
git clone https://gitlab.com/ArielKochavii/theproject.git
cd theproject

docker compose up -d --build
curl http://localhost:8000/health
```

Expected response:

```json
{"status": "ok"}
```

Open the Swagger docs at **http://localhost:8000/docs**.

### Run locally with Minikube and Helm

```bash
minikube start --driver=docker
minikube addons enable ingress

helm install task-service ./task-service -n task-service --create-namespace

kubectl get pods -n task-service
kubectl get svc -n task-service
kubectl get ingress -n task-service
```

Access the app through the ingress host:

```bash
echo "$(minikube ip) task-service.local" | sudo tee -a /etc/hosts
curl http://task-service.local/health
```

You can also use port-forward for local debugging:

```bash
kubectl port-forward -n task-service svc/app 8000:8000
curl http://localhost:8000/health
```

### Stop the stack

```bash
docker compose down        # stop local containers
docker compose down -v     # stop containers and delete MongoDB data
```

---

## 📡 API Reference

The service exposes a small CRUD API used to manage task records in MongoDB. The main purpose is to demonstrate container-based deployment and operational readiness rather than large business logic.

| Method | Endpoint | Description | Success response |
|:------:|----------|-------------|------------------|
| ![GET](https://img.shields.io/badge/GET-2E7D32) | `/health` | Service health check | `{"status": "ok"}` |
| ![POST](https://img.shields.io/badge/POST-1565C0) | `/tasks` | Create a new task | The created task with its `id` |
| ![GET](https://img.shields.io/badge/GET-2E7D32) | `/tasks` | List all tasks | `{"tasks": [...]}` |
| ![GET](https://img.shields.io/badge/GET-2E7D32) | `/tasks/{task_id}` | Get a single task | The task |
| ![PUT](https://img.shields.io/badge/PUT-EF6C00) | `/tasks/{task_id}` | Update a task | The updated task |
| ![DELETE](https://img.shields.io/badge/DELETE-C62828) | `/tasks/{task_id}` | Delete a task | Confirmation message |

Endpoints that take a `{task_id}` return **`400 Invalid task id`** when the ID isn't a valid MongoDB ObjectId, and **`404 Task not found`** when the task doesn't exist.

### Task model

```json
{
  "title": "string",
  "description": "string"
}
```

### Examples

<details>
<summary><b>Create a task</b></summary>

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write README", "description": "Make it beautiful"}'
```

```json
{
  "title": "Write README",
  "description": "Make it beautiful",
  "id": "66f5a1c2e4b0a1b2c3d4e5f6"
}
```
</details>

<details>
<summary><b>List all tasks</b></summary>

```bash
curl http://localhost:8000/tasks
```

```json
{
  "tasks": [
    { "title": "Write README", "description": "Make it beautiful", "id": "66f5a1c2e4b0a1b2c3d4e5f6" }
  ]
}
```
</details>

<details>
<summary><b>Update a task</b></summary>

```bash
curl -X PUT http://localhost:8000/tasks/66f5a1c2e4b0a1b2c3d4e5f6 \
  -H "Content-Type: application/json" \
  -d '{"title": "Write README", "description": "Done ✅"}'
```
</details>

<details>
<summary><b>Delete a task</b></summary>

```bash
curl -X DELETE http://localhost:8000/tasks/66f5a1c2e4b0a1b2c3d4e5f6
```

```json
{
  "message": "Task deleted successfully",
  "task_id": "66f5a1c2e4b0a1b2c3d4e5f6"
}
```
</details>

---

## 🧪 Running Tests

The tests use `pytest` with FastAPI's `TestClient` and cover the health check, every CRUD endpoint, validation errors, and 400/404 handling. They talk to the real MongoDB container (each test cleans up the tasks it creates), so run them inside the service container:

```bash
docker compose up -d
docker compose exec -T task-service pytest -v
```

---

## 🔄 CI/CD Pipeline

The GitLab pipeline (`.gitlab-ci.yml`) runs on **every push to `main`** and on **every merge request targeting `main`**.

```mermaid
flowchart LR
    A[🔨 Build<br/>docker compose build] --> B[▶️ Start<br/>docker compose up]
    B --> C[❤️ Health check<br/>/health]
    C --> D[🧪 Tests<br/>pytest]
    D --> E[🔒 Trivy scan<br/>CRITICAL, HIGH]
    E --> F{Push to main?}
    F -->|yes| G[📦 Publish to<br/>GitLab Registry]
    F -->|no, MR| H[✅ Done]
```

On a push to `main`, the image is published to the project's Container Registry with two tags:

| Tag | Example |
|-----|---------|
| `latest` | `registry.gitlab.com/arielkochavii/theproject:latest` |
| `sha-<short-sha>` | `registry.gitlab.com/arielkochavii/theproject:sha-9b781db0` |

```bash
docker pull registry.gitlab.com/arielkochavii/theproject:latest
```

---

## ⚙️ Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGO_URL` | `mongodb://localhost:27017` | MongoDB connection string. Docker Compose sets it to `mongodb://mongo:27017`. |

| Port | Service |
|------|---------|
| `8000` | Task Service API |
| `27017` | MongoDB |

---
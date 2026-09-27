<div align="center">

# 📝 Task Service

**A lightweight REST API for managing tasks, built with FastAPI and MongoDB, containerized with Docker, and designed for local Kubernetes / Minikube deployment.**

[![pipeline status](https://gitlab.com/ArielKochavii/theproject/badges/main/pipeline.svg)](https://gitlab.com/ArielKochavii/theproject/-/commits/main)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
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

Task Service is a simple CRUD microservice. You can create, read, update, and delete tasks, and each task is stored in MongoDB.

**Features**

- ⚡ **FastAPI**: fast, typed endpoints with auto-generated interactive docs
- 🍃 **MongoDB** for persistent storage, backed by a Docker volume or Kubernetes PVC
- 🐳 **Docker Compose**: brings up the stack locally with a single command
- ☸️ **Kubernetes manifests** for namespace, persistent storage, MongoDB, app deployment, service discovery, and HPA
- 🧪 **Minikube-ready deployment flow** for local cluster testing and SRE demos
- ❤️ **Health check endpoint** for monitoring and CI
- 🔒 **Trivy security scanning** of the Docker image on every pipeline
- 🚀 **Automatic publishing** to the GitLab Container Registry on every push to `main`

---

## 🏗 Architecture

```mermaid
flowchart LR
    Client([👤 Client]) -->|HTTP :8000| API[⚡ task-service<br/>FastAPI + Uvicorn]
    API -->|pymongo :27017| DB[(🍃 mongo<br/>task_database.tasks)]
    DB --- Vol[[💾 mongo_data volume]]
```

---

## 📂 Project Structure

```
TheProject/
├── .gitlab-ci.yml          # CI/CD: build → test → scan → publish
├── docker-compose.yml      # task-service + mongo stack
├── k8s/                    # Kubernetes manifests for local cluster deployment
│   ├── namespace.yaml
│   ├── pvc.yaml
│   ├── mongo-service.yaml
│   ├── mongo-deployment.yaml
│   ├── app-service.yaml
│   ├── app-deployment.yaml
│   └── HPA.yaml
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

### Run the stack with Docker Compose

```bash
# Clone the repository
git clone https://gitlab.com/ArielKochavii/theproject.git
cd theproject

# Build and start the containers
docker compose up -d --build

# Verify it's alive
curl http://localhost:8000/health
# → {"status":"ok"}
```

Open the interactive API docs at **http://localhost:8000/docs** 🎉

### Run locally with Minikube

```bash
minikube start --driver=docker
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/mongo-service.yaml
kubectl apply -f k8s/mongo-deployment.yaml
kubectl apply -f k8s/app-deployment.yaml
kubectl apply -f k8s/app-service.yaml
kubectl apply -f k8s/HPA.yaml

kubectl get pods -n task-service
kubectl get svc -n task-service
```

Then expose the app locally:

```bash
kubectl port-forward -n task-service svc/app 8000:8000
curl http://localhost:8000/health
```

### Stop the stack

```bash
docker compose down        # stop containers
docker compose down -v     # stop containers and delete MongoDB data
```

---

## 📡 API Reference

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

<div align="center">

Made with ❤️ by **Ariel Kochavi**

</div>

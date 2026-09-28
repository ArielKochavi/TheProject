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
![Argo CD](https://img.shields.io/badge/GitOps-Argo%20CD-EF7B4D?logo=argo&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?logo=grafana&logoColor=white)

</div>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [API Reference](#-api-reference)
- [Running Tests](#-running-tests)
- [Monitoring](#-monitoring)
- [CI/CD Pipeline](#-cicd-pipeline)
- [GitOps with Argo CD](#-gitops-with-argo-cd)
- [Configuration](#%EF%B8%8F-configuration)

---

## ✨ Overview


This project is a small but practical DevOps portfolio project: a FastAPI task service backed by MongoDB, deployed both with Docker Compose and with Kubernetes manifests for local Minikube testing.

It demonstrates the key pieces of a modern SRE/DevOps workflow:

- containerized application deployment
- persistent storage for stateful services
- service discovery and networking inside a cluster
- autoscaling with HPA
- health checking and metrics collection with Prometheus and Grafana
- CI/CD automation with GitLab
- GitOps delivery with Argo CD, with separate dev and prod environments

**Features**

- ⚡ **FastAPI** REST API with CRUD logic
- 🍃 **MongoDB** persistence with a Docker volume or Kubernetes PVC
- 🐳 **Docker Compose** for local development and testing
- ☸️ **Helm chart** for Kubernetes deployment with namespace, service exposure, autoscaling, and ingress
- 🧪 **Minikube-ready deployment flow** for local cluster validation
- 🌐 **Ingress** for HTTP routing and external access inside the cluster
- ❤️ **Health endpoint** for service checks and automation
- 📊 **Prometheus metrics** on `/metrics` (request count, latency, status codes), scraped from every app pod
- 📈 **Prometheus and Grafana** deployed by the same Helm chart, each with its own ingress host
- 🔒 **Trivy security scanning** in the CI pipeline
- 🚀 **Container publishing** to the GitLab registry on `main`
- 🐙 **GitOps with Argo CD**: every build on `main` rolls out to dev automatically; prod is promoted by merge request

---

## 🏗 Architecture

```mermaid
flowchart LR
    Browser([🌐 Browser]) -->|HTTP| Ingress[Ingress<br/>task-service.local]
    Ingress --> Service[Service<br/>app:8000]
    Service --> API[⚡ FastAPI<br/>task-service]
    API -->|pymongo :27017| DB[(🍃 MongoDB<br/>task_database.tasks)]
    DB --- Vol[[💾 PVC /data/db]]
    Prom[📊 Prometheus<br/>prometheus.local] -->|scrapes /metrics<br/>on every app pod| API
    Grafana[📈 Grafana<br/>grafana.local] -->|queries| Prom
```

Prometheus finds the app pods through the Kubernetes API, so when the HPA adds or removes pods, the list of scrape targets follows automatically.

---

## 📂 Project Structure

```
TheProject/
├── .gitlab-ci.yml          # CI/CD: build → test → scan → publish → deploy
├── docker-compose.yml      # local Docker Compose stack
├── argocd/                 # Argo CD Applications, one per environment
│   ├── task-service-dev.yaml
│   └── task-service-prod.yaml
├── task-service/           # Helm chart for Kubernetes deployment
│   ├── Chart.yaml
│   ├── values.yaml         # defaults
│   ├── values-dev.yaml     # dev overrides; image tag updated by CI
│   ├── values-prod.yaml    # prod overrides; image tag promoted by MR
│   └── templates/
│       ├── app-deployment.yaml, app-service.yaml, HPA.yaml, ingress.yaml
│       ├── mongo-deployment.yaml, mongo-service.yaml, pvc.yaml
│       ├── prometheus-deployment.yaml, prometheus-service.yaml, prometheus-ingress.yaml
│       ├── prometheus-configmap.yaml   # scrape config: what Prometheus monitors
│       ├── prometheus-rbac.yaml        # lets Prometheus list pods in its namespace
│       └── grafana-deployment.yaml, grafana-service.yaml, grafana-ingress.yaml, pvcgrafana.yaml
├── k8s/                    # older plain manifests, kept for reference; the Helm chart replaces them
├── README.md
└── TaskService/
    ├── Dockerfile          # python:3.12-slim image running uvicorn
    ├── .dockerignore
    ├── requirements.txt    # fastapi, pydantic, pymongo, uvicorn, prometheus-fastapi-instrumentator, pytest, httpx
    ├── main.py             # API routes, MongoDB connection, /metrics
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

Access the app, Prometheus and Grafana through their ingress hosts. The ingress controller is always listening on the Minikube IP, so no port-forward is needed; `/etc/hosts` only has to map the names to that IP once:

```bash
echo "$(minikube ip) task-service.local prometheus.local grafana.local" | sudo tee -a /etc/hosts
curl http://task-service.local/health
curl http://prometheus.local/-/ready
```

> [!NOTE]
> A manual `helm install` and the Argo CD prod environment use the same hosts. The nginx ingress controller rejects a second Ingress for a host that is already taken, so run one or the other, not both. With Argo CD, use `helm uninstall task-service` to remove the manual release.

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
| ![GET](https://img.shields.io/badge/GET-2E7D32) | `/` | Service info and endpoint list | `{"service": "Task Service", ...}` |
| ![GET](https://img.shields.io/badge/GET-2E7D32) | `/health` | Service health check | `{"status": "ok"}` |
| ![GET](https://img.shields.io/badge/GET-2E7D32) | `/metrics` | Prometheus metrics | Prometheus text format |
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

The tests use `pytest` with FastAPI's `TestClient` and cover the health check, the `/metrics` endpoint, every CRUD endpoint, validation errors, and 400/404 handling. They talk to the real MongoDB container (each test cleans up the tasks it creates), so run them inside the service container:

```bash
docker compose up -d
docker compose exec -T task-service pytest -v
```

### Editor setup

For import resolution and autocomplete in VS Code, install the dependencies into a local virtual environment and select `./.venv/bin/python` as the interpreter (**Python: Select Interpreter**):

```bash
python3 -m venv .venv
.venv/bin/pip install -r TaskService/requirements.txt
```

`.venv/` is git-ignored. The tests that count still run inside the container.

---

## 📊 Monitoring

The Helm chart deploys Prometheus and Grafana next to the app, in the same namespace.

| Tool | Host (prod) | Host (dev) | Port |
|------|-------------|------------|------|
| Prometheus | `prometheus.local` | `prometheus-dev.local` | `9090` |
| Grafana | `grafana.local` | `grafana-dev.local` | `3000` |

**Metrics from the app.** [`prometheus-fastapi-instrumentator`](https://github.com/trallnag/prometheus-fastapi-instrumentator) exposes `/metrics` with request count, latency histograms and status codes per endpoint, for example `http_requests_total{handler="/tasks",method="GET",status="2xx"}`.

**What Prometheus scrapes.** The scrape config lives in the `prometheus-config` ConfigMap ([`prometheus-configmap.yaml`](task-service/templates/prometheus-configmap.yaml)):

| Job | Target | How it's found |
|-----|--------|----------------|
| `prometheus` | Prometheus itself | static, `localhost:9090` |
| `task-service` | every pod labelled `app: app` | Kubernetes pod discovery in the release namespace |

The app runs 2–5 replicas under the HPA, so Prometheus scrapes each pod directly instead of the Service, which would hit a random pod on every scrape. Pod discovery needs read access to the Kubernetes API: [`prometheus-rbac.yaml`](task-service/templates/prometheus-rbac.yaml) gives Prometheus a ServiceAccount with a Role that can only `get`, `list` and `watch` pods in its own namespace.

Changing the ConfigMap restarts Prometheus automatically: the Deployment carries a checksum of the config, so a new config means a new pod.

**Checking it works.** Open `http://prometheus.local/targets`: every app pod should be listed under `task-service` as **UP**.

**Grafana.** Log in at `http://grafana.local` (first login `admin` / `admin`) and add a Prometheus data source with the URL `http://prometheus:9090`.

---

## 🔄 CI/CD Pipeline

The GitLab pipeline (`.gitlab-ci.yml`) runs on **every push to `main`** and on **every merge request targeting `main`**.

```mermaid
flowchart LR
    A[🔨 Build<br/>candidate image] --> B[▶️ Start<br/>docker compose up]
    B --> C[❤️ Health check<br/>/health]
    C --> D[🧪 Tests<br/>pytest]
    D --> E[🔒 Trivy scan<br/>CRITICAL, HIGH]
    E --> F{Push to main?}
    F -->|yes| G[📦 Publish to<br/>GitLab Registry]
    G --> I[🐙 Deploy<br/>commit tag to values-dev.yaml]
    F -->|no, MR| H[✅ Done]
```

The image is built once, as a candidate tagged with the commit SHA. Every later job uses that same image, so the image that gets published is exactly the one that was tested and scanned.

On a push to `main`, the image is published to the project's Container Registry with two tags:

| Tag | Example |
|-----|---------|
| `latest` | `registry.gitlab.com/arielkochavii/theproject:latest` |
| `sha-<short-sha>` | `registry.gitlab.com/arielkochavii/theproject:sha-9b781db0` |

```bash
docker pull registry.gitlab.com/arielkochavii/theproject:latest
```

---

## 🐙 GitOps with Argo CD

The Git repository is the single source of truth for what runs in the cluster. The pipeline never runs `kubectl` or `helm` against the cluster and holds no cluster credentials. It only commits to Git, and Argo CD, running inside the cluster, applies whatever Git says.

```mermaid
flowchart LR
    Dev([👩‍💻 Push to main]) --> CI[GitLab CI<br/>build · test · scan · publish]
    CI -->|commits sha tag| DevValues[values-dev.yaml]
    MR([🔀 Merge request]) -->|copies tag| ProdValues[values-prod.yaml]
    DevValues --> Argo{{🐙 Argo CD}}
    ProdValues --> Argo
    Argo -->|auto sync| NsDev[namespace<br/>task-service-dev]
    Argo -->|auto sync| NsProd[namespace<br/>task-service]
```

| Environment | Namespace | Host | How it's updated |
|-------------|-----------|------|------------------|
| dev | `task-service-dev` | `task-service-dev.local`, `prometheus-dev.local`, `grafana-dev.local` | Automatically: the `update-dev` CI job commits the new `sha-<commit>` tag after every successful pipeline on `main` |
| prod | `task-service` | `task-service.local`, `prometheus.local`, `grafana.local` | By merge request: copy the tag running in dev into `values-prod.yaml` |

Both environments deploy the same Helm chart. Each `values-<env>.yaml` holds only what differs from `values.yaml`: the image tag, replica limits, ingress hosts, and storage size. Dev and prod run in the same cluster, so every host in dev ends in `-dev.local`; two Ingresses can't share a host. Images are always deployed by an immutable `sha-` tag, never `latest`, so every environment's version is recorded in Git.

**Rolling back** means running `git revert` on the commit that changed the tag. Argo CD then syncs the cluster back to the previous version.

**Manual changes don't last.** Both Applications have `selfHeal` enabled, so if someone runs `kubectl edit` in the cluster, Argo CD puts it back to what Git says. They also have `prune` enabled, so a resource deleted from Git is deleted from the cluster.

### Set up Argo CD on Minikube

```bash
minikube start --driver=docker
minikube addons enable ingress
minikube addons enable metrics-server   # needed by the HPA

# Install Argo CD with its Helm chart
helm repo add argo https://argoproj.github.io/argo-helm
helm repo update
helm install argocd argo/argo-cd --version 10.9.2 -n argocd --create-namespace --wait

# Register the dev and prod Applications
kubectl apply -f argocd/
```

<details>
<summary><b>Moving from a <code>kubectl apply</code> install to Helm</b></summary>

An older `kubectl apply` install leaves cluster-wide objects behind (the Argo CD CRDs, ClusterRoles and ClusterRoleBindings), and Helm refuses to install over objects it doesn't own. Hand them to the new release, then install with `--force-conflicts` so Helm takes over the fields the old install set:

```bash
for r in $(kubectl get crd -o name | grep argoproj) \
         $(kubectl get clusterrole,clusterrolebinding -l app.kubernetes.io/part-of=argocd -o name); do
  kubectl label $r app.kubernetes.io/managed-by=Helm --overwrite
  kubectl annotate $r meta.helm.sh/release-name=argocd meta.helm.sh/release-namespace=argocd --overwrite
done
helm upgrade --install argocd argo/argo-cd --version 10.9.2 -n argocd --create-namespace --force-conflicts --wait
```

If the `argocd` namespace was deleted while Applications still existed, it gets stuck in `Terminating`: the Applications' finalizer can only be cleared by the Argo CD controller, which is already gone. Remove the finalizers by hand and the namespace finishes deleting:

```bash
kubectl patch application <name> -n argocd --type=merge -p '{"metadata":{"finalizers":null}}'
```
</details>

Open the Argo CD UI:

```bash
kubectl port-forward -n argocd svc/argocd-server 8080:443
# user: admin, password:
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
```

Reach both environments through the ingress:

```bash
echo "$(minikube ip) task-service.local prometheus.local grafana.local" | sudo tee -a /etc/hosts
echo "$(minikube ip) task-service-dev.local prometheus-dev.local grafana-dev.local" | sudo tee -a /etc/hosts
curl http://task-service-dev.local/health
curl http://task-service.local/health
```

### CI setup for the dev deploy job

The `update-dev` job pushes to `main`, so it needs a token with write access:

1. **Settings → Access tokens:** create a project access token with the `Maintainer` role and the `write_repository` scope. Copy it; GitLab shows it only once.
2. **Settings → CI/CD → Variables:** add it as `GITOPS_TOKEN`, with **Masked** and **Protected** selected and the environment scope left at **All (default)**.
3. **Settings → Repository → Protected branches:** `main` must be protected, and **Allowed to push and merge** must include **Maintainers**.

The job pushes with `-o ci.skip`, so its own commit doesn't start another pipeline. If pipelines overlap, it never replaces a newer image tag with an older one.

A failed `update-dev` job leaves `values-dev.yaml` untouched, so dev keeps running the previous image. After fixing the cause, **Retry** the job; a retried job reads the current variables, so no new commit is needed.

| Error in the `update-dev` log | Cause | Fix |
|-------------------------------|-------|-----|
| `GITOPS_TOKEN is empty` | The variable is missing, is scoped to another environment, or is Protected while `main` isn't a protected branch | Check steps 2 and 3 above |
| `You are not allowed to upload code` (403) | The token can read but not push to `main` | Allow **Maintainers** to push to `main`, and make sure the token has the `Maintainer` role and the `write_repository` scope. A token's role and scopes can't be edited, so create a new one and update the variable |

### Promote to prod

```bash
git switch -c promote-prod
TAG=$(yq '.image.tag' task-service/values-dev.yaml)
yq -i ".image.tag = \"$TAG\"" task-service/values-prod.yaml
git commit -am "deploy(prod): task-service $TAG"
git push -u origin promote-prod   # then open a merge request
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
| `9090` | Prometheus |
| `3000` | Grafana |

---
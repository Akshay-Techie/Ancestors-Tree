# AnceTree

A web app to store and visualize your ancestor bloodline: add people (name, father, mother, birth/death years, places, notes), tag relationships (spouse, sibling, cousin, etc.), and view a **family tree** and **lifespan charts**. Data is stored in MySQL and served with a Python (Flask) backend.

## Features

- **People**: Add and edit persons with name, father, mother, birth year, death year, gender, place of birth/death, notes.
- **Relationships**: Tag any two people (spouse, sibling, cousin, friend, etc.) from the People view.
- **Family tree**: Interactive hierarchical tree (parent–child) with zoom and fit.
- **Dashboard**: Summary stats and charts (birth/death years, lifespan in years).
- **REST API**: `/api/persons`, `/api/persons/<id>`, `/api/tree`, `/api/stats/*`, etc.

## Quick start (local with Docker Compose)

```bash
docker compose up -d --build
open http://localhost:5000
```

## Run locally without Docker

1. Create MySQL database and user (`ancetree_db`, user `ancetree` / `ancetree_pass`).
2. `export MYSQL_HOST=localhost MYSQL_USER=ancetree MYSQL_PASSWORD=ancetree_pass MYSQL_DATABASE=ancetree_db`
3. `pip install -r requirements.txt && python app.py`

## Docker image and Docker Hub

```bash
docker build -t ancetree:latest .
docker tag ancetree:latest YOUR_DOCKERHUB_USER/ancetree:latest
docker push YOUR_DOCKERHUB_USER/ancetree:latest
```

## Deploy on Kubernetes

1. `kubectl apply -f k8s/namespace.yaml` and create the DB secret (see [docs/CICD-CREDENTIALS.md](docs/CICD-CREDENTIALS.md)).
2. `kubectl apply -f k8s/mysql-pvc.yaml` and `kubectl apply -f k8s/mysql-deployment.yaml`
3. `kubectl apply -f k8s/app-deployment.yaml`
4. Access via **NodePort**: `http://<VM_IP>:30080` or `kubectl port-forward -n ancestree svc/ancestree-web 5000:80`

## CI/CD (GitHub → Jenkins → Docker Hub → Kubernetes)

Pipeline: GitHub → Jenkins on Ubuntu VM → Docker build → Push to Docker Hub → Deploy to Kubernetes (NodePort).

- Use the **Jenkinsfile** in the repo; configure a Pipeline job from SCM (GitHub).
- **Where to store credentials**: see **[docs/CICD-CREDENTIALS.md](docs/CICD-CREDENTIALS.md)** for Jenkins credentials (Docker Hub, kubeconfig) and Kubernetes app secrets (MySQL, etc.).

## License

MIT

## 👨‍💻 Author

**Akshay Kumar**  
AWS DevOps Enthusiast | Future MLOps Engineer
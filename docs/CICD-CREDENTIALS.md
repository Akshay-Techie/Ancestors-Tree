# CI/CD credentials – where to store and how to use

Workflow: **GitHub → Jenkins (Ubuntu VM) → Docker Build → Push to Docker Hub → Deploy to Kubernetes (NodePort)**.

Credentials are split into **two places**: **Jenkins** (for the pipeline) and **Kubernetes** (for the running app). Never commit secrets to Git.

---

## 1. Jenkins credentials (pipeline only)

Used by Jenkins to push images and deploy. Store in **Jenkins Credentials** (Manage Jenkins → Credentials → System → Global credentials → Add).

| Purpose | Kind | Credential ID (use in Jenkinsfile) | What to store |
|--------|------|------------------------------------|----------------|
| **Docker Hub** | Username and password | `docker-hub-credentials` | Docker Hub username + password (or **Access Token** from Docker Hub → Account Settings → Security) |
| **Kubernetes** | Secret file **or** Kubeconfig content | `kubeconfig-ancestree` | File: `~/.kube/config` from the VM (or content of that file as “Secret text”) |
| **App DB secret** (optional) | Username and password or Secret text | `ancetree-db-secret` | Only if Jenkins creates the K8s Secret; see section 3. |

Set **DOCKER_HUB_USER** in Jenkins (Manage Jenkins → System → Global properties → Environment variables, or in the pipeline job’s environment) so the pipeline can push to `DOCKER_HUB_USER/ancetree:tag`.

### Add in Jenkins UI

1. **Docker Hub**  
   - Kind: **Username and password**  
   - Scope: **Global**  
   - Username: your Docker Hub username  
   - Password: Docker Hub password or **Access Token**  
   - ID: `docker-hub-credentials`  
   - Description: e.g. “Docker Hub for AnceTree”

2. **Kubernetes**  
   - Kind: **Secret file**  
   - Scope: **Global**  
   - File: upload your `kubeconfig` (e.g. `~/.kube/config` from the Ubuntu VM)  
   - ID: `kubeconfig-ancestree`  
   - Description: e.g. “Kubeconfig for AnceTree cluster”  

   **Or** if your cluster uses a service account token: use **Secret text** and paste the token; then in the pipeline you’ll use `kubectl` with `--token=...` instead of `--kubeconfig`.

---

## 2. Kubernetes credentials (runtime – app and MySQL)

The **AnceTree app and MySQL** need DB credentials at runtime. Those must live in the **cluster**, not in Git.

### Option A: One-time manual (simplest)

**If you already have a `mysql-secret.yaml`** with base64 `MYSQL_ROOT_PASSWORD` and `MYSQL_PASSWORD`:

1. Use the **ancestree** secret (our app expects `ancestree-db-secret` in namespace `ancetree`). Copy the example and add your values:

   ```bash
   cd /path/to/Project-02
   cp k8s/ancestree-db-secret.example.yaml k8s/ancestree-db-secret.yaml
   ```

2. Edit `k8s/ancestree-db-secret.yaml`: keep your existing base64 values for `MYSQL_ROOT_PASSWORD` and `MYSQL_PASSWORD`, and set `SECRET_KEY` to a random string (e.g. `openssl rand -hex 24`). Do **not** commit this file.

3. Create namespace and apply the secret, then deploy the rest:

   ```bash
   kubectl apply -f k8s/namespace.yaml
   kubectl apply -f k8s/ancestree-db-secret.yaml
   kubectl apply -f k8s/mysql-pvc.yaml
   kubectl apply -f k8s/mysql-deployment.yaml
   kubectl apply -f k8s/app-deployment.yaml
   ```

   Or run the Jenkins pipeline (it will apply everything except the secret; the secret must already exist).

**Otherwise**, create the secret from literal values (no file in Git with real passwords):

   ```bash
   kubectl create namespace ancestree
   kubectl create secret generic ancestree-db-secret -n ancestree \
     --from-literal=MYSQL_USER=ancetree \
     --from-literal=MYSQL_PASSWORD='your_secure_mysql_password' \
     --from-literal=MYSQL_ROOT_PASSWORD='your_secure_root_password' \
     --from-literal=MYSQL_DATABASE=ancetree_db \
     --from-literal=MYSQL_HOST=mysql \
     --from-literal=SECRET_KEY='your_flask_secret_key'
   ```

2. Deploy MySQL and app (Jenkins can do this, or you run `kubectl apply -f k8s/`). The app and MySQL will read from `ancestree-db-secret`.

### Option B: Jenkins creates/updates the K8s secret

Store the same values in **Jenkins Credentials** (e.g. Username and password with ID `ancetree-db-secret`: username = `ancetree`, password = your MySQL password), and add a pipeline stage that runs:

```bash
kubectl create secret generic ancestree-db-secret -n ancestree \
  --from-literal=MYSQL_USER=ancetree \
  --from-literal=MYSQL_PASSWORD=$MYSQL_PASSWORD \
  --from-literal=MYSQL_ROOT_PASSWORD=$MYSQL_ROOT_PASSWORD \
  --from-literal=MYSQL_DATABASE=ancetree_db \
  --from-literal=MYSQL_HOST=mysql \
  --from-literal=SECRET_KEY=$SECRET_KEY \
  --dry-run=client -o yaml | kubectl apply -f -
```

Here `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD`, `SECRET_KEY` are bound from Jenkins credentials (e.g. with `withCredentials`). That way the cluster always gets the secret from Jenkins; no secret file in Git.

---

## 3. Summary: who fetches what

| Credential | Stored where | Who fetches / uses it |
|------------|-------------|-------------------------|
| Docker Hub login | Jenkins Credentials (`docker-hub-credentials`) | Jenkins: `docker login` then `docker push` |
| Kubeconfig / K8s token | Jenkins Credentials (`kubeconfig-ancestree`) | Jenkins: `kubectl apply` / deploy |
| MySQL + Flask secrets | Kubernetes Secret `ancetree-db-secret` | App and MySQL pods (via `envFrom` / `secretRef`) |

Jenkins **never** needs the MySQL password for the app to run; it only needs it if you choose **Option B** so that Jenkins creates/updates the K8s Secret.

---

## 4. Quick checklist on the Ubuntu VM

- [ ] Jenkins installed, pipeline runs from GitHub (webhook or poll).
- [ ] Docker installed; Jenkins user can run `docker` (in `docker` group).
- [ ] `kubectl` installed and `~/.kube/config` (or equivalent) points to your cluster.
- [ ] Credentials in Jenkins: `docker-hub-credentials`, `kubeconfig-ancestree` (and optionally `ancetree-db-secret` for Option B).
- [ ] If Option A: run `kubectl create secret generic ancestree-db-secret ...` once on the VM.
- [ ] Pipeline builds image, pushes to Docker Hub, then applies `k8s/` (namespace, MySQL, app, NodePort service).
- [ ] Access app via **NodePort**: `http://<VM_IP>:<NodePort>` (NodePort value in `k8s/app-deployment.yaml` or from `kubectl get svc -n ancestree`).

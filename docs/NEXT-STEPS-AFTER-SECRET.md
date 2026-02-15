# Next steps after creating mysql-secret / ancestree-db-secret

You already have **mysql-secret.yaml** with `MYSQL_ROOT_PASSWORD` and `MYSQL_PASSWORD` (base64). The app and MySQL in this project expect a secret named **ancestree-db-secret** in the **ancetree** namespace with a few more keys. Do this once, then run Jenkins or apply the rest.

---

## 1. Create the secret Kubernetes expects

On your Ubuntu VM (where you have `kubectl` and `kubeconfig`):

```bash
cd /path/to/Project-02   # or clone the repo here
cp k8s/ancestree-db-secret.example.yaml k8s/ancestree-db-secret.yaml
```

Edit **k8s/ancestree-db-secret.yaml**:

- Leave **data** as-is (your existing base64 values):
  - `MYSQL_ROOT_PASSWORD: "QWtzaDcxOTk="`
  - `MYSQL_PASSWORD: "R2VuZXhpc0A3MTk5"`
- Set **SECRET_KEY** in `stringData` to a random value, e.g.:
  ```bash
  openssl rand -hex 24
  ```
  Put that in place of `CHANGE-ME-use-openssl-rand-hex-24`.

Do **not** commit `ancestree-db-secret.yaml` (it’s in `.gitignore`).

---

## 2. Apply the secret and namespace

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/ancestree-db-secret.yaml
```

Check:

```bash
kubectl get secret ancestree-db-secret -n ancestree
```

---

## 3. Deploy the rest (choose one)

**Option A – Run the Jenkins pipeline**

- Push your code (including the Jenkinsfile and `k8s/` without the real secret file) to GitHub.
- In Jenkins, run the pipeline. It will build the image, push to Docker Hub, and apply MySQL + app. The secret is already in the cluster from step 2.

**Option B – Apply manifests by hand**

```bash
kubectl apply -f k8s/mysql-pvc.yaml
kubectl apply -f k8s/mysql-deployment.yaml
# Wait for MySQL to be ready (e.g. kubectl get pods -n ancestree -w)
kubectl apply -f k8s/app-deployment.yaml
```

---

## 4. Open the app

- **NodePort**: `http://<VM_IP>:30080`
- Or: `kubectl port-forward -n ancestree svc/ancestree-web 5000:80` and open `http://localhost:5000`

---

**Summary:** Your **mysql-secret.yaml** was only for reference. The cluster uses **ancestree-db-secret** (same password values, plus `MYSQL_USER`, `MYSQL_DATABASE`, `MYSQL_HOST`, `SECRET_KEY`). Create that once from the example file, then deploy via Jenkins or `kubectl apply`.

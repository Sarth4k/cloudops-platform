# CloudOps Platform

GitOps deployment of 3 Python microservices on Kubernetes.

    git push -> GitHub Actions (test, build, Trivy scan, push to GHCR)
             -> image tag updated in Helm values -> Argo CD syncs the cluster

    client -> gateway -> users / orders -> PostgreSQL
    Prometheus scrapes /metrics -> Grafana, Alertmanager

Har phase chalao, samjho, phir commit karo.

## Phase 1: Docker Compose

    cp .env.example .env      # password badlo (sirf letters aur numbers)
    docker compose up --build
    curl -X POST localhost:8000/api/users -H "content-type: application/json" -d '{"name":"Sarthak"}'
    curl localhost:8000/api/users

Break it: `docker compose stop users`, phir request bhejo. 502 kyun aaya?

## Phase 2: CI

GitHub pe `cloudops-platform` naam ka public repo banao aur `main` pe push karo.
Actions pass hone ke baad teeno GHCR packages ko Public karo (Package settings).
CI values.yaml commit karta hai, isliye agle push se pehle `git pull --rebase`.

## Phase 3: Kubernetes (Minikube)

    git pull --rebase       # CI ne jo image tag likha, wo lao
    minikube start --cpus=4 --memory=6g
    minikube addons enable metrics-server
    kubectl create namespace cloudops
    PASS=your-password-here
    kubectl -n cloudops create secret generic db-secret \
      --from-literal=password=$PASS \
      --from-literal=url=postgresql://app:$PASS@db:5432/app
    helm install cloudops helm/cloudops -n cloudops
    kubectl -n cloudops get pods
    kubectl -n cloudops port-forward svc/gateway 8000:8000

## Phase 4: Argo CD

Pehle `helm uninstall cloudops -n cloudops` (isse database data bhi jayega).

    kubectl create namespace argocd
    kubectl apply -n argocd --server-side -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
    kubectl apply -f argocd/app.yaml

Rollback: `git revert <deploy commit>` aur push.

## Phase 5: Monitoring

    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
    helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace

Phir values.yaml mein `monitoring.enabled: true` karke push karo.

## Failure tests (results yahan likho)

- [ ] Pod delete karo: kitni der mein wapas aaya?
- [ ] DB band karo: readiness ka kya hua?
- [ ] Galat image tag deploy karo, phir rollback
- [ ] Load test (`hey` ya `k6`): HPA ne kitne pods banaye?

## Baaki (abhi bana nahi)

Terraform se AWS demo environment.

# CloudOps Platform

A Windows Docker Desktop lab for operating three FastAPI services. See [verification log](PROJECT_PROGRESS.md) for actual results. [Passing GitHub Actions run](https://github.com/Sarth4k/cloudops-platform/actions/runs/49846667142) covers tests, three image builds, Trivy scans, GHCR publication and a release commit. Argo CD deployed those images to kind.

## Start the interview demo

With Docker Desktop running and the provisioned cluster available, run these commands from the active project root. The first checks the Argo CD application, GHCR tag, replicas, metrics, storage and API response types. The second opens a local tunnel until Ctrl+C.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/verify.ps1
kubectl --kubeconfig .local/config -n cloudops port-forward svc/gateway 18082:8000
```

Open http://127.0.0.1:18082/api/users and /api/orders. Port 8000 on Windows belongs to the separate Compose stack. To see the dashboards, open another project terminal and run these commands one per terminal.

```powershell
kubectl --kubeconfig .local/config -n monitoring port-forward svc/monitoring-grafana 3000:80
kubectl --kubeconfig .local/config -n monitoring port-forward svc/monitoring-kube-prometheus-prometheus 9090:9090
kubectl --kubeconfig .local/config -n monitoring port-forward svc/monitoring-kube-prometheus-alertmanager 9093:9093
kubectl --kubeconfig .local/config -n argocd port-forward svc/argocd-server 8443:443
```

Open Grafana at http://localhost:3000/d/cloudops and check the CloudOps dashboard. Keep credentials off screen during demos. Use Prometheus Targets at http://localhost:9090/targets and Alertmanager at http://localhost:9093. Argo CD uses HTTPS on port 8443. The CLI verification works without a browser login.

## Request path

```mermaid
flowchart LR
 Client --> Gateway
 Gateway -->|HTTP| Users
 Gateway -->|HTTP| Orders
 Users --> PostgreSQL
 Orders --> PostgreSQL
 PostgreSQL --> Volume
 Gateway & Users & Orders -->|metrics| Prometheus
 Prometheus --> Grafana
 Prometheus --> Alertmanager
```

The gateway routes by service name. Only it publishes a host port in Compose. The two backends share a database for this lab. Each checks connectivity on /readyz. The gateway checks its own readiness only. A successful gateway health response alone cannot prove downstream availability.

## Build and delivery

```mermaid
flowchart LR
 PR --> Tests
 Main --> Tests
 Tests --> HelmLint
 HelmLint -->|main only| Matrix[Build three images]
 Matrix --> Trivy --> GHCR --> Verify[Inspect manifests]
 Verify -->|all jobs succeeded| Commit[Commit SHA to Helm values]
```

```mermaid
flowchart LR
 Git[main helm/cloudops] --> ArgoCD
 ArgoCD -->|render and reconcile| Cluster
 Cluster -->|live state| ArgoCD
 Cluster -->|pull SHA tag| GHCR
 Revert[Revert deployment commit] --> Git
```

The workflow tests pull requests. Service, test and workflow pushes to main or manual dispatch on main build images. Trivy fails the build on fixable critical findings. A SHA tag identifies source but can be overwritten. For stricter integrity deploy digests. The release job needs write access to main. A protected branch may require a release PR instead. Never force-push to bypass a branch rule.

## Compose demo

Run from this directory in PowerShell. Use Docker Desktop Linux containers. Check disk space on both the project and Docker data drives first. Avoid starting Docker workloads while storage reports I/O errors.

1. On a fresh clone only, copy .env.example to .env. Set a unique alphanumeric POSTGRES_PASSWORD privately before starting. Keep the existing password when reusing a volume.
2. Start the stack and inspect it. Use quiet validation because expanded Compose output can contain credentials.

```powershell
docker compose config --quiet
docker compose up -d --build --wait --no-recreate
docker compose ps
Invoke-RestMethod http://127.0.0.1:8000/healthz
Invoke-RestMethod http://127.0.0.1:8000/api/users
Invoke-RestMethod http://127.0.0.1:8000/api/orders
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/compose-test.ps1
```

The last command starts cloudops-verify on port 18083. It submits valid and invalid requests through the gateway, restarts only the test database container, then looks for saved records. It preserves the test volume. The main stack stays separate.

Run unit tests in a disposable runner using the built backend image. The tests use temporary SQLite databases. The integration script separately checks PostgreSQL.

```powershell
docker run --rm -v "${PWD}/services:/src/services:ro" -v "${PWD}/tests:/src/tests:ro" -w /src cloudops-platform-users sh -c 'pip install -q pytest httpx && python -m pytest -p no:cacheprovider -q'
```

## Kubernetes setup

Use a dedicated kind cluster on Docker Desktop. Put kind v0.30.0 at .local/kind.exe and Helm v3.18.6 at .local/windows-amd64/helm.exe using the official release archives and checksums. Docker Desktop supplies kubectl. Run commands below in a project-only PowerShell session with local scripts permitted. The environment helper points Kubernetes and Helm state into the ignored .local directory.

```powershell
. ./scripts/env.ps1
& $kind get clusters
# Only on first creation when cloudops is absent
& $kind create cluster --name cloudops --kubeconfig $env:KUBECONFIG --wait 180s
Confirm-CloudOpsCluster
kubectl get nodes
kubectl wait --for=condition=Ready nodes --all --timeout=180s
./scripts/database.ps1
```

Stop on any error. The database helper creates a random credential and connection URL via stdin. It refuses to replace credentials for existing storage. Keep the original Secret with the volume. Avoid dumping Secret manifests.

For autoscaling, download metrics-server v0.8.0 components.yaml from the Kubernetes SIGs metrics-server release. For this local kind lab only, add --kubelet-insecure-tls to the metrics-server container args if kubelet certificate validation fails. Apply the reviewed file with kubectl apply -f .local/metrics.yaml. Confirm kubectl top nodes returns values.

### Local Helm rehearsal

Use a separate namespace so Helm and Argo CD never manage the same objects. Run ./scripts/database.ps1 -Namespace rehearsal to provision its own database Secret.

```powershell
foreach ($s in 'gateway','users','orders') {
  docker build -t cloudops/$s-local:demo services/$s
  docker tag cloudops/$s-local:demo cloudops/cloudops-${s}:demo
  & $kind load docker-image cloudops/cloudops-${s}:demo --name cloudops
}
& $helm lint helm/cloudops
& $helm template lab helm/cloudops --set monitoring.enabled=true | Select-String '^kind:'
& $helm upgrade --install lab helm/cloudops -n rehearsal --set registry=cloudops --set tag=demo --wait
kubectl -n rehearsal get pods,svc,hpa,pvc
kubectl -n rehearsal port-forward svc/gateway 18081:8000
```

In another shell call http://127.0.0.1:18081/api/users. For a rolling upgrade build and load a second tag for all services, repeat upgrade with that tag, then inspect kubectl -n rehearsal rollout status deployment/gateway and helm history lab -n rehearsal. Roll back with helm rollback lab 1 -n rehearsal --wait if revision 1 was healthy. PostgreSQL uses Recreate to avoid concurrent writers. Application pods use rolling updates with zero unavailable and one surge.

### Monitoring and GitOps

Install the monitoring CRDs before enabling monitoring in Git. Use the monitoring release name for selector matching. Review changes before applying third-party manifests. Pin the reviewed versions for repeatable deployments.

```powershell
& $helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
& $helm upgrade --install monitoring prometheus-community/kube-prometheus-stack --version 96.3.0 -n monitoring --create-namespace -f monitoring/values.yaml --wait --timeout 12m
kubectl create namespace argocd
kubectl apply --server-side -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/install.yaml
kubectl -n argocd rollout status deployment/argocd-server
```

Before syncing, verify all three GHCR images exist at the same SHA and are readable by the cluster. Private packages require authorized image pull credentials on the cloudops service account. Confirm main has that SHA in values.yaml and set monitoring.enabled to true through a reviewed Git change. Then apply the application.

```powershell
kubectl apply -f argocd/app.yaml
kubectl -n argocd get application cloudops -w
kubectl -n cloudops get pods,hpa,pvc
kubectl -n cloudops port-forward svc/gateway 18082:8000
```

Wait for Synced and Healthy. In separate terminals forward monitoring-grafana 3000:80, monitoring-kube-prometheus-prometheus 9090:9090 and monitoring-kube-prometheus-alertmanager 9093:9093 using kubectl -n monitoring port-forward svc/NAME PORTS. Verify service names with kubectl -n monitoring get svc. Use credentials privately. Grafana sidecar imports CloudOps | Services. Check targets, run sum by(service) (rate(http_requests_total[2m])) after traffic and compare against dashboard throughput. Local Alertmanager is a UI-only receiver. No external notifications are configured.

## Five-minute demonstration

1. Show Compose status and a gateway read. Explain DNS and the named data volume.
2. Open the Actions matrix. Check each scan, publication and image manifest. Compare the release commit with the running image tag.
3. Show Argo sync and Kubernetes replicas. Change a managed field in a disposable lab and watch self-healing. Undo a release by reverting its Helm tag commit through review.
4. Generate requests for several minutes. Compare CPU against the 70% target of a 50m request. Watch HPA and replicas. Scaling is capped at five per service.
5. Show Grafana throughput, 5xx percentage, p95 latency and pod resources. Confirm alert state in both Prometheus and Alertmanager before claiming delivery.

## Cleanup

Stop port forwards with Ctrl+C. Use docker compose stop and docker compose -p cloudops-verify stop to retain volumes. Never use -v unless intentionally deleting database data. Delete the Argo Application before removing the controller to stop reconciliation. Check remaining workloads separately. Helm uninstall can delete the chart PVC. Back up data and get explicit approval before uninstalling lab or deleting namespaces. For full disposal of an approved disposable cluster use .local/kind.exe delete cluster --name cloudops with the project kubeconfig selected. This removes all cluster data including monitoring, metrics-server and Argo CD. It does not remove published GHCR images. Avoid system-wide Docker prune.

See [practice and incident notes](PRACTICE.md).

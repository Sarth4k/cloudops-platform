# Read-only proof of the current deployment. Run in PowerShell from the repo root.
$ErrorActionPreference = 'Stop'
. ./scripts/env.ps1
Confirm-CloudOpsCluster
function Get-ClusterJson {
    $response = kubectl @args
    if ($LASTEXITCODE) { throw "Kubernetes check failed" }
    return ($response -join "`n" | ConvertFrom-Json)
}
$app = Get-ClusterJson -n argocd get application cloudops -o json
if ($app.status.sync.status -ne 'Synced' -or $app.status.health.status -ne 'Healthy') { throw 'Check Argo CD status' }
"Argo CD synced and healthy at $($app.status.sync.revision)"
$tag = ((Get-Content helm/cloudops/values.yaml | Select-String '^tag:').Line -split ' ')[1].Trim('"')
foreach ($service in 'gateway','orders','users') {
    $deployment = Get-ClusterJson -n cloudops get deployment $service -o json
    if ($deployment.spec.template.spec.containers[0].image -ne "ghcr.io/sarth4k/cloudops-${service}:$tag" -or
        $deployment.status.availableReplicas -lt 1 -or $deployment.status.updatedReplicas -ne $deployment.spec.replicas) {
        throw "Check $service rollout or local Git revision"
    }
    "$service available $($deployment.status.availableReplicas) at $tag"
}
kubectl -n cloudops get hpa,pvc
kubectl top nodes
if ($LASTEXITCODE) { throw 'Metrics unavailable' }
$prom = '/api/v1/namespaces/monitoring/services/http:monitoring-kube-prometheus-prometheus:9090/proxy/api/v1'
$targets = (Get-ClusterJson get --raw "$prom/targets").data.activeTargets | Where-Object scrapePool -match '/cloudops/cloudops/'
foreach ($name in 'gateway','users','orders') {
    if (!($targets | Where-Object { $_.labels.service -eq $name -and $_.health -eq 'up' })) { throw "Missing healthy target for $name" }
}
"CloudOps targets up: $(@($targets | Where-Object health -eq 'up').Count) / $(@($targets).Count)"
@"
import httpx
for path in ("/api/users","/api/orders"):
    r = httpx.get("http://gateway:8000"+path, timeout=10)
    assert r.status_code == 200 and isinstance(r.json(), list)
    print(path, r.status_code)
"@ | kubectl -n cloudops exec -i deployment/gateway -- python -
if ($LASTEXITCODE) { throw 'Request failed' }

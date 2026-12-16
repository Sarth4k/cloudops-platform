param([ValidateSet("cloudops","rehearsal")][string]$Namespace="cloudops")
$ErrorActionPreference = 'Stop'
. ./scripts/env.ps1
Confirm-CloudOpsCluster
kubectl get namespace $Namespace --ignore-not-found -o name | Out-Null
if ($LASTEXITCODE) { throw 'Cluster unavailable' }
kubectl create namespace $Namespace --dry-run=client -o yaml | kubectl apply -f -
if ($LASTEXITCODE) { throw 'Namespace unavailable' }
$existing = kubectl -n $Namespace get secret db-secret --ignore-not-found -o name
if ($LASTEXITCODE) { throw 'Cannot check Secret' }
if (!$existing) {
    if (kubectl -n $Namespace get pvc pgdata --ignore-not-found -o name) { throw 'Restore original Secret for existing PVC' }
    if ($LASTEXITCODE) { throw 'Cannot check storage' }
    $bytes = New-Object byte[] 32
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $pass = [BitConverter]::ToString($bytes).Replace('-','')
    try {
        $obj = @{apiVersion='v1'; kind='Secret'; metadata=@{name='db-secret'}; stringData=@{password=$pass; url="postgresql+psycopg://app:$pass@db:5432/app"}}
        $obj | ConvertTo-Json -Depth 5 -Compress | kubectl -n $Namespace create -f - 2>$null
        if ($LASTEXITCODE) { throw 'Secret creation failed' }
    } finally { $pass=$null; $obj=$null; [Array]::Clear($bytes,0,$bytes.Length) }
}

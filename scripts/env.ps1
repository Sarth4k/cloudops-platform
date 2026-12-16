$env:KUBECONFIG="$PWD/.local/config"
$env:HELM_CACHE_HOME="$PWD/.local/cache"
$env:HELM_CONFIG_HOME="$PWD/.local/helm"
$env:HELM_DATA_HOME="$PWD/.local/data"
$helm="$PWD/.local/windows-amd64/helm.exe"
$kind="$PWD/.local/kind.exe"
function Confirm-CloudOpsCluster {
    if ((kubectl config current-context) -ne 'kind-cloudops') { throw 'Expected kind-cloudops' }
}

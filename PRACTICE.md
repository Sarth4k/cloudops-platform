# CloudOps interview lab

These are rehearsal scenarios. Run them only after storage recovery, using a disposable stack and a temporary branch. Record the symptom, hypothesis, evidence, recovery and retest before opening the hints.

## Troubleshooting exercises

1. Compose returns 502 for users but orders works. Which connection would you test first?
2. Git says main is current but the GitHub SHA differs. How do you inspect this without overwriting work?
3. Tests and scans pass but a single matrix push fails. Should a release proceed?
4. A pod is Running but receives no requests. Where is it excluded?
5. A Helm upgrade points to a nonexistent image. How do you preserve availability?
6. A manual change to a managed Deployment keeps disappearing. Why?
7. Stop synthetic traffic. Why might a rate panel be blank while the target is healthy?
8. A deployment has zero available replicas. How can you distinguish a rule that never fired from a receiver that never notified?

<details><summary>Diagnostic hints and recovery</summary>

1. Compare gateway health with backend readiness. In an isolated Compose stack, stop users and test both paths. Start users again and repeat. Inspect service DNS before changing ports.
2. Compare git ls-remote origin refs/heads/main with git rev-parse HEAD. Fetch, inspect git log HEAD..origin/main and use a fast-forward only when appropriate.
3. Inspect the exact registry response, package ownership and Actions access. Retry transient failures only. The release must wait for every matrix job. Never print login tokens.
4. Check readiness, Service selectors and EndpointSlices. A failed database SELECT 1 can remove a backend from ready endpoints without terminating it.
5. Check pod events and helm history. Roll back the rehearsal release to a healthy revision. Check rollout status and call both routes.
6. Compare the Argo CD diff against Git. Change the desired version through review. Revert a bad tag commit to recover.
7. Check scrape targets, metric labels, query time range and whether the counter has observations. Generate traffic for at least two scrape intervals.
8. Check rule discovery, pending duration, firing state, Alertmanager targets and routing. This lab has no external receiver.

</details>

## Interview questions with short answers

### Docker
1. Why does the gateway use users instead of localhost? Compose DNS resolves service names. Localhost is the gateway container itself.
2. What persists when a container is recreated? Data stored on a retained volume.
3. Why use a non-root UID? It limits process privileges.
4. Why copy requirements first? Docker can reuse the dependency layer after code edits.
5. Why test PostgreSQL separately? SQLite cannot validate the PostgreSQL driver, authentication or network path.

### Git
1. What is origin/main? A cached tracking reference.
2. What does fetch change? Local Git objects and remote tracking references.
3. Why use --ff-only? It refuses divergent history.
4. Does .gitignore protect tracked files? No. Check the index and history.
5. What if credentials were committed? Revoke them first, then coordinate cleanup.

### CI
1. Why a matrix? Separate image jobs with common steps.
2. Why SHA tags? Traceability to a source revision.
3. Are SHA tags immutable? Only with enforced policy. A digest identifies exact content.
4. What does Trivy block here? Fixable critical findings.
5. Why separate release permissions? Only the release job needs repository write access.

### Kubernetes
1. What restarts a stuck container? A failing liveness probe after its threshold.
2. What controls traffic eligibility? Readiness.
3. What does HPA CPU utilization compare? Usage to requested CPU.
4. What is a PVC? A request for persistent storage.
5. Why maxUnavailable zero? Keep existing ready replicas during a rollout if capacity permits.

### Helm
1. What is a chart? Templates plus metadata and defaults.
2. What does lint check? Chart structure and rendering issues.
3. What does template produce? Rendered manifests without installing.
4. What does rollback restore? A prior release revision, not database contents.
5. Why separate rehearsal? Avoid competing controllers managing the same resources.

### GitOps
1. What is desired state? Reviewed configuration in Git.
2. What is drift? A difference between live and desired resources.
3. What does prune do? Removes managed resources absent from desired state.
4. Why revert in Git? It makes the recovery persistent across reconciliation.
5. What triggers image rollout? A changed image reference in the pod template.

### Monitoring
1. Why rate on a counter? It estimates change per second and handles resets.
2. What is p95? An estimated latency at or below which 95 percent of observations fall.
3. What discovers scrape endpoints? A ServiceMonitor selecting labeled Services.
4. Why use for in alerts? Require a sustained condition before firing.
5. What does Alertmanager do? Groups, routes and silences alerts.

### Demonstration
1. What evidence proves networking? Live gateway reads and direct backend readiness.
2. What proves persistence? Reading a unique record after database recreation.
3. What proves delivery? Matching source SHA, registry manifest and live pod image.
4. What proves scaling? Recorded load, utilization and replica changes.
5. What was the real incident? Host storage exhaustion coincided with Docker read-only errors and a kind readiness timeout. Recovery is pending.

## Resume bullets supported by observed checks

- Verified a four-container FastAPI and PostgreSQL Compose stack through gateway GET requests, backend readiness checks and a direct SQL query.
- Ran three passing automated API tests in a disposable Python container and isolated a GitHub Actions failure to the orders image publication step.
- Validated a Helm chart with monitoring enabled and disabled and rendered 16 Kubernetes resources including autoscalers and monitoring definitions.
- Deployed three FastAPI services to a local Kubernetes cluster using Helm and Argo CD, verified automatic drift correction and demonstrated a Git-based configuration rollback.
- Verified a GitHub Actions delivery pipeline with matrix builds, Trivy critical vulnerability checks and GHCR publication for three SHA-tagged images.
- Observed gateway replicas increase from two to five under synthetic traffic and verified a six-panel Grafana dashboard and a local Prometheus-to-Alertmanager test alert.

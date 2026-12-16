# Verified project progress

## Completed on the local lab

| Phase | Result |
| --- | --- |
| 1. Compose | Three pytest cases passed. Two live routes returned 200. Verified invalid input (422), creation (201), listing and unique records after a PostgreSQL restart on a separate volume. |
| 2. Git | Verified origin and project root. Fast-forwarded the upstream README change. Confirmed local credentials and tooling are ignored. |
| 3. CI | [Run 49846667142](https://github.com/Sarth4k/cloudops-platform/actions/runs/49846667142) passed tests, three builds, Trivy gates, GHCR publication and release. Verified anonymous manifest access to all three SHA tags. |
| 4. Kubernetes | kind v1.34.0 Ready, metrics-server responsive, claim Bound. Gateway and users scaled from two pods to five during a lab run with 4,634 successful reads in 100 seconds. The generator ran inside one gateway pod, contributing to its CPU. This is a scaling exercise, not a throughput benchmark. |
| 5. Helm | Helm 3.18.6 lint passed with monitoring both on and off. Rehearsal revisions 1 to 4 covered installation, upgrade, rollback to revision 1 and upgrade again. |
| 6. Argo CD | v3.6.7 synced the public chart. Temporary local overrides were removed after CI published b3b8a6d. The running pods used the full SHA from deployment commit 31c0700. A changed Service label self-healed within 12 seconds. Metadata commit 6d526fb reached the cluster and Git revert e495c21 removed the annotation. |
| 7. Observability | kube-prometheus-stack 96.3.0 ran locally. Verified live app targets and healthy rule evaluation. Grafana returned six panels. Time-limited CloudOpsLocalSmoke fired in Prometheus, appeared in Alertmanager and became inactive. No external messages. |
| 8. AWS | Excluded. No Terraform deployment or paid resources. |
| 9. Documentation | README includes diagrams, installation, demo and cleanup. PRACTICE includes incident exercises, questions and evidence-based resume bullets. |

## Incidents and decisions

- The SQLAlchemy PostgreSQL driver and installed package must match. Both backends use psycopg[binary]. Compose and the Kubernetes Secret helper explicitly select postgresql+psycopg.
- The container user did not have the pytest executable on PATH. Running python -m pytest worked. One Starlette test client deprecation warning remains.
- [Original failed run](https://github.com/Sarth4k/cloudops-platform/actions/runs/49831613198) stopped at the orders image push. Its exact registry error was not established. Added retries and manifest verification. The subsequent run passed.
- Host disk exhaustion caused Docker I/O errors and a kind readiness timeout. After an offline checksum-verified backup, Docker Desktop migrated the disk. All 14 image IDs, 20 container IDs and four volume names matched immediately after migration. The original application database answered SQL queries.
- The interrupted cloudops-check test database reported an invalid PG_VERSION. Its containers were stopped and the volume retained. The separate cloudops-verify database passed the restart test. No original data was reset.
- Backend startup initially raced PostgreSQL. Added a database wait init container. The cluster recovered and rolled out the revised chart.
- Metrics discovery initially lagged resource creation. Confirm actual target health before relying on dashboards. A missing 5xx series produced an empty panel. Added a per-service zero fallback for observed traffic.

## Remaining boundaries

This single-node lab has a single PostgreSQL pod, local storage, public images and UI-only alerts. It does not establish high availability, backup restoration, or external notification delivery. The synthetic alert verified the delivery path. The real error-rate and availability rules were checked for evaluation health, without inducing an outage. The old test volume remains preserved for investigation.

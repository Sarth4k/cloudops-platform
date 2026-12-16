# Verification log
- Docker Desktop runs all four services. Both live GET endpoints returned 200.
- The old psycopg2 dependency was replaced by psycopg[binary] in users and orders.
- Fast-forwarded main from 61a7360 to 5a489f6 (README edit only). Local .env ignored.
- GitHub run 49831613198 failed at orders image push. Release unverified.
- Pending isolated database persistence, cluster, monitoring, GitOps and final documentation.
- Live gateway resolved both backends and got readiness 200. Users SQL SELECT 1 returned 1 via psycopg.
- Docker test runner needed python -m pytest because pytest was outside PATH. Three tests passed with one Starlette deprecation warning.
- GitHub jobs test, users and gateway passed. Orders failed on docker push. Release skipped.
- Compose config validated. Test stack cloudops-check failed during DB startup and cleanup due to Docker read-only storage. POST and persistence unverified.
- C drive full during kind bootstrap. Node readiness timed out. API returned EOF. Do not install more until Docker storage recovers. No shared Docker cleanup attempted.
- Helm 3.18.6 lint passed with monitoring off and on. Enabled template rendered 16 resources. Temporary Helm binary removed to return disk space.
- Pending real deploy, metrics, alert delivery, rollback, CI rerun and demo. AWS excluded.
Updated CI and added deployment documentation and interview exercises. New workflow has not run. Helm lint does not establish runtime readiness.

## Storage recovery and runtime checks
- Switched to the hash-verified E: project copy. Docker Desktop moved the live disk to F: after offline backup verification. All 14 image IDs, 20 container IDs and four volume names matched before adding test resources.
- Main database and GETs recovered. Original cloudops-check test volume had an invalid PG_VERSION after disk exhaustion. Stopped and preserved it. Fresh cloudops-verify passed valid/invalid POST, GET and persistence across DB restart.
- kind v1.34 node Ready. Metrics Server reports usage. Argo CD installed with local demo image overrides. PostgreSQL initialization delay caused backend restarts. Added an init container to wait for database readiness.

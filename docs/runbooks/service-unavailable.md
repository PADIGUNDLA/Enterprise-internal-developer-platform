# Runbook: Service unavailable

1. Check `docker compose ps` or `kubectl get pods -n devopshub`.
2. Inspect logs with `docker compose logs <service>` or `kubectl logs`.
3. Verify `/health` and `/ready`.
4. Roll back with `helm rollback <release> <revision> -n devopshub` if a recent release caused the failure.
5. Record the opened and resolved timestamps in the incident API.

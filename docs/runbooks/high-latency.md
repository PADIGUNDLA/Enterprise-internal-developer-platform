# Runbook: High latency

1. Inspect request duration metrics in Grafana.
2. Correlate the trace in Jaeger using the returned `x-request-id`.
3. Check pod CPU/memory and resource limits.
4. Increase replicas or resources only after evidence supports the change.
5. Record findings and recovery actions in the incident record.

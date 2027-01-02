# Monitoring

A Grafana dashboard and alerts for Prometheus. [Monitoring](../../docs/operate/monitoring.md) explains how to set them up, what each alert means and what to do.

| File | What it is |
|---|---|
| [alerts.yaml](alerts.yaml) | The alerts, for `rule_files` of Prometheus, or as the `spec` of a `PrometheusRule` |
| [alerts.test.yaml](alerts.test.yaml) | Their tests. [CONTRIBUTING.md](../../CONTRIBUTING.md#checks-of-this-repository) has the command |
| [dashboard.json](dashboard.json) | The dashboard, to import in Grafana |

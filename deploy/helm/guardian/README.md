# Guardian on Kubernetes

This chart runs guardian-server and guardian-console. PostgreSQL, Redis and the secrets are yours: the chart needs their addresses and never creates or deletes them.

- [Guardian on Kubernetes](https://github.com/Prottay-Ray/guardian/blob/main/docs/operate/kubernetes.md) installs it step by step, and explains the settings and updates
- [values.yaml](values.yaml) has every setting with its default
- [Guardian in production](https://github.com/Prottay-Ray/guardian/blob/main/docs/operate/production.md) has everything that Guardian needs around it

`./deploy/helm/test.sh` installs the chart in a Kubernetes in Docker, and removes everything again.

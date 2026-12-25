# Security

## Reporting a vulnerability

Please report vulnerabilities privately, not in a public issue. Open the **Security** tab of the repository that it concerns and choose **Report a vulnerability**. If you are not sure which one that is, use this repository.

Describe what an attacker can do, the version, and the steps to reproduce it. Leave out real secrets and personal data.

We aim to answer within 5 working days. When the report is confirmed, we agree with you on a date to publish the fix and the advisory, and name you in it if you like.

## Supported versions

| Version | Security fixes |
|---|---|
| Newest minor version of the newest major version | Yes |
| Everything older | No, please update |

Guardian has not been released yet. Until 1.0.0, only the newest commit on `main` gets fixes.

## What to know about this repository

`compose.yaml` is for trying Guardian out on one computer. It creates random secrets, but it uses HTTP and shows the first password in its log. Do not use it for production.

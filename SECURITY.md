# Security Policy

## Supported Versions

ProblemAtlas is an open dataset pipeline. The following versions receive security updates:

| Version | Supported |
|---------|-----------|
| 0.2.x   | ✅ Yes    |
| < 0.2   | ❌ No     |

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

If you discover a security issue (e.g. a prompt injection in an agent that could leak API keys, an RCE in the pipeline, or a dependency with a known CVE), please report it privately:

1. Go to the **Security** tab on this repo
2. Click **Report a vulnerability**
3. Fill in the details

We aim to respond within **72 hours** and release a fix within **7 days** for critical issues.

## Scope

In scope:
- Pipeline code (`pipeline/`)
- Agent prompt injection vulnerabilities
- Dependency vulnerabilities in `pipeline/requirements.txt`
- CI/CD workflow vulnerabilities

Out of scope:
- The dataset itself (`data/`) — it is public domain JSON
- The static browse site (`site/`) — it has no backend or auth

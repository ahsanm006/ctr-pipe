# Releases

Each release is published to GHCR as `ghcr.io/ahsanm006/ctr-pipe`. Tags are labels and can be moved, so rollbacks use the digest.

| Tag | Digest | What changed |
|---|---|---|
| v1.0.0 | `sha256:21cb89d092b18edcabb2497be5b09fe602b1586d2a20d522825ab0632ed7e739` | First release: `/health` returns status and version |
| v1.1.0 | `sha256:e9d807f25a901300f1c3a32d30f2bbf9fe43787096cc4d8495ebe526dea233cd` | `/health` also returns the service name |

## Smoke test results

Both images were pulled by digest and run locally.

V1.0.0: 
'''
{"status": "ok", "version": "v1.0.0"}
'''

v1.1.0: 
'''
{"status": "ok", "service": "health-svc", "version": "v1.1.0"} 
'''

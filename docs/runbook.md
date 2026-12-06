# Release and rollback runbook

How I release, check and roll back the health service. Everything here runs locally with Docker. Image: `ghcr.io/ahsanm006/ctr-pipe`.

Digests for every release are recorded in [`releases.md`](releases.md).

## Before you start

The package is private, so pulling needs a login. Make a short-lived token with only the `read:packages` scope from Settings > Developer Settings > Personal Access Tokens > Tokens(classic) or Generate new token(classic) with an expiry date of 7 days, then:

```bash
read -rs GHCR_TOKEN
echo "$GHCR_TOKEN" | sudo docker login ghcr.io -u ahsanm006 --password-stdin
unset GHCR_TOKEN
```

When you're done, run `sudo docker logout ghcr.io` and delete the token on GitHub.

## Release

1. Open a pull request. Merge it once the `test` and `build` checks are green.
2. Pull the merged code and look at the log. The tag must go on the merge commit.
   ```bash
   git checkout main
   git pull
   git log --oneline -3
   ```
3. Tag it and push the tag. Pushing the tag is what starts the release workflow.
   ```bash
   git tag v1.1.0
   git push origin v1.1.0
   ```
4. Open the run in the Actions tab. Both `test` and `release` should be green.
5. Copy the `Digest: sha256:...` line from the run's Summary and add it to `releases.md`.

## Verify

Pull and run the image by digest, not by tag:

```bash
sudo docker pull ghcr.io/ahsanm006/ctr-pipe@sha256:e9d807f25a901300f1c3a32d30f2bbf9fe43787096cc4d8495ebe526dea233cd
sudo docker run -d --rm --name svc -p 127.0.0.1:8080:8080 ghcr.io/ahsanm006/ctr-pipe@sha256:e9d807f25a901300f1c3a32d30f2bbf9fe43787096cc4d8495ebe526dea233cd
curl -s http://127.0.0.1:8080/health
```

A healthy v1.1.0 answers:

```
{"status": "ok", "service": "health-svc", "version": "v1.1.0"}
```

## Roll back

Use this if the new release is unhealthy.

1. Find the digest of the last good release in `releases.md`. Copy it from the file.
2. Stop the bad release and start the old one on the same port:
   ```bash
   sudo docker stop svc
   sudo docker run -d --rm --name svc -p 127.0.0.1:8080:8080 ghcr.io/ahsanm006/ctr-pipe@sha256:21cb89d092b18edcabb2497be5b09fe602b1586d2a20d522825ab0632ed7e739
   ```
3. Check it:
   ```bash
   curl -s http://127.0.0.1:8080/health
   ```

After the rollback to v1.0.0, the same URL answers:

```
{"status": "ok", "version": "v1.0.0"}
```

The URL didn't change; only the release/version behind it. When you're done, run `sudo docker stop svc`.

## What goes wrong

I tried two bad digests on purpose. Neither started anything.

An extra character on the end of the digest is rejected straight away, before Docker contacts the registry:

```
docker: invalid reference format
```

A well-formed digest with one wrong character makes Docker look for it in the registry, which doesn't have it:

```
Unable to find image 'ghcr.io/ahsanm006/ctr-pipe@sha256:21cb89d0...ed7e736' locally
docker: Error response from daemon: failed to resolve reference "ghcr.io/ahsanm006/ctr-pipe@sha256:21cb89d0...ed7e736": not found
```

A wrong digest gives an error, never a different image. That's why the digest gets copied from `releases.md` and not typed during an incident.

## Why I roll back by digest

A tag like `v1.0.0` is a label. Anyone with push access can move it to a different image, so it might not mean the same thing tomorrow. A digest is a fingerprint of the image contents, so it always points at exactly one image. If I roll back to a digest, I know I'm getting the release I tested.

## Limits

- This is a local drill with one container, not a real rollout.
- The rollback is manual. Nothing watches the health check and rolls back by itself.

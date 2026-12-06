# Container Release Pipeline

![ci](https://github.com/ahsanm006/ctr-pipe/actions/workflows/ci.yml/badge.svg)

A tiny Python web service that gets tested, packaged into a Docker image, published as a versioned release, and rolled back locally when I want the old version back.

The service itself is deliberately boring. It has one useful endpoint, `/health`. The point of the project is everything around it: automatic tests on every pull request, a release that starts when I push a version tag, and a rollback that uses the image's digest instead of its tag.

I built it while learning DevOps. It's my third project, after a [Linux service lab](https://github.com/ahsanm006/linux-serviceopslab) and a DNS and TLS health monitor.

## What it does

- `GET /health` returns `{"status": "ok", "service": "health-svc", "version": "..."}` with a 200.
- Any other path returns 404.
- Pull requests run the tests, build the image, and smoke-test the container.
- Pushing a tag like `v1.1.0` runs the tests again, then builds the image and pushes it to GitHub's container registry (GHCR). The tag name is baked into the image, so `/health` says which release it is.
- Rolling back means running the previous release's digest instead.

## Run it locally

You need Python 3.12 and Docker.

Without Docker:

```bash
python3 app/server.py
curl -i http://127.0.0.1:8080/health
```

With Docker:

```bash
sudo docker build --build-arg APP_VERSION=dev -t health-svc:dev .
sudo docker run --rm -p 127.0.0.1:8080:8080 health-svc:dev
curl -i http://127.0.0.1:8080/health
```

The tests:

```bash
python3 -m unittest discover -s tests -v
```

### Settings

| Variable | Default | What it does |
|---|---|---|
| `APP_VERSION` | `dev` | The version `/health` reports. The Docker build sets it from the tag. |
| `APP_HOST` | `127.0.0.1` | Address to listen on. The Dockerfile sets `0.0.0.0` because inside a container, `127.0.0.1` would only be reachable from that container. |
| `APP_PORT` | `8080` | Port to listen on. |

The `-p 127.0.0.1:8080:8080` in the run command matters. It publishes the port on my laptop's loopback only, so other devices on the network can't reach it.

## The workflows

| Workflow | When it runs | What it does |
|---|---|---|
| [`ci.yml`](.github/workflows/ci.yml) | Pull requests, and pushes to `main` | Runs the tests. If they pass, builds the image, starts the container and curls `/health`. |
| [`release.yml`](.github/workflows/release.yml) | A tag that starts with `v` | Runs the tests, then builds and pushes the image to GHCR, and writes the digest to the run summary. |

Both start with read-only access to the repo. Only the `release` job in `release.yml` is given `packages: write`, because it's the only one that needs to publish.

I proved the checks catch mistakes. I changed one assertion on a throwaway branch and opened a pull request. The `test` check went red, and the `build` job was skipped because it depends on `test`. I then reverted the change and the checks went green again.

## Releases

Every release is recorded in [`docs/releases.md`](docs/releases.md):

| Tag | Digest |
|---|---|
| v1.0.0 | `sha256:21cb89d092b18edcabb2497be5b09fe602b1586d2a20d522825ab0632ed7e739` |
| v1.1.0 | `sha256:e9d807f25a901300f1c3a32d30f2bbf9fe43787096cc4d8495ebe526dea233cd` |

The image is `ghcr.io/ahsanm006/ctr-pipe`. **It's a private package**, so pulling it needs a login with a token that has the `read:packages` scope. See the [runbook](docs/runbook.md) for the exact commands.

## Rollback demo

Here's a real transcript from my laptop. Both versions ran behind the same address, `127.0.0.1:8080`, and the only thing that changed was which digest the container started from.

```
$ sudo docker run -d --rm --name svc -p 127.0.0.1:8080:8080 \
    ghcr.io/ahsanm006/ctr-pipe@sha256:e9d807f25a901300f1c3a32d30f2bbf9fe43787096cc4d8495ebe526dea233cd
9de6b8d8e899...

$ curl -s http://127.0.0.1:8080/health
{"status": "ok", "service": "health-svc", "version": "v1.1.0"}

$ sudo docker stop svc
svc

$ sudo docker run -d --rm --name svc -p 127.0.0.1:8080:8080 \
    ghcr.io/ahsanm006/ctr-pipe@sha256:21cb89d092b18edcabb2497be5b09fe602b1586d2a20d522825ab0632ed7e739
4abeffac7a87...

$ curl -s http://127.0.0.1:8080/health
{"status": "ok", "version": "v1.0.0"}
```

### Why a digest and not a tag

A tag like `v1.0.0` is a label, and anyone with push access can move it to a different image. A digest is a fingerprint of the image's contents, so it can only ever mean one image. If I roll back to a digest, I know I'm getting exactly the release I tested.

I also tried bad digests on purpose. An extra character on the end gave `invalid reference format`. A valid-looking digest with one wrong character gave `not found` from the registry. Neither started a container, and neither ran a different image by accident. That's why the digest gets copied from [`docs/releases.md`](docs/releases.md) and not typed from memory.

## Screenshots

A pull request where a deliberately broken test turned the check red:

![Failing check on a pull request](docs/failtest1.png)

After I reverted the change, the same pull request went green:

![Checks passing after the revert](docs/failtest2pass.png) 

A release run showing the published digest:

![Release run summary](docs/releasesmmry.png)

## Docs

- [`docs/runbook.md`](docs/runbook.md): how to release, verify and roll back
- [`docs/releases.md`](docs/releases.md): the digest of every release

## Limitations

- **This is a local drill, not a real rollout.** There's a short gap between stopping the old container and starting the old release. A production setup would avoid that.
- **The rollback is manual.** Nothing watches the health check and rolls back by itself.
- **The package is private,** so nobody else can pull the image without being given access.
- **The service is tiny on purpose.** It has no database or configuration beyond three environment variables.

## What's next

- [ ] A changelog
- [ ] A manual workflow input to test a candidate image before tagging it


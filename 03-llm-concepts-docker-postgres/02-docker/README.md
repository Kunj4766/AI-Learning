# Docker

> Read alongside: Docker "Getting Started" — https://docs.docker.com/get-started/

Docker packages your app + its dependencies + a runtime into an **image** that
runs identically anywhere. You'll containerize your capstone, so practice here first.

## Vocabulary

- **Image** — a read-only template (your app + Python + deps). Built from a `Dockerfile`.
- **Container** — a running instance of an image.
- **Dockerfile** — the recipe describing how to build the image.
- **docker-compose** — run multiple containers together (e.g. app + database) from one YAML file.
- **Multi-stage build** — use one stage to install/build, then copy only what's
  needed into a small final image (smaller, more secure images).

## Files

- [`app.py`](app.py) — a minimal FastAPI app to containerize.
- [`requirements.txt`](requirements.txt) — its dependencies.
- [`Dockerfile`](Dockerfile) — a **multi-stage** build for the app (commented line-by-line).
- [`docker-compose.yml`](docker-compose.yml) — run the app (and shows how you'd add a DB).
- [`.dockerignore`](.dockerignore) — keep junk out of the build context.

## Commands to practice

```powershell
# 1) Build an image named "llm-app" from the Dockerfile in this folder:
docker build -t llm-app .

# 2) Run it, mapping container port 8000 to your machine's 8000:
docker run --rm -p 8000:8000 llm-app
#    Open http://127.0.0.1:8000/healthz

# 3) Same thing via compose (also easy to extend with a database):
docker compose up --build
#    Stop with Ctrl+C, then:  docker compose down

# Handy inspection:
docker images          # list images
docker ps              # list running containers
docker logs <id>       # view a container's logs
```

## Why multi-stage?

The `Dockerfile` here installs dependencies in a "builder" stage, then copies the
installed packages into a slim final image. The final image doesn't carry build
tools, so it's smaller and has less attack surface.

## Practice

- Change the app to add a `/version` endpoint, rebuild, and confirm it updates.
- Add a `postgres` service in `docker-compose.yml` (there's a commented template).

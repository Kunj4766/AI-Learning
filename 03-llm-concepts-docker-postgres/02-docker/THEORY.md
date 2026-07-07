# Docker — Theory Deep Dive

## 1. The problem Docker solves

"It works on my machine" is the classic software failure. An app depends on a
specific Python version, system libraries, environment variables, and OS quirks.
Move it to another machine (a teammate's laptop, a server, the cloud) and it breaks.

**Docker** packages your application *together with everything it needs to run* into
a single, portable unit called an **image**. That image runs **identically**
anywhere Docker is installed — your laptop, a CI server, or production. Consistency
across environments is the core value.

## 2. Containers vs. virtual machines

Both isolate software, but very differently:

- **Virtual machine (VM)** — virtualizes an entire computer, including a full guest
  **operating system**. Heavy: gigabytes, slow to boot (minutes).
- **Container** — shares the **host's OS kernel** and isolates only the application
  and its dependencies. Light: megabytes, starts in seconds.

A container is *not* a mini-VM. It's an isolated **process** on the host, made to
believe it has its own filesystem, network, and process space. This lightness is why
you can run many containers on one machine and spin them up instantly.

## 3. The three core concepts

### Image
A read-only **template** — a snapshot of a filesystem containing your app, its
dependencies, and a runtime. Built from a `Dockerfile`. Images are **layered**: each
build instruction adds a layer, and layers are cached and shared. Think of an image
as a "class."

### Container
A **running instance** of an image. Think of a container as an "object" created from
the image "class." You can run many containers from one image. Containers are
**ephemeral** — when one stops, changes to its filesystem are lost (unless you use
volumes, §7).

### Registry
A place to store and share images (e.g. Docker Hub). `docker pull` downloads an
image; `docker push` uploads yours. The `pgvector/pgvector` and `python:3.11-slim`
images you use come from a registry.

Relationship: **Dockerfile → (build) → Image → (run) → Container.**

## 4. The Dockerfile: your build recipe

A `Dockerfile` is a text file of instructions Docker executes top-to-bottom to build
an image. Key instructions:

| Instruction | Meaning |
| --- | --- |
| `FROM` | The base image to start from (e.g. `python:3.11-slim`). |
| `WORKDIR` | Set the working directory inside the image. |
| `COPY` | Copy files from your machine into the image. |
| `RUN` | Execute a command at **build time** (e.g. install dependencies). |
| `ENV` | Set an environment variable. |
| `EXPOSE` | Document which port the app listens on. |
| `USER` | Switch to a non-root user (security). |
| `CMD` | The default command to run when a **container starts**. |

**Build time vs. run time** is a crucial distinction: `RUN` happens once while
*building* the image; `CMD` happens each time you *start* a container.

## 5. Layer caching — why instruction order matters

Each instruction creates a cached layer. On rebuild, Docker reuses cached layers up
to the first thing that changed, then rebuilds everything after. This is why the
idiomatic pattern is:

```dockerfile
COPY requirements.txt .        # changes rarely
RUN pip install -r requirements.txt   # expensive — cache this!
COPY . .                       # your code changes often
```

Copying dependencies *before* your source code means editing a `.py` file doesn't
trigger a full reinstall of all packages. Ordering instructions from
least-frequently-changed to most-frequently-changed maximizes cache hits and makes
builds fast.

## 6. Multi-stage builds — smaller, safer images

A **multi-stage build** uses multiple `FROM` stages in one Dockerfile:

1. A **builder** stage installs dependencies and compiles anything needed (it can
   carry build tools, compilers, dev headers).
2. A **final** stage starts fresh from a slim base and **copies only the finished
   artifacts** (e.g. the installed virtual environment) from the builder.

Benefits:
- **Smaller final image** — build tools and caches are left behind in the builder.
- **More secure** — fewer packages = smaller attack surface.
- **Faster deploys** — smaller images push/pull quicker.

This is the pattern used in both the Docker practice folder and the capstone.

## 7. Data persistence: volumes

Containers are ephemeral — stop one and its filesystem changes vanish. **Volumes**
provide persistent storage that lives outside the container's lifecycle. Essential
for databases: your Postgres container's data survives restarts because it's stored
in a volume, not inside the container.

## 8. Networking and ports

Containers have isolated networks. To reach a service inside a container from your
machine, you **publish a port**:

```
docker run -p 8000:8000 my-app
#            host:container
```

This maps host port 8000 to the container's port 8000, so `http://localhost:8000`
reaches the app. Containers in the same Docker network can also talk to each other
by name (used in compose, §9).

## 9. docker-compose: multiple containers together

Real apps are several services (API + database + cache). **docker-compose** defines
them in one `docker-compose.yml` and runs them together with a single command
(`docker compose up`). It handles building, networking (services reach each other by
name), environment variables, dependencies, and volumes. It's the easy way to run,
e.g., your FastAPI app alongside a Postgres/pgvector container.

## 10. `.dockerignore`

The "build context" is everything Docker sends to the daemon when building. A
`.dockerignore` (like `.gitignore`) excludes junk — `.venv/`, `.git/`, `__pycache__/`,
`.env` — making builds faster and preventing secrets or bloat from leaking into the
image.

## 11. Why this matters for AI engineering

- Your LLM service must run identically in dev and production — Docker guarantees it.
- Cloud platforms (AWS, GCP, Azure, Kubernetes) deploy **containers** as the standard
  unit.
- Reproducible environments avoid dependency hell across a team.
- The capstone is containerized, so you ship it the way real services ship.

## 12. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Treating a container like a VM | It's an isolated process sharing the host kernel, not a full OS. |
| Copying code before installing deps | Breaks layer caching; deps reinstall on every code change. |
| Running as root inside the image | Use a non-root `USER` for security. |
| Expecting data to persist in a container | Use **volumes**; container filesystems are ephemeral. |
| Baking secrets into the image | Pass them at runtime (`--env-file`/compose), never `COPY` a `.env`. |
| Huge images from a single stage | Use multi-stage builds to leave build tools behind. |

## 13. How to practice the theory

1. Build the practice image, then rebuild after editing only `app.py` — watch the
   dependency layer stay cached.
2. Run the container with `-p 8000:8000` and hit `/healthz` to see port publishing.
3. Compare the final image size of the multi-stage build to a naive single-stage one
   (`docker images`).

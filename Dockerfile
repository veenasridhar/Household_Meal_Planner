# Build an image with the Python 3.12 image
FROM python:3.12-slim

# Copy the UV binary from the official image
COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /uvx /bin/

# Set the working directory inside the container.
WORKDIR /app

# Env Variables for UV optimizations
# Sets an environment variable to enable Python bytecode compilation (creates .pyc files). This can speed up application startup times by avoiding re-compiling Python files each time the container starts.
ENV UV_COMPILE_BYTECODE=1
# Configures the uv tool to copy files into the container instead of creating symbolic links (symlinks). This is useful when using mounted volumes, preventing potential issues in production due to symlinks.
ENV UV_LINK_MODE=copy
# Tells uv not to automatically download Python installations and use the already installed Python interpreter.
ENV UV_PYTHON_DOWNLOADS=0

# Install PostgreSQL development dependencies. This is not Postgres iteself but system dependencies to install and run psycopg2
# This can be avaoided if we use psycopg[binary] in the requirements instead of psycopg2. The binary distribution provides precompiled components, so you generally don't need GCC or PostgreSQL development headers to install it.
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements from local machine's TOML file and UV lock file to the container's root directory
COPY pyproject.toml uv.lock ./
# Installs all required dependencies --locked makes sure the toml and lock file are synced else the installation fails,
# --no-install-project makes sure the project files are not installed and --no-dev makes sure that dev dependencies(eg. pytest, ruff, pre-commit, httpx(used for API testing)) are not installed.
RUN uv sync --locked --no-install-project --no-dev

#Alternatively can install dependencies using Buildkits
# Install the project's dependencies using the lockfile and settings
# RUN --mount=type=cache,target=/root/.cache/uv \
#     --mount=type=bind,source=uv.lock,target=uv.lock \
#     --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
#     uv sync --frozen --no-install-project --no-dev

# Copy the application code 
COPY . ./
# Install the project code. First always copy and install dependencies before project files. Because any changes in app code doesnot reinstall the dependencies.
RUN uv sync --locked --no-dev

# Adds the .venv directory which contains the virtual environment's sexecutables to the PATH environment variable.
# This ensures the container will use the right Python interpreter and dependencies. There should be no spaces and it is very important.
ENV PATH="/app/.venv/bin:$PATH"

# Applictaion listens on port 8080 inside the container.
EXPOSE 8080

# This runs the application
CMD ["fastapi", "run", "backend/main.py", "--host",  "0.0.0.0", "--port", "8080"]

FROM python:3.14-slim AS builder

ENV PATH="/venv/bin:$PATH" \
    VIRTUAL_ENV="/venv" \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=0 \
    UV_PROJECT_ENVIRONMENT=/venv

COPY --from=ghcr.io/astral-sh/uv:0.8.13 /uv /uvx /usr/local/bin/

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
        libpq-dev \
        build-essential \
        libssl-dev \
        pkg-config \
        cmake \
        wget \
        unzip \
        pybind11-dev \
    && rm -rf /var/lib/apt/lists/*

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

COPY . /app

WORKDIR /app/infra/utils/embedder_cpp/src
RUN wget https://download.pytorch.org/libtorch/cpu/libtorch-shared-with-deps-2.9.1%2Bcpu.zip \
    && unzip libtorch-shared-with-deps-2.9.1+cpu.zip -d ./ \
    && rm libtorch-shared-with-deps-2.9.1+cpu.zip

RUN mkdir -p build && cd build && \
    cmake .. \
      -DCMAKE_BUILD_TYPE=Release \
      -DPython_EXECUTABLE=/venv/bin/python \
      -DTorch_DIR=/app/infra/utils/embedder_cpp/libtorch/share/cmake/Torch && \
    make -j$(nproc) && \
    cp *.so /app/infra/utils/embedder_cpp/

WORKDIR /app
RUN --mount=type=cache,target=/root/.cache/uv \
    uv build --wheel && \
    uv pip install --no-deps dist/*.whl

FROM python:3.14-slim

WORKDIR /app

RUN groupadd --gid 1000 appuser \
 && useradd --uid 1000 --gid appuser --shell /usr/sbin/nologin --create-home appuser

COPY --from=builder /venv /venv

ENV PATH=/venv/bin:/home/appuser/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY --chown=appuser:appuser . .

COPY --from=builder \
  /app/infra/utils/embedder_cpp/embedder_cpp.cpython-314-*.so \
  /app/infra/utils/embedder_cpp/

USER appuser
# === Stage 1: builder ===

# Базовый образ Python 3.14 slim для сборки
FROM python:3.14-slim AS builder

# Настройка виртуального окружения и параметров UV
ENV PATH="/venv/bin:$PATH" \
    VIRTUAL_ENV="/venv" \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=0 \
    UV_PROJECT_ENVIRONMENT=/venv

# Копируем uv и uvx из внешнего образа
COPY --from=ghcr.io/astral-sh/uv:0.8.13 /uv /uvx /usr/local/bin/

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости для сборки C++ и Python пакетов
# Удаляем кэш apt для уменьшения размера образа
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

# Синхронизируем зависимости Python через UV с кэшированием
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

# Копируем весь исходный код проекта в контейнер
COPY . /app

# Переходим в директорию C++ биндера
WORKDIR /app/infra/utils/embedder_cpp/src

# Скачиваем LibTorch для CPU, распаковываем и удаляем архив
RUN wget https://download.pytorch.org/libtorch/cpu/libtorch-shared-with-deps-2.9.1%2Bcpu.zip && \
    unzip libtorch-shared-with-deps-2.9.1+cpu.zip -d ./ && \
    rm libtorch-shared-with-deps-2.9.1+cpu.zip

# Создаем директорию build, собираем C++ биндинг с помощью CMake и копируем .so файлы
RUN mkdir -p build && cd build && \
    cmake .. \
      -DCMAKE_BUILD_TYPE=Release \
      -DPython_EXECUTABLE=/venv/bin/python \
      -DTorch_DIR=/app/infra/utils/embedder_cpp/libtorch/share/cmake/Torch && \
    make -j$(nproc) && \
    cp *.so /app/infra/utils/embedder_cpp/

# Возвращаемся в корень проекта
WORKDIR /app

# Собираем wheel пакет проекта и устанавливаем его в виртуальное окружение
RUN --mount=type=cache,target=/root/.cache/uv \
    uv build --wheel && \
    uv pip install --no-deps dist/*.whl

# === Stage 2: runtime ===

# Базовый легковесный Python образ для продакшн-контейнера
FROM python:3.14-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Создаем пользователя без shell для безопасного запуска приложения
RUN groupadd --gid 1000 appuser && \
    useradd --uid 1000 --gid appuser --shell /usr/sbin/nologin --create-home appuser

# Копируем виртуальное окружение из билд-стейджа
COPY --from=builder /venv /venv

# Настройка окружения Python: путь к виртуальному окружению, отключение буферизации и создания pyc файлов
ENV PATH=/venv/bin:/home/appuser/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Копируем исходники приложения с установкой владельца
COPY --chown=appuser:appuser . .

# Копируем скомпилированный C++ биндинг из билд-стейджа
COPY --from=builder \
  /app/infra/utils/embedder_cpp/embedder_cpp.cpython-314-*.so \
  /app/infra/utils/embedder_cpp/

# Переключаемся на неправавого пользователя для безопасности
USER appuser
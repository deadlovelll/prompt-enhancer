# ---- Stage: builder ----
# Собираем виртуальное окружение и собирает wheel нашего приложения.
FROM python:3.13.5-slim AS builder

# Настраиваем виртуальное окружение и переменные, ожидаемые утилитой `uv`.
ENV PATH="/venv/bin:$PATH" \
    VIRTUAL_ENV="/venv" \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=0 \
    UV_PROJECT_ENVIRONMENT=/venv

# Копируем бинарники утилиты `uv` из публичного образа (ghcr).
COPY --from=ghcr.io/astral-sh/uv:0.8.13 /uv /uvx /usr/local/bin/

# Работаем в /app
WORKDIR /app

# Синхронизация зависимостей с помощью `uv`.
# Используем BuildKit mounts:
# - cache для ускорения повторных сборок (корень кэша /root/.cache/uv)
# - bind mount для локальных файлов uv.lock и pyproject.toml, чтобы uv мог их прочитать
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

# Копируем весь исходник в образ (понадобится для сборки wheel).
COPY . /app

# Собираем wheel и устанавливаем его в виртуальное окружение `/venv`.
# Используем cache для ускорения сборки.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv build --wheel && \
    uv pip install --no-deps dist/*.whl

# ---- Stage: runtime ----
# Минимальный runtime-образ: тот же slim, но без инструментов сборки.
FROM python:3.13.5-slim

WORKDIR /app

# Создаём непривилегированного пользователя appuser (uid/gid = 1000).
RUN groupadd --gid 1000 appuser \
 && useradd --uid 1000 --gid appuser --shell /usr/sbin/nologin --create-home appuser

# Копируем готовое виртуальное окружение из builder в runtime.
# Это экономит время запуска и позволяет не устанавливать зависимости в runtime.
COPY --from=builder /venv /venv

# Настраиваем PATH так, чтобы при запуске использовался наш /venv/bin.
ENV PATH=/venv/bin:/home/appuser/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Копируем весь код приложения в образ и меняем владельца на appuser.
# Это позволит appuser иметь доступ к файлам приложения.
COPY --chown=appuser:appuser . .

# Переключаемся на неправа пользователя (без shell) — контейнер будет работать от appuser.
USER appuser
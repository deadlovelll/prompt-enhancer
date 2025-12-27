# Используем официальный образ Python 3.14 на slim версии как базовый для сборки
FROM python:3.14-slim AS builder

# Настройка переменных окружения для uv (Astral-Sh UV) и виртуального окружения
# Добавляем виртуальное окружение в PATH
ENV PATH="/venv/bin:$PATH" \   
    # Путь к виртуальному окружению       
    VIRTUAL_ENV="/venv" \  
    # Режим копирования для uv          
    UV_LINK_MODE=copy \     
    # Компилируем байткод Python        
    UV_COMPILE_BYTECODE=1 \    
    # Отключаем скачивание Python через uv      
    UV_PYTHON_DOWNLOADS=0 \     
    # Указываем uv использовать виртуальное окружение     
    UV_PROJECT_ENVIRONMENT=/venv     

# Копируем утилиты uv из prebuilt образа
COPY --from=ghcr.io/astral-sh/uv:0.8.13 /uv /uvx /usr/local/bin/

# Устанавливаем рабочую директорию
WORKDIR /app

# Установка необходимых системных пакетов и библиотек для сборки
RUN apt-get update && apt-get install -y --no-install-recommends \
        # Библиотеки для работы с PostgreSQL
        libpq-dev \    
        # GCC, make и другие инструменты для сборки        
        build-essential \ 
        # SSL библиотеки     
        libssl-dev \   
        # Утилита pkg-config для поиска библиотек        
        pkg-config \   
        # CMake для сборки C++ проектов        
        cmake \    
        # wget для загрузки файлов            
        wget \      
        # unzip для распаковки архива libtorch           
        unzip \        
        # dev headers для pybind11 (C++/Python bindings)       
        pybind11-dev \     
    # Чистим кеш apt для уменьшения размера образа   
    && rm -rf /var/lib/apt/lists/*   

# Установка зависимостей проекта через uv с использованием кэширования и блокировки
# Кэш uv для ускорения повторной сборки
RUN --mount=type=cache,target=/root/.cache/uv \   
    # Блокировка версий зависимостей
    --mount=type=bind,source=uv.lock,target=uv.lock \ 
    # pyproject.toml для зависимостей
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \ 
    # Синхронизируем зависимости без установки проекта
    uv sync --locked --no-install-project        

# Копируем весь код проекта внутрь контейнера
COPY . /app

# Сборка C++ части (LibTorch Embedder)
WORKDIR /app/infra/utils/embedder_cpp/src

# Загружаем LibTorch (CPU) и распаковываем
RUN wget https://download.pytorch.org/libtorch/cpu/libtorch-shared-with-deps-2.9.1%2Bcpu.zip \
    && unzip libtorch-shared-with-deps-2.9.1+cpu.zip -d ./ \
    && rm libtorch-shared-with-deps-2.9.1+cpu.zip

# Создаем build директорию, собираем C++ биндинг и копируем .so в исходники
RUN mkdir -p build && cd build && \
    cmake .. \
      # Режим Release для оптимизированной сборки
      -DCMAKE_BUILD_TYPE=Release \      
      # Указываем Python из виртуального окружения               
      -DPython_EXECUTABLE=/venv/bin/python \            
      -DTorch_DIR=/app/infra/utils/embedder_cpp/libtorch/share/cmake/Torch && \
    # Параллельная сборка по количеству CPU
    make -j$(nproc) \         
    # Копируем собранный shared object                         
    cp *.so /app/infra/utils/embedder_cpp/            

# Возвращаемся в корень приложения
WORKDIR /app

# Собираем wheel и устанавливаем проект через uv
RUN --mount=type=cache,target=/root/.cache/uv \
    # Собираем wheel пакет
    uv build --wheel \               
    # Устанавливаем wheel без зависимостей (они уже установлены)
    && uv pip install --no-deps dist/*.whl 

# Второй этап: финальный образ
FROM python:3.14-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Создаем непривилегированного пользователя для безопасности
RUN groupadd --gid 1000 appuser \
 && useradd --uid 1000 --gid appuser --shell /usr/sbin/nologin --create-home appuser

# Копируем виртуальное окружение из builder-а
COPY --from=builder /venv /venv

# Настройка переменных окружения
# Отключаем буферизацию stdout/stderr
# И не генериуем pyc файлы
ENV PATH=/venv/bin:/home/appuser/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \           
    PYTHONDONTWRITEBYTECODE=1   

# Копируем весь исходный код и даем права пользователю
COPY --chown=appuser:appuser . .

# Копируем C++ биндинг
COPY --from=builder \
  /app/infra/utils/embedder_cpp/embedder_cpp.cpython-314-*.so \
  /app/infra/utils/embedder_cpp/

# Переключаемся на непривилегированного пользователя
USER appuser
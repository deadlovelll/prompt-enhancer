{
  description = "s300-dispatcher";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:

    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
        python = pkgs.python313;
      in
      {
        devShell = pkgs.mkShell {
          buildInputs = [
            python
            pkgs.curl
            pkgs.git
          ];

          shellHook = ''
            echo "Setting up Python ${python.version} environment"

            # Переходим в директорию с приложением
            cd app/

            # Установка uv, если нет в PATH
            if ! command -v uv &>/dev/null; then
              echo "Installing uv..."
              curl -LsSf https://astral.sh/uv/install.sh | sh
            fi

            # Создаём виртуальное окружение .venv, если его нет
            if [ ! -d .venv ]; then
              echo "Creating virtual environment..."
              uv venv .venv
            fi

            # Экспорт переменных для uv и Python
            export VIRTUAL_ENV=$(pwd)/.venv
            export PATH=$VIRTUAL_ENV/bin:$PATH
            export UV_PROJECT_ENVIRONMENT=$VIRTUAL_ENV
            export UV_LINK_MODE=copy
            export UV_COMPILE_BYTECODE=1
            export UV_PYTHON_DOWNLOADS=0

            # Синхронизация зависимостей через uv
            if [ -f uv.lock ] || [ -f pyproject.toml ]; then
              echo "Running uv sync..."
              uv sync --locked --no-install-project
            fi

            # Сборка wheel и установка в venv
            if [ -d dist ] || [ -f pyproject.toml ]; then
              echo "Building wheel and installing..."
              uv build --wheel
              uv pip install --no-deps dist/*.whl
            fi

            # Активация venv
            if [ -f .venv/bin/activate ]; then
              source .venv/bin/activate
            fi

            echo "Dev environment ready"
          '';
        };
      }
    );
}
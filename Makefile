IMAGE ?= mini-shell:v2
RUN = uv run --locked
PYTHON ?= python3
.PHONY: package wheel sdist install-user update uninstall install-system update-system uninstall-system upgrade-deps smoke
.PHONY: help install run typecheck build test lint format coverage check docker-build docker-test docker-run

help:
	@echo Project: install run check typecheck test lint format coverage upgrade-deps
	@echo Package: build package wheel sdist smoke
	@echo User: install-user update uninstall
	@echo Shared: install-system update-system uninstall-system - set PYTHON to shared venv interpreter
	@echo Container: docker-build docker-test docker-run
install:
	uv sync --locked
run:
	@$(RUN) mini-shell
typecheck:
	$(RUN) mypy src
build:
	uv build
package: build
wheel:
	uv build --wheel
sdist:
	uv build --sdist
smoke: build
	$(RUN) python scripts/check_wheel.py
install-user:
	uv tool install .
update:
	uv tool install --reinstall .
uninstall:
	uv tool uninstall mini-shell
upgrade-deps:
	uv lock --upgrade
	uv sync --locked
install-system update-system:
	"$(PYTHON)" -m pip install --upgrade .
uninstall-system:
	"$(PYTHON)" -m pip uninstall -y mini-shell
test:
	$(RUN) pytest -q
lint:
	$(RUN) ruff check src tests scripts
	$(RUN) ruff format --check src tests scripts
format:
	$(RUN) ruff format src tests scripts
coverage:
	$(RUN) pytest -q --cov=mini_shell --cov-report=term-missing
check: typecheck build test lint
docker-build:
	docker build -t $(IMAGE) .
docker-test:
	docker build --target test -t $(IMAGE)-test .
	docker run --rm $(IMAGE)-test
docker-run: docker-build
	docker run --rm -it $(IMAGE)

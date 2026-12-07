.DEFAULT_GOAL := help
PY := uv run

.PHONY: help install lint format format-check types test test-cov magic check clean

help: ## Mostra os comandos disponíveis
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install: ## Sincroniza o ambiente e instala os hooks de pre-commit
	uv sync
	$(PY) pre-commit install

lint: ## Analisa estilo e possíveis bugs
	$(PY) ruff check .

format: ## Formata o código
	$(PY) ruff format .
	$(PY) ruff check --fix .

format-check: ## Confere formatação sem alterar arquivos
	$(PY) ruff format --check .

types: ## Checagem estática de tipos
	$(PY) mypy src

test: ## Executa os testes unitários
	$(PY) pytest

test-cov: ## Executa os testes com relatório de cobertura
	$(PY) pytest --cov --cov-report=term-missing --cov-report=json:coverage.json
	$(PY) python -m tools.check_critical_coverage coverage.json

magic: ## Verifica números mágicos no código e nos testes
	$(PY) -m tools.magic_numbers src tests tools scripts

check: lint format-check types magic test ## Executa gates sem alterar arquivos

clean: ## Remove caches locais
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage

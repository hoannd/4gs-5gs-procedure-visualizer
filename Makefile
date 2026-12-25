# One entry for the commands of PSIM (IMP-PSIM-001, table 12).
# People, the CI and Claude Code use the same targets.
SHELL := bash
.SHELLFLAGS := -euo pipefail -c
.DEFAULT_GOAL := help
MAKEFLAGS += --no-print-directory

UV_RUN := uv run --locked
SHELL_SCRIPTS := $(wildcard .claude/hooks/*.sh tools/*/*.sh)

.PHONY: help
help: ## Show the commands
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) \
	  | awk -F ':.*## ' '{printf "  %-16s %s\n", $$1, $$2}'

.PHONY: setup
setup: ## Install the locked packages and the Git hooks
	uv sync --locked
	$(UV_RUN) pre-commit install --hook-type pre-commit --hook-type pre-push

.PHONY: check
check: format-check lint types imports test-unit test-tools ## Run all quick checks, no Docker needed

.PHONY: format
format: ## Format the Python code
	$(UV_RUN) ruff format
	$(UV_RUN) ruff check --fix

.PHONY: format-check
format-check:
	uv lock --check
	$(UV_RUN) ruff format --check

.PHONY: lint
lint:
	$(UV_RUN) ruff check
	$(UV_RUN) shellcheck --external-sources $(SHELL_SCRIPTS)
	$(UV_RUN) python tools/naming/check_core_vocabulary.py packages/psim_core

.PHONY: types
types:
	$(UV_RUN) mypy

.PHONY: imports
imports:
	$(UV_RUN) lint-imports

.PHONY: test-unit
test-unit:
	$(UV_RUN) pytest -m "not integration and not e2e and not bench"

.PHONY: test-tools
test-tools:
	$(UV_RUN) pytest tools

.PHONY: test-database
test-database: ## Test the migrations, the catalog and the job queue, needs Docker
	tools/database/run_database_tests.sh

.PHONY: schemas
schemas: ## Write the JSON Schema files from the domain model
	$(UV_RUN) python tools/schemas/export_schemas.py schemas

.PHONY: scan-deps
scan-deps: ## Look for known faults in the locked packages
	uv sync --quiet --locked
	uv export --quiet --locked --no-emit-workspace --output-file .venv/audit.txt
	$(UV_RUN) pip-audit --require-hashes --disable-pip --requirement .venv/audit.txt

.PHONY: scan-sast
scan-sast: ## Run only the security rules on the Python code
	$(UV_RUN) ruff check --select S

# Each of these commands arrives with its work package. Until then it fails,
# so that nobody takes a missing check for a passed check.
PENDING := doctor=R0-02 image-wireshark=R0-02 field-check=R0-03 \
  test-component=R0-08 test-golden=R0-09 spec-check=R0-10a \
  content-build=R0-10a images=R0-16 up=R0-16 down=R0-16 e2e=R0-16 \
  bundle=R0-15
PENDING_TARGETS := $(foreach item,$(PENDING),$(firstword $(subst =, ,$(item))))

.PHONY: $(PENDING_TARGETS)
$(PENDING_TARGETS):
	@echo "make $@: not available yet, it arrives with $(patsubst $@=%,%,$(filter $@=%,$(PENDING)))" >&2
	@exit 1

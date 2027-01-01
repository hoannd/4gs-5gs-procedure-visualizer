# One entry for the commands of PSIM (IMP-PSIM-001, table 12).
# People, the CI and Claude Code use the same targets.
SHELL := bash
.SHELLFLAGS := -euo pipefail -c
.DEFAULT_GOAL := help
MAKEFLAGS += --no-print-directory

UV_RUN := uv run --locked
VERSIONS := deploy/versions.env
include $(VERSIONS)
RUNTIME_WIRESHARK_IMAGE := \
  ghcr.io/hoannd/psim/base/runtime-wireshark:$(RUNTIME_WIRESHARK_TAG)
# This image stays on the machine that builds it, so it has a local name.
WORKER_DEV_IMAGE := psim/worker-dev:local
NEXT_WIRESHARK_IMAGE := psim/wireshark-next:local
SHELL_SCRIPTS := $(wildcard .claude/hooks/*.sh tools/*/*.sh \
  lab/*.sh lab/*/*.sh lab/images/*/*.sh deploy/*/*.sh deploy/images/*/*.sh)

.PHONY: help
help: ## Show the commands
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) \
	  | awk -F ':.*## ' '{printf "  %-16s %s\n", $$1, $$2}'

.PHONY: setup
setup: web-setup ## Install the locked packages and the Git hooks
	uv sync --locked
	$(UV_RUN) pre-commit install --hook-type pre-commit --hook-type pre-push

.PHONY: check
check: format-check lint types imports test-unit test-tools web-check ## Run all quick checks, no Docker needed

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
	$(UV_RUN) python tools/privacy/check_log_calls.py packages apps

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
	tools/database/run_with_database.sh $(UV_RUN) pytest \
	  packages/psim_adapters/test/database packages/psim_cli/test/database \
	  apps/worker/test/database

# The tests see the tshark of the image and the PostgreSQL of the script.
.PHONY: test-component
test-component: ## Test the adapters of Wireshark in the image of the worker
	PSIM_WORKER_IMAGE=$(WORKER_DEV_IMAGE) \
	  tools/database/run_with_database.sh tools/worker/run_in_worker.sh \
	  python3 -m pytest -p no:cacheprovider \
	  packages/psim_adapters/test/worker packages/psim_cli/test/worker

# ARGS="--update" writes expected/ in place of the comparison. Do it only on
# a branch test/PSIM-<n>-update-golden-<name>, and let the Owner read it.
# The processes share one build of content/, and each trace has one process.
GOLDEN_PROCESSES ?= 4
.PHONY: test-golden
test-golden: ## Compare the pipeline with the results of the golden traces
	PSIM_WORKER_IMAGE=$(WORKER_DEV_IMAGE) \
	  tools/database/run_with_database.sh tools/worker/run_in_worker.sh \
	  python3 -m pytest -p no:cacheprovider \
	  --numprocesses $(GOLDEN_PROCESSES) --dist loadgroup \
	  packages/psim_cli/test/golden $(ARGS)

.PHONY: schemas
schemas: ## Write the JSON Schema files from the domain model
	$(UV_RUN) python tools/schemas/export_schemas.py schemas
	$(UV_RUN) python tools/schemas/export_openapi.py apps/api/openapi.json

# CONTENT=test/content/example builds the example of the SAD, D.1.8.
# A build of files without a commit has the suffix -dirty, and a new one
# replaces it. The example has its own data directory, because two contents
# of one commit cannot share a build.
CONTENT := content
PSIM_DATA_DIR ?= $(if $(filter content,$(CONTENT)),.data,.data/example)
.PHONY: content-build
content-build: ## Check and build the content, option CONTENT=<directory>
	rev=$$(git rev-parse --short=12 HEAD); \
	if [[ -n $$(git status --porcelain -- $(CONTENT)) ]]; then \
	  rev=$$rev-dirty; \
	  rm -rf "$(PSIM_DATA_DIR)/publish/scenario/$$rev" \
	    "$(PSIM_DATA_DIR)/publish/spec/$$rev"; \
	fi; \
	for part in scenario spec; do \
	  $(UV_RUN) psim $$part build --content-dir $(CONTENT) \
	    --data-dir "$(PSIM_DATA_DIR)" --content-rev "$$rev"; \
	done

# The web application with the example 4g/3a. `make lab-evidence` makes the
# real content with real packs.
WEB := npm --prefix apps/web
WEB_CONTENT := test/content/example
WEB_DATA_DIR := .data/example
WEB_SITE := $(WEB_DATA_DIR)/site
# The commands get the same name of the build as `content-build`.
WEB_REV = $$(git rev-parse --short=12 HEAD)$$( \
  [[ -z $$(git status --porcelain -- $(WEB_CONTENT)) ]] || echo -dirty)
BUILD_SITE = $(UV_RUN) python tools/web/build_static_site.py \
  --publish-dir $(WEB_DATA_DIR)/publish --content-rev "$(WEB_REV)" \
  --site-dir $(WEB_SITE)

# The lab traces with the content of this commit, S1 to S9. The option
# APPROVED_BY=<name> names the person who looked at the bindings. The database
# is new in each run, so the target needs a new directory too.
# To see the result:
#   make web-preview WEB_CONTENT=content WEB_DATA_DIR=.data/lab
LAB_DATA_DIR := .data/lab
# Each variant that has a trace. Case 7 has no message in the core network, and
# nobody has a trace of 4g/11a yet (test/golden/COVERAGE.md).
LAB_TRACES := $(sort $(wildcard test/golden/lab/?g/*))
# The Viewer chooses between packs, so one variant has a second one.
LAB_SECOND_PACK := test/golden/long/4g/one-ue=4g/3a
# Its SBI is in TLS, and a response has its header and its body in two frames.
LAB_TLS := test/golden/long/5g/sbi-tls=5g/1a
APPROVED_BY ?=
LAB_PROCESSES ?= 4
.PHONY: lab-evidence
lab-evidence: ## Publish the packs of the lab traces, option APPROVED_BY=<name>
	@[[ -n "$(APPROVED_BY)" ]] \
	  || { echo "name the approver: APPROVED_BY=<name>" >&2; exit 1; }
	@[[ ! -e "$(LAB_DATA_DIR)" ]] \
	  || { echo "$(LAB_DATA_DIR) has an older run: delete it yourself," \
	    "or give LAB_DATA_DIR=<new directory>" >&2; exit 1; }
	$(MAKE) content-build CONTENT=content PSIM_DATA_DIR=$(LAB_DATA_DIR)
	PSIM_WORKER_IMAGE=$(WORKER_DEV_IMAGE) PSIM_IMAGE=$(WORKER_DEV_IMAGE) \
	  tools/database/run_with_database.sh bash -c \
	  'PSIM_DATABASE_URL="$$PSIM_TEST_DATABASE_URL" exec "$$@"' bash \
	  tools/worker/run_in_worker.sh \
	  python3 tools/evidence/publish_lab_evidence.py \
	  $(LAB_TRACES) $(LAB_SECOND_PACK) $(LAB_TLS) \
	  --processes $(LAB_PROCESSES) \
	  --data-dir $(LAB_DATA_DIR) --approved-by "$(APPROVED_BY)" \
	  --content-rev "$$(basename $(LAB_DATA_DIR)/publish/scenario/*)"
	$(MAKE) web-pointers WEB_CONTENT=content WEB_DATA_DIR=$(LAB_DATA_DIR)

# The labels say what each trace really has, and the report compares it with
# the stages S1 to S7 (SAD-PSIM-001, table G3-5). The results stay in
# .data/accuracy/, one directory for each run.
#   ARGS="--require detection"  fails when a target of the group is missed.
#   RESULTS=<directory>         compares results that exist, without Docker.
#   LARGE_MB=20                 measures one large trace with many UEs, made
#                               from the lab traces with confirmed labels.
RESULTS ?=
LARGE_MB ?=
ACCURACY := tools/evidence/measure_accuracy.py
.PHONY: accuracy
accuracy: ## Compare the pipeline with the labels of the traces, options RESULTS=<directory>, LARGE_MB=<number>
ifneq ($(RESULTS),)
	@$(UV_RUN) python $(ACCURACY) --results "$(RESULTS)" $(ARGS)
else
	mkdir -p .data/accuracy; \
	data_dir=$$(mktemp -d .data/accuracy/XXXXXX); \
	$(MAKE) content-build CONTENT=content PSIM_DATA_DIR="$$data_dir"; \
	$(if $(LARGE_MB),mkdir "$$data_dir/large"; \
	$(UV_RUN) python tools/large-trace/build_labelled_trace.py \
	  --golden test/golden --output "$$data_dir/large" \
	  --size-mb $(LARGE_MB);) \
	PSIM_WORKER_IMAGE=$(WORKER_DEV_IMAGE) PSIM_IMAGE=$(WORKER_DEV_IMAGE) \
	  tools/database/run_with_database.sh bash -c \
	  'PSIM_DATABASE_URL="$$PSIM_TEST_DATABASE_URL" exec "$$@"' bash \
	  tools/worker/run_in_worker.sh \
	  python3 $(ACCURACY) --data-dir "$$data_dir" \
	  $(if $(LARGE_MB),--trace "$$data_dir/large") \
	  --content-rev "$$(basename "$$data_dir"/publish/scenario/*)" $(ARGS)
endif

.PHONY: web-pointers
web-pointers:
	$(BUILD_SITE)

.PHONY: web-setup
web-setup: ## Install the locked JavaScript packages
	$(WEB) ci --ignore-scripts --no-fund

.PHONY: web-data
web-data:
	$(MAKE) content-build CONTENT=$(WEB_CONTENT) PSIM_DATA_DIR=$(WEB_DATA_DIR)
	$(MAKE) web-pointers

# The tests of the comparison read the real scenarios. Reading `content/` takes
# about 20 seconds, so a build has the name of its input and is used again.
WEB_CONTENT_DIR := .data/web-content
.PHONY: web-content
web-content:
	rev=$$(find content packages/psim_core packages/psim_cli -type f \
	    -not -name '*.pyc' -print0 \
	  | sort -z | xargs -0 sha256sum | sha256sum | cut -c1-12); \
	if [[ ! -f "$(WEB_CONTENT_DIR)/publish/scenario/$$rev/index.json" ]]; then \
	  $(UV_RUN) psim scenario build --content-dir content \
	    --data-dir "$(WEB_CONTENT_DIR)" --content-rev "$$rev"; \
	fi; \
	echo "$$rev" > "$(WEB_CONTENT_DIR)/content_rev"

.PHONY: web-types
web-types: ## Write the TypeScript types from `schemas/`
	$(WEB) run schema

.PHONY: web-check
web-check: ## Check, test and build the web application
	$(MAKE) --jobs=2 web-data web-content
	$(WEB) run schema:check
	$(WEB) run format:check
	$(WEB) run lint
	$(WEB) run types
	$(WEB) run test
	$(WEB) run build
	$(WEB) run size

.PHONY: web-site
web-site: ## Build the web application with the example 4g/3a
	$(MAKE) content-build CONTENT=$(WEB_CONTENT) PSIM_DATA_DIR=$(WEB_DATA_DIR)
	$(WEB) run build
	$(BUILD_SITE) --app-dir apps/web/dist

.PHONY: web-preview
web-preview: web-site ## Serve the built web application on port 4173
	$(WEB) run preview -- --outDir "$(CURDIR)/$(WEB_SITE)"

.PHONY: web-dev
web-dev: web-site ## Serve the source code on port 5173, with reload
	trap 'kill 0' EXIT; \
	$(WEB) run preview -- --outDir "$(CURDIR)/$(WEB_SITE)" & \
	$(WEB) run dev

PSIM_SPEC_DIR ?= $(HOME)/psim-specs
.PHONY: spec-check
spec-check: ## Compare the 3GPP files on this machine with sources.yaml
	$(UV_RUN) python tools/spec-check/check_spec_files.py \
	  --sources content/spec-catalog/sources.yaml \
	  --spec-dir "$(PSIM_SPEC_DIR)"

.PHONY: spec-asn1
spec-asn1: ## Write the ASN.1 modules from the 3GPP documents on this machine
	$(UV_RUN) python tools/spec-check/extract_asn1_modules.py \
	  --sources content/spec-catalog/sources.yaml \
	  --spec-dir "$(PSIM_SPEC_DIR)"

# The result is in Git, because the CI has no 3GPP files.
.PHONY: spec-generate
spec-generate: ## Write the generated Spec Entries from the 3GPP files on this machine
	PYTHONPATH=tools/spec-check $(UV_RUN) \
	  python tools/spec-catalog/generate_spec_entries.py \
	  --content-dir content --spec-dir "$(PSIM_SPEC_DIR)"

# The content of a commit never changes, so its directory can stay.
BASE ?= origin/main
.PHONY: spec-changes
spec-changes: ## Write what changed in the Spec Entries, option BASE=<commit>
	base="$(PSIM_DATA_DIR)/spec-base/$$(git rev-parse "$(BASE)")"; \
	mkdir -p "$$base"; \
	git archive "$(BASE)" content | tar -x -C "$$base"; \
	$(UV_RUN) psim spec changes --base-dir "$$base/content"

.PHONY: scan-deps
scan-deps: ## Look for known faults in the locked packages
	uv sync --quiet --locked
	uv export --quiet --locked --no-emit-workspace --output-file .venv/audit.txt
	$(UV_RUN) pip-audit --require-hashes --disable-pip --requirement .venv/audit.txt
	$(WEB) audit
	$(E2E) audit

.PHONY: scan-sast
scan-sast: ## Run only the security rules on the Python code
	$(UV_RUN) ruff check --select S

.PHONY: image-wireshark
image-wireshark: ## Build the image with the pinned Wireshark, about 5 minutes
	docker build --tag $(RUNTIME_WIRESHARK_IMAGE) \
	  --build-arg UBUNTU_IMAGE=$(UBUNTU_IMAGE) \
	  --build-arg WIRESHARK_URL=$(WIRESHARK_URL) \
	  --build-arg WIRESHARK_SHA256=$(WIRESHARK_SHA256) \
	  deploy/images/base/runtime-wireshark

.PHONY: image-worker-dev
image-worker-dev: ## Build the image where tshark and sharkd run
	docker image inspect $(RUNTIME_WIRESHARK_IMAGE) >/dev/null 2>&1 \
	  || $(MAKE) image-wireshark
	docker build --tag $(WORKER_DEV_IMAGE) --target dev \
	  --build-arg NODE_IMAGE=$(NODE_IMAGE) \
	  --build-arg RUNTIME_WIRESHARK_IMAGE=$(RUNTIME_WIRESHARK_IMAGE) \
	  --build-arg UV_IMAGE=$(UV_IMAGE) \
	  --build-arg PYTHON_URL=$(PYTHON_URL) \
	  --build-arg PYTHON_SHA256=$(PYTHON_SHA256) \
	  --build-arg WIRESHARK_SHA256=$(WIRESHARK_SHA256) \
	  deploy/images/psim-worker

# Images of the product. CA_BUNDLE=<file> is for a network whose proxy has its
# own certificate authority, and BUILD_FLAGS for other options of the build.
IMAGE_REGISTRY := ghcr.io/hoannd/psim
IMAGE_TAG ?= 0.0.0-dev
CA_BUNDLE ?=
BUILD_FLAGS ?=
BUILD_IMAGE = docker build $(BUILD_FLAGS) \
  $(if $(CA_BUNDLE),--secret id=ca_bundle$(,)src=$(CA_BUNDLE)) \
  --tag $(IMAGE_REGISTRY)/$(1):$(IMAGE_TAG) \
  --file deploy/images/$(1)/Dockerfile
, := ,

.PHONY: images
images: image-psim-api image-psim-worker image-psim-proxy image-psim-keycloak ## Build the images of the product

.PHONY: image-psim-api
image-psim-api:
	$(call BUILD_IMAGE,psim-api) \
	  --build-arg UBUNTU_IMAGE=$(UBUNTU_IMAGE) \
	  --build-arg UV_IMAGE=$(UV_IMAGE) \
	  --build-arg PYTHON_URL=$(PYTHON_URL) \
	  --build-arg PYTHON_SHA256=$(PYTHON_SHA256) .

.PHONY: image-psim-worker
image-psim-worker:
	docker image inspect $(RUNTIME_WIRESHARK_IMAGE) >/dev/null 2>&1 \
	  || $(MAKE) image-wireshark
	$(call BUILD_IMAGE,psim-worker) --target runtime \
	  --build-arg NODE_IMAGE=$(NODE_IMAGE) \
	  --build-arg RUNTIME_WIRESHARK_IMAGE=$(RUNTIME_WIRESHARK_IMAGE) \
	  --build-arg UV_IMAGE=$(UV_IMAGE) \
	  --build-arg PYTHON_URL=$(PYTHON_URL) \
	  --build-arg PYTHON_SHA256=$(PYTHON_SHA256) \
	  --build-arg WIRESHARK_SHA256=$(WIRESHARK_SHA256) .

.PHONY: image-psim-proxy
image-psim-proxy:
	$(call BUILD_IMAGE,psim-proxy) \
	  --build-arg NODE_IMAGE=$(NODE_IMAGE) \
	  --build-arg CADDY_IMAGE=$(CADDY_IMAGE) .

.PHONY: image-psim-keycloak
image-psim-keycloak:
	$(call BUILD_IMAGE,psim-keycloak) \
	  --build-arg KEYCLOAK_IMAGE=$(KEYCLOAK_IMAGE) \
	  deploy/images/psim-keycloak

# PSIM on this machine, with the images and the Compose file of staging. The
# content is the example 4g/3a. `make web-dev` is for work on the web
# application, with reload.
DEV_INSTALL_DIR := .data/dev
DEV_COMPOSE := docker compose --env-file $(DEV_INSTALL_DIR)/psim.env \
  --file deploy/compose/compose.yaml \
  --file deploy/compose/compose.keycloak.yaml \
  --file deploy/compose/compose.dev.yaml
DEV_PASSWORD := $(DEV_INSTALL_DIR)/secrets/test_password
export PSIM_HTTP_PORT ?= 8080

.PHONY: up
up: images web-data ## Start PSIM on this machine, http://localhost:8080
	tools/deploy/list_images.sh $(IMAGE_TAG) > .data/images.env
	deploy/release/install.sh --images .data/images.env \
	  --keycloak --url http://localhost:$(PSIM_HTTP_PORT) \
	  --content $(WEB_SITE)/static $(DEV_INSTALL_DIR)
	$(DEV_COMPOSE) up --detach --wait
	tools/deploy/add_test_identities.sh $(DEV_PASSWORD) \
	  $(DEV_COMPOSE) exec -T keycloak
	@echo "PSIM runs at http://localhost:$(PSIM_HTTP_PORT)"
	@echo "Log in as test-<role>, the password is in $(DEV_PASSWORD)"

.PHONY: down
down: ## Stop PSIM on this machine, and keep its data
	$(DEV_COMPOSE) down

# PSIM_E2E_URL=<address> tests another machine than this one. PSIM_E2E_BROWSER
# is the program of a browser that is there already.
E2E := npm --prefix test/e2e
.PHONY: e2e-setup
e2e-setup:
	$(E2E) ci --ignore-scripts --no-fund
	if [[ -z "$${PSIM_E2E_BROWSER:-}" ]]; then \
	  cd test/e2e && npx --no-install playwright install --only-shell chromium; \
	fi

.PHONY: e2e
e2e: e2e-setup ## Run the smoke test on the PSIM that `make up` started
	$(E2E) run format:check
	$(E2E) run types
	PSIM_E2E_PASSWORD_FILE="$${PSIM_E2E_PASSWORD_FILE-$(abspath $(DEV_PASSWORD))}" \
	PSIM_E2E_WORKER="$(if $(PSIM_E2E_URL),,$(DEV_COMPOSE) exec -T worker)" \
	PSIM_E2E_OWNER="$(if $(PSIM_E2E_URL),,$(DEV_COMPOSE) run --rm -T restore)" \
	  $(E2E) run test -- --trace off
ifndef PSIM_E2E_URL
	$(MAKE) e2e-log
	$(MAKE) e2e-other-login
endif

# The test sent these traces, and asked for a UE by its identifier. The logs
# must not show that (SAD-PSIM-001, C.9.5).
.PHONY: e2e-log
e2e-log: ## Look for identifiers of the lab traces in the logs of `make up`
	$(DEV_COMPOSE) logs --no-color --no-log-prefix api worker proxy \
	  | $(UV_RUN) python tools/privacy/scan_log.py \
	    --expect "the stage is complete" \
	    test/golden/lab/4g/3a test/golden/lab/5g/3a

# The proxy of this machine gets the other value of PSIM_VIEWER_LOGIN for the
# tests of the published files, and then its own value again.
.PHONY: e2e-other-login
e2e-other-login:
	start_proxy() { $(DEV_COMPOSE) up --detach --wait --no-deps proxy; }; \
	mode="$$($(DEV_COMPOSE) exec -T proxy printenv PSIM_VIEWER_LOGIN)"; \
	if [[ "$$mode" == open ]]; then other=required; else other=open; fi; \
	trap start_proxy EXIT; \
	PSIM_VIEWER_LOGIN="$$other" start_proxy; \
	PSIM_E2E_PASSWORD_FILE="$${PSIM_E2E_PASSWORD_FILE-$(abspath $(DEV_PASSWORD))}" \
	  $(E2E) run test -- --trace off --grep @viewer-login

# In the CI this runs before `make e2e`, whose `e2e-log` then reads its logs too.
.PHONY: e2e-studio
e2e-studio: e2e-setup ## Test the screens of Studio on the PSIM that `make up` started
	$(E2E) run format:check
	$(E2E) run types
	PSIM_E2E_PASSWORD_FILE="$${PSIM_E2E_PASSWORD_FILE-$(abspath $(DEV_PASSWORD))}" \
	  $(E2E) run test:studio -- --trace off

# The Viewer in the static mode, on the packs that `make lab-evidence` made, in
# Chromium and in Firefox. A cloud machine gets its Firefox with
# tools/cloud/install_firefox.sh. PROJECT=firefox runs one of the two.
PROJECT ?=
.PHONY: e2e-viewer
e2e-viewer: e2e-setup ## Test the web application on the packs of the lab traces
	if [[ -z "$${PSIM_E2E_BROWSER:-}" ]]; then \
	  cd test/e2e && npx --no-install playwright install firefox; \
	fi
	@[[ -f "$(LAB_DATA_DIR)/publish/evidence/index.json" ]] \
	  || { echo "no packs, run \`make lab-evidence\` first" >&2; exit 1; }
	$(MAKE) web-site WEB_CONTENT=content WEB_DATA_DIR=$(LAB_DATA_DIR)
	PSIM_VIEWER_SITE="$(CURDIR)/$(LAB_DATA_DIR)/site" \
	  $(E2E) run test:viewer -- --trace off $(addprefix --project=,$(PROJECT))

# Two copies of the packs that `make lab-evidence` made, with and without the
# IEs of the spec. The browser that opens them has no network.
.PHONY: portable
portable: e2e-setup ## Make a copy of the lab packs for a machine without a network, and open it there
	@[[ -f "$(LAB_DATA_DIR)/publish/evidence/index.json" ]] \
	  || { echo "no packs, run \`make lab-evidence\` first" >&2; exit 1; }
	$(E2E) run format:check
	$(E2E) run types
	$(WEB) run build:portable
	PSIM_WORKER_IMAGE=$(WORKER_DEV_IMAGE) PLAYWRIGHT_IMAGE=$(PLAYWRIGHT_IMAGE) \
	  tools/database/run_with_database.sh tools/web/test_portable_copy.sh $(LAB_DATA_DIR) apps/web/dist-portable

# A bundle for tests, with the layout of a release. deploy/README.md tells
# what to do with it on a server.
STAGING_KIT := .data/staging-kit
.PHONY: staging-kit
staging-kit: images web-data web-setup ## Build a draft of the release bundle in .data/staging-kit
	tools/deploy/build_release_bundle.sh --draft $(IMAGE_TAG) \
	  $(WEB_SITE)/static $(STAGING_KIT)

# RELEASE=<version> names the release, and deploy/release-notes/ has its notes.
# With LAB_DATA_DIR, `make lab-evidence` ran before, so the packs go along.
RELEASE ?=
RELEASE_BUNDLE = .data/releases/psim-release-$(RELEASE)
.PHONY: bundle
bundle: ## Build the release bundle, option RELEASE=<version>
	@[[ -n "$(RELEASE)" ]] \
	  || { echo "name the version: RELEASE=0.1.0-rc.1" >&2; exit 1; }
	$(MAKE) images web-data web-setup IMAGE_TAG=$(RELEASE) \
	  WEB_CONTENT=content WEB_DATA_DIR=$(LAB_DATA_DIR)
	tools/deploy/build_release_bundle.sh $(RELEASE) \
	  $(LAB_DATA_DIR)/site/static $(RELEASE_BUNDLE)

# BUNDLE=<directory> tests a bundle that is there already, such as a release.
BUNDLE ?=
.PHONY: test-staging
test-staging: $(if $(BUNDLE),,staging-kit) e2e-setup ## Install a bundle on a machine without Internet and test it, option BUNDLE=<directory>
	tools/deploy/test_staging.sh $(or $(BUNDLE),$(STAGING_KIT)) \
	  $(E2E) run test -- --trace off

# PACKAGES=<directory> uses Docker packages that are there already.
DOCKER_PACKAGES := .data/docker-packages-ubuntu-24.04
PACKAGES ?=
.PHONY: docker-packages
docker-packages: ## Get Docker for an Ubuntu server without Internet
	@[[ -f "$(DOCKER_PACKAGES)/SHA256SUMS" ]] \
	  || BUILD_FLAGS="$(BUILD_FLAGS)" \
	    tools/deploy/collect_docker_packages.sh $(DOCKER_PACKAGES)

.PHONY: test-setup
test-setup: $(if $(BUNDLE),,staging-kit) $(if $(PACKAGES),,docker-packages) ## Run setup_server.sh on a new Ubuntu without Internet, options BUNDLE=<directory> and PACKAGES=<directory>
	BUILD_FLAGS="$(BUILD_FLAGS)" tools/deploy/test_setup.sh \
	  $(or $(BUNDLE),$(STAGING_KIT)) $(or $(PACKAGES),$(DOCKER_PACKAGES))

.PHONY: test-restore
test-restore: $(if $(BUNDLE),,staging-kit) e2e-setup ## Restore a backup on an empty machine and test it, option BUNDLE=<directory>
	tools/deploy/test_restore.sh $(or $(BUNDLE),$(STAGING_KIT)) \
	  $(E2E) run test -- --trace off

# The images of the pinned version do not depend on this one.
.PHONY: image-wireshark-next
image-wireshark-next: ## Build an image with the candidate for the next pin
	docker build --tag $(NEXT_WIRESHARK_IMAGE) \
	  --build-arg UBUNTU_IMAGE=$(UBUNTU_IMAGE) \
	  --build-arg WIRESHARK_URL=$(WIRESHARK_NEXT_URL) \
	  --build-arg WIRESHARK_SHA256=$(WIRESHARK_NEXT_SHA256) \
	  deploy/images/base/runtime-wireshark

.PHONY: doctor
doctor: ## Compare the installed versions with the pinned versions
	$(UV_RUN) python tools/doctor/check_environment.py \
	  --versions $(VERSIONS) --image $(WORKER_DEV_IMAGE)

# ARGS="s1ap ngap.NAS_PDU" shows only these protocols and fields.
# WS=5.0 checks the candidate for the next pin (`make image-wireshark-next`).
SAD_DIR := docs/architecture/SAD-PSIM-001
FIELD_CHECK_IMAGE := \
  $(if $(filter 5.0,$(WS)),$(NEXT_WIRESHARK_IMAGE),$(WORKER_DEV_IMAGE))
.PHONY: field-check
field-check: ## Compare tshark with the SAD, the privacy catalogue and the match rules, options ARGS="<protocol>" and WS=5.0
	$(UV_RUN) python tools/field-check/check_fields.py \
	  --image $(FIELD_CHECK_IMAGE) \
	  --fields $(SAD_DIR)/Z01_Danh_muc_field_tshark.md \
	  --preferences $(SAD_DIR)/C04_Dissection_engine.md \
	  --privacy content/adapters/privacy.yaml \
	  --match-rules content/spec-catalog/match-rules.yaml $(ARGS)
ifeq ($(strip $(ARGS)),)
	$(UV_RUN) python tools/field-check/check_behavior.py \
	  --image $(FIELD_CHECK_IMAGE)
endif

.PHONY: trace-check
trace-check: ## Compare the lab traces with their sheets and checklists
	$(UV_RUN) python tools/field-check/check_traces.py \
	  --image $(WORKER_DEV_IMAGE) --golden test/golden

# The file for the measurements of R0-15. It is not for Git. SIZE_MB=<number>
# makes another size, which has no known hash.
LARGE_TRACE := .data/large-trace/large-trace.pcapng
SIZE_MB := 1000
.PHONY: large-trace
large-trace: ## Build the large trace from the lab traces, option SIZE_MB=<number>
	$(UV_RUN) python tools/large-trace/build_large_trace.py \
	  --golden test/golden --output $(LARGE_TRACE) --size-mb $(SIZE_MB)
ifeq ($(SIZE_MB),1000)
	sha256sum --check tools/large-trace/large-trace.sha256
endif

# One measurement of IMP-PSIM-001, table 33, as one line of JSON, such as
#   make measure ARGS="tshark .data/large-trace/large-trace.pcapng"
# Nothing else may run on the machine at the same time.
.PHONY: measure
measure: ## Measure the pipeline, option ARGS="<measurement> <trace>"
	@PSIM_WORKER_IMAGE=$(WORKER_DEV_IMAGE) PSIM_WORKER_TMP_SIZE=2g \
	  tools/worker/run_in_worker.sh python3 tools/large-trace/measure_pipeline.py $(ARGS) \
	  --work-dir .data/measure

# PSIM with the lab packs must run (`make up` with WEB_CONTENT=content and
# WEB_DATA_DIR=.data/lab), or PSIM_E2E_URL names another machine.
.PHONY: measure-popup
measure-popup: e2e-setup ## Measure the time to open the popup (QR-01)
	PSIM_E2E_PASSWORD_FILE="$${PSIM_E2E_PASSWORD_FILE-$(abspath $(DEV_PASSWORD))}" \
	  $(E2E) run measure:popup -- --trace off

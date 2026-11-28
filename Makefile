# MAZZ OS — Makefile principal (LF strict)
.DEFAULT_GOAL := help
.PHONY: help lint assets iso-local vm-test

PYTHON := $(shell command -v python3 2>/dev/null || command -v python 2>/dev/null || echo python3)
ALLOW_LOCAL_ISO ?= 0

help:
	@echo "MAZZ OS — Cibles disponibles :"
	@echo "  make lint       - Verifie arborescence, taille (<5 Mo), fins de ligne LF, absence de secrets/cles, syntaxe"
	@echo "  make assets     - Point d'entree pipeline d'assets (Phase 2)"
	@echo "  make iso-local  - Desactivee par defaut (protection disque) ; requiert ALLOW_LOCAL_ISO=1 et >=35 Go libres"
	@echo "  make vm-test    - Aide / preparation du test VirtualBox 7.2 pour une ISO dans releases/"

lint:
	@$(PYTHON) scripts/lint.py

assets:
	@bash scripts/build-assets.sh

iso-local:
	@ALLOW_LOCAL_ISO="$(ALLOW_LOCAL_ISO)" bash scripts/iso-local.sh

vm-test:
	@bash scripts/vm-test.sh

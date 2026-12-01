# HACS repo layout; integration domain stays wyrzucamto_gdynia.
DOMAIN := wyrzucamto_gdynia
SRC := custom_components/$(DOMAIN)/
MANIFEST := $(SRC)manifest.json
BUMP := scripts/bump_manifest.py
T630_ROOT ?= $(abspath ../../opt/homeassistant)
HA_LOCAL := $(T630_ROOT)/config/custom_components/$(DOMAIN)/
RSYNC := rsync -a --delete --exclude __pycache__
RELEASE ?= patch

VERSION := $(shell python3 -c "import json; print(json.load(open('$(MANIFEST)'))['version'])")

.PHONY: help deploy deploy-t630 pull-from-ha version bump bump-patch bump-minor bump-major release publish

help:
	@echo "make deploy            rsync integration → $(HA_LOCAL)"
	@echo "make deploy-t630       rsync integration → t630:/opt/homeassistant/..."
	@echo "make pull-from-ha      copy from local HA config into repo"
	@echo "make version           print manifest version ($(VERSION))"
	@echo "make bump-patch|minor|major   bump manifest.json only"
	@echo "make release [RELEASE=patch]  bump + git commit + annotated tag (no push)"
	@echo "make publish                  git push main + push current manifest version tag"
	@echo "  CI on main also creates a GitHub Release when manifest version changes."

deploy:
	@mkdir -p "$(HA_LOCAL)"
	$(RSYNC) $(SRC) $(HA_LOCAL)

deploy-t630:
	$(RSYNC) $(SRC) t630:/opt/homeassistant/config/custom_components/$(DOMAIN)/

pull-from-ha:
	$(RSYNC) $(HA_LOCAL) $(SRC)

version:
	@echo $(VERSION)

bump-patch:
	@$(MAKE) bump RELEASE=patch

bump-minor:
	@$(MAKE) bump RELEASE=minor

bump-major:
	@$(MAKE) bump RELEASE=major

bump:
	@python3 $(BUMP) "$(MANIFEST)" $(RELEASE)

release:
	@$(MAKE) bump RELEASE=$(RELEASE)
	@test -z "$$(git status --porcelain --untracked-files=no)" || (echo "Commit or stash other changes first."; exit 1)
	@ver=$$(python3 -c "import json; print(json.load(open('$(MANIFEST)'))['version'])"); \
	git add "$(MANIFEST)"; \
	git commit -m "chore: release $$ver"; \
	git tag -a "$$ver" -m "Wyrzucamto Gdynia $$ver"; \
	echo "Tagged $$ver — run: make publish"

publish:
	@ver=$$(python3 -c "import json; print(json.load(open('$(MANIFEST)'))['version'])"); \
	git rev-parse -q --verify "refs/tags/$$ver" >/dev/null || (echo "No tag $$ver — run: make release"; exit 1); \
	git push origin main; \
	git push origin "$$ver"
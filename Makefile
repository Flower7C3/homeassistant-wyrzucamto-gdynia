# HACS repo layout; integration domain stays wyrzucamto_gdynia.
DOMAIN := wyrzucamto_gdynia
SRC := custom_components/$(DOMAIN)/
T630_ROOT ?= $(abspath ../../opt/homeassistant)
HA_LOCAL := $(T630_ROOT)/config/custom_components/$(DOMAIN)/
RSYNC := rsync -a --delete --exclude __pycache__

.PHONY: help deploy deploy-t630 pull-from-ha

help:
	@echo "make deploy        rsync integration → $(HA_LOCAL)"
	@echo "make deploy-t630   rsync integration → t630:/opt/homeassistant/..."
	@echo "make pull-from-ha  copy from local HA config into repo"

deploy:
	@mkdir -p "$(HA_LOCAL)"
	$(RSYNC) $(SRC) $(HA_LOCAL)

deploy-t630:
	$(RSYNC) $(SRC) t630:/opt/homeassistant/config/custom_components/$(DOMAIN)/

pull-from-ha:
	$(RSYNC) $(HA_LOCAL) $(SRC)
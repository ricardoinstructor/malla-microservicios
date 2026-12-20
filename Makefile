PYTHON ?= python3
COMPOSE := docker compose -f compose.yaml -f compose.generado.yaml
SHELL := /bin/bash
.DEFAULT_GOAL := help

.PHONY: help generar up down ps logs limpiar validar

help:
	@echo "Malla de microservicios del aula"
	@echo ""
	@echo "  make up        genera el compose y levanta central + microservicios"
	@echo "  make down      para y elimina los contenedores"
	@echo "  make ps        estado de los contenedores"
	@echo "  make logs      logs en directo de todos los contenedores"
	@echo "  make limpiar   para, borra contenedores, red e imágenes locales generadas"
	@echo "  make validar   valida estructura y metadatos de servicios/*"
	@echo "  make generar   solo regenera compose.generado.yaml"
	@echo ""
	@echo "Interfaz web: http://localhost:8088  (lab-contenedores: http://192.168.56.20:8088)"

generar:
	@$(PYTHON) scripts/generar_compose.py

up: generar
	@$(COMPOSE) up --build -d
	@echo ""
	@echo "Central arrancada. Abre en el navegador:"
	@echo "  - Desde Windows (lab-contenedores): http://192.168.56.20:8088"
	@echo "  - En esta máquina:                  http://localhost:8088"
	@echo "  - API JSON:                         http://localhost:8088/api/estado"
	@echo "  - Logs: make logs   ·   Parar: make down"

down: generar
	@$(COMPOSE) down --remove-orphans

ps: generar
	@$(COMPOSE) ps

logs: generar
	@$(COMPOSE) logs -f --tail=100

limpiar: generar
	@$(COMPOSE) down --remove-orphans --rmi local
	@rm -f compose.generado.yaml
	@echo "Contenedores, red e imágenes locales generadas eliminados."

validar:
	@$(PYTHON) scripts/validar.py --todos

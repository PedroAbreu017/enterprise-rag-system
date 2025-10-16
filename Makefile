.PHONY: help build up down logs clean shell status

help:
	@echo Usage: make [target]

build:
	docker-compose build

up:
	docker-compose up -d
	@echo.
	@echo Services started!
	@echo Login: http://localhost:8000/login.html

down:
	docker-compose down
	
logs:
	docker-compose logs -f

logs-api:
	docker-compose logs -f api

restart:
	docker-compose restart

clean:
	docker-compose down -v

shell:
	docker-compose exec api bash

status:
	docker-compose ps
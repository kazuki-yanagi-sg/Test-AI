.PHONY: help build up down restart logs backend-logs frontend-logs clean

help:
	@echo "使用可能なコマンド:"
	@echo "  make build         - Dockerイメージをビルド"
	@echo "  make up            - サービスを起動"
	@echo "  make down          - サービスを停止"
	@echo "  make restart       - サービスを再起動"
	@echo "  make logs          - 全サービスのログを表示"
	@echo "  make backend-logs  - バックエンドのログを表示"
	@echo "  make frontend-logs - フロントエンドのログを表示"
	@echo "  make clean         - コンテナとイメージを削除"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

backend-logs:
	docker-compose logs -f backend

frontend-logs:
	docker-compose logs -f frontend

clean:
	docker-compose down -v
	docker-compose rm -f
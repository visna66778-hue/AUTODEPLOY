# Flask Desk

Веб-интерфейс Nginx и Flask API запускаются вместе через Docker Compose. Интерфейс показывает состояние backend и позволяет выполнять арифметические операции.

## Запуск

Из папки проекта выполните:

```sh
docker compose up --build
```

Откройте <http://localhost:8080>. Внешний порт можно изменить переменной `FRONTEND_PORT`, например `FRONTEND_PORT=8090 docker compose up --build`.

## Сеть и API

Compose подключает сервисы к общей сети. Nginx отправляет запросы `/api/...` сервису `backend:5000`; порт Flask доступен только внутри сети контейнеров. Снаружи опубликован порт Nginx.

Доступные маршруты Flask: `/`, `/health`, `/info`, `/hello[/<name>]`, `/calc/<a>/<b>`, `/add/<a>/<b>`, `/subtract/<a>/<b>`, `/multiply/<a>/<b>` и `/divide/<a>/<b>`.

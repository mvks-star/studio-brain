# Самообучение (опционально, не горит)

Делать когда есть время и настроение, в вечерний слот или на выходных.

## AWS + Roblox (уровень junior, возможно)
Практика через Roblox Studio (HttpService) — проще, чем отдельный проект.
- ✅ Уже: DynamoDB + Lambda функция связаны с Roblox
- Идеи дальше:
  - API Gateway перед Lambda (нормальный REST-эндпоинт, ключи/лимиты)
  - S3: хранить/отдавать данные или ассеты
  - CloudWatch: логи и алерты по Lambda
  - Лидерборд / сохранения игроков вне Roblox DataStore
  - IAM: минимальные права для Lambda
  - Секреты: ключ API в Roblox Secrets, не в коде

## Docker
- Поставить Docker Desktop, запустить `hello-world`
- Понять: image vs container, Dockerfile, `docker run`, порты, volumes
- Мини-практика: завернуть простой сервер (Node/Python) в контейнер
- Потом: docker compose (сервер + БД, например MySQL — пригодится и для ОБДЗ)

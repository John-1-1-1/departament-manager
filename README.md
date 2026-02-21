# Department Manager API

Система управления структурой организации и сотрудниками. Позволяет выстраивать иерархию подразделений любой вложенности и управлять штатом.

## Технологии
* **Python 3.14+**
* **Django 6.x** & **Django REST Framework**
* **PostgreSQL 15**
* **Docker** & **Docker Compose**
* **Pytest** (для автоматизированного тестирования)

---

## Быстрый запуск

### 1. Подготовка
Убедитесь, что у вас установлены [Docker](https://docs.docker.com/engine/install/) и [Docker Compose](https://docs.docker.com/compose/install/).

### 2. Запуск проекта
Выполните команду в корне проекта:
```bash
docker-compose up --build
```

### 3. Тестирование

```bash
docker-compose exec web pytest
```
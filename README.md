# GoIT CS HW-06 - Web Application with Socket Server and MongoDB

Комплексний веб-застосунок, який демонструє роботу HTTP-сервера, Socket-сервера та інтеграцію з MongoDB без використання веб-фреймворків.

## Особливості

- **HTTP Server** на порту 3000 без використання фреймворків
- **Socket Server** на порту 5001 з UDP протоколом
- **MongoDB** для збереження повідомлень
- **Docker** контейнеризація з docker-compose
- **Маршрутизація** для HTML сторінок
- **Обробка статичних файлів** (CSS, зображення)
- **Обробка форм** з передачею даних через сокети

## Структура проекту

```
goit-cs-hw-06/
├── main.py                 # Основний файл з HTTP та Socket серверами
├── requirements.txt        # Python залежності
├── Dockerfile             # Docker конфігурація
├── docker-compose.yaml    # Docker Compose конфігурація
├── README.md              # Документація
└── frontend/
    ├── index.html         # Головна сторінка
    ├── message.html       # Сторінка з формою повідомлень
    ├── error.html         # Сторінка помилки 404
    ├── style.css          # CSS стилі
    ├── logo.png           # Логотип
    └── data.json          # JSON дані (якщо потрібно)
```

## Локальний запуск

### Вимоги
- Python 3.11+
- MongoDB (локально або через Docker)

### Крок 1: Встановлення залежностей
```bash
pip install -r requirements.txt
```

### Крок 2: Запуск MongoDB (якщо локально)
```bash
mongod
```

### Крок 3: Запуск застосунку
```bash
python main.py
```

Застосунок буде доступний за адресою: http://localhost:3000

## Запуск через Docker

### Крок 1: Збірка та запуск
```bash
docker-compose up --build
```

### Крок 2: Зупинка
```bash
docker-compose down
```

### Збереження даних
Дані MongoDB зберігаються у Docker volume `mongodb_data`, тому вони залишаються після перезапуску контейнерів.

## Використання

1. **Головна сторінка** (`/`) - огляд застосунку та технологій
2. **Сторінка повідомлень** (`/message`) - форма для відправки повідомлень
3. **Помилка 404** - автоматично показується для неіснуючих сторінок

### Робочий процес:
1. Користувач заповнює форму на `/message`
2. HTTP-сервер отримує POST запит
3. Дані передаються через UDP сокет на Socket-сервер (порт 5001)
4. Socket-сервер зберігає повідомлення у MongoDB
5. Користувач перенаправляється назад на форму

## Формат збережених документів MongoDB

```json
{
    "date": "2025-01-15 14:30:25.123456",
    "username": "john_doe",
    "message": "Це тестове повідомлення"
}
```

## Архітектура

- **HTTP Server**: Обробляє веб-запити, статичні файли та форми
- **Socket Server**: Приймає дані через UDP та зберігає їх у MongoDB
- **Threading**: Socket сервер працює у окремому потоці
- **Docker**: Контейнеризація для легкого розгортання

## Технології

- Python HTTP Server (вбудований)
- UDP Socket Programming
- MongoDB з PyMongo
- Docker & Docker Compose
- Bootstrap 5 для UI
- Власний CSS для стилізації

## Тестування

1. Відкрийте http://localhost:3000
2. Перейдіть на сторінку "Повідомлення"
3. Заповніть форму та відправте
4. Перевірте логи сервера для підтвердження збереження
5. Перевірте MongoDB для збережених документів:

```bash
# Через MongoDB shell в Docker контейнері
docker exec -it mongodb mongosh

# Або якщо mongosh не доступний, використовуйте mongo
docker exec -it mongodb mongo

# Потім в MongoDB shell:
use message_db
db.messages.find().pretty()

# Переглянути всі бази даних
show dbs

# Переглянути всі колекції в поточній базі
show collections

# Підрахувати кількість документів
db.messages.countDocuments()

# Знайти останні 5 повідомлень
db.messages.find().sort({_id: -1}).limit(5).pretty()
```

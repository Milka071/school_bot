# System Patterns: Школьный Бот

## Архитектура

### Общая структура
Проект следует модульной архитектуре с разделением ответственности:

```
school_bot/
├── main.py              # Точка входа, инициализация бота
├── database/            # Слой данных
│   ├── models.py        # SQLAlchemy модели
│   └── setup.py         # Настройка БД и CRUD операции
├── handlers/            # Слой обработки команд
│   ├── common.py        # Общие команды (start, help, классы)
│   ├── schedule.py      # Просмотр расписания и ДЗ
│   └── admin.py         # Управление (добавление/удаление)
└── services/            # Дополнительные сервисы
    └── scheduler.py     # Планировщик напоминаний
```

## Паттерны проектирования

### 1. Repository Pattern
Все операции с БД инкапсулированы в `database/setup.py`:
- `get_or_create_user()` - получение или создание пользователя
- `create_class()` - создание класса
- `add_schedule()` - добавление урока в расписание
- `get_homeworks()` - получение домашних заданий
- И т.д.

### 2. Router Pattern (aiogram)
Каждый модуль handlers использует свой Router:
- `common.router` - общие команды
- `schedule.router` - команды просмотра
- `admin.router` - команды управления

Все роутеры регистрируются в главном Dispatcher в `main.py`.

### 3. State Machine (FSM)
Используется для многошаговых диалогов (в common.py):
- `JoinClass` - состояния для присоединения к классу
- `CreateClass` - состояния для создания класса

### 4. Dependency Injection
Bot instance передается в планировщик для отправки сообщений:
```python
start_scheduler(bot)
```

## Связи между подсистемами

### Database ↔ Handlers
Handlers импортируют функции из `database/setup.py` для работы с данными:
```python
from database.setup import get_user_by_telegram_id, add_schedule
```

### Main ↔ All Modules
`main.py` инициализирует:
- База данных (`init_db()`)
- Роутеры handlers (`dp.include_router()`)
- Планировщик (`start_scheduler(bot)`)

### Scheduler ↔ Database
Планировщик напрямую работает с БД через SQLAlchemy сессии для получения списка пользователей и их данных.

## Модели данных

### Основные сущности
1. **User** - пользователь бота
   - telegram_id (уникальный)
   - class_id (FK к Class)
   - is_admin (флаг администратора)

2. **Class** - класс/группа
   - name (уникальное название)
   - created_by (telegram_id создателя)

3. **Schedule** - расписание уроков
   - class_id (FK к Class)
   - day_of_week (monday, tuesday, ...)
   - lesson_number (номер урока)
   - subject (название предмета)

4. **Homework** - домашние задания
   - class_id (FK к Class)
   - subject (предмет)
   - task (описание задания)
   - deadline (срок сдачи)
   - completed (флаг выполнения)

### Связи
- User → Class (many-to-one)
- Class → Schedule (one-to-many, cascade delete)
- Class → Homework (one-to-many, cascade delete)

## Безопасность и права доступа

### Проверка прав
Функция `is_class_creator()` в `handlers/admin.py` проверяет, является ли пользователь создателем класса перед выполнением операций редактирования.

### Валидация данных
- Проверка существования класса перед присоединением
- Проверка формата дня недели
- Проверка числовых значений (номер урока)
- Предотвращение дублирования записей

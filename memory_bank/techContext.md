# Tech Context: Школьный Бот

## Технологический стек

### Backend
- **Python 3.12** - основной язык программирования
- **aiogram 3.x** - асинхронный фреймворк для Telegram Bot API
- **SQLAlchemy 2.x** - ORM для работы с базой данных
- **aiosqlite** - асинхронный драйвер для SQLite
- **APScheduler 3.10+** - планировщик задач для автоматических напоминаний
- **python-dotenv** - управление переменными окружения

### База данных
- **SQLite** - легковесная встраиваемая БД
- Файл БД: `school_bot.db`
- Асинхронный доступ через `aiosqlite`

## Окружение разработки

### Зависимости (requirements.txt)
```
aiogram>=3.0.0
SQLAlchemy>=2.0.0
apscheduler>=3.10.0
python-dotenv>=1.0.0
aiosqlite>=0.17.0
```

### Переменные окружения (.env)
```
BOT_TOKEN=<токен от BotFather>
DB_NAME=school_bot.db
```

## Структура проекта

```
school_bot-main/
├── main.py                 # Точка входа
├── database/
│   ├── __init__.py
│   ├── models.py          # SQLAlchemy модели
│   └── setup.py           # Инициализация БД и CRUD
├── handlers/
│   ├── __init__.py
│   ├── common.py          # Общие команды
│   ├── schedule.py        # Просмотр расписания
│   └── admin.py           # Управление данными
├── services/
│   ├── __init__.py
│   └── scheduler.py       # Планировщик напоминаний
├── memory_bank/           # Документация проекта
├── requirements.txt       # Python зависимости
├── runtime.txt           # Версия Python для Render
├── Procfile              # Конфигурация для Render
├── .env                  # Переменные окружения (не в git)
├── .gitignore
└── README.md
```

## CI/CD

### Развертывание на Render.com
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python main.py`
- **Runtime**: Python 3.12
- **Instance Type**: Free tier

### Procfile
```
worker: python main.py
```

### runtime.txt
```
python-3.12.0
```

## Асинхронная архитектура

### Event Loop
Используется `asyncio.run(main())` для запуска асинхронного event loop.

### Async/Await
Все операции с БД и Telegram API выполняются асинхронно:
- `async def` для всех handlers
- `await` для операций с БД
- `async with` для сессий SQLAlchemy

### Polling
Бот использует long polling для получения обновлений:
```python
await dp.start_polling(bot)
```

## Планировщик задач

### APScheduler
- **Тип**: AsyncIOScheduler
- **Триггеры**: CronTrigger

### Задачи
1. **Утреннее расписание** - 7:00 каждый день
   - Отправка расписания на текущий день
   
2. **Вечернее напоминание о ДЗ** - 18:00 каждый день
   - Отправка списка невыполненных домашних заданий

## Логирование

### Настройки
```python
logging.basicConfig(
    level=logging.WARNING,
    stream=sys.stdout,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

Уровень WARNING для минимизации логов в production.

## Ограничения и особенности

### SQLite
- Не требует отдельного сервера БД
- Подходит для небольших и средних нагрузок
- Файл БД хранится локально

### Render.com Free Tier
- Автоматическое засыпание после 15 минут неактивности
- Ограничение на 750 часов работы в месяц
- Перезапуск при первом запросе после засыпания

### Telegram Bot API
- Лимит на количество сообщений: 30 сообщений в секунду
- Максимальная длина сообщения: 4096 символов
- HTML разметка для форматирования текста

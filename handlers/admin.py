from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.setup import (
    get_user_by_telegram_id, 
    get_class_by_id,
    add_schedule, 
    remove_schedule,
    add_homework,
    remove_homework_by_subject
)

router = Router()

DAYS_RU = {
    'monday': 'Понедельник',
    'tuesday': 'Вторник',
    'wednesday': 'Среда',
    'thursday': 'Четверг',
    'friday': 'Пятница',
    'saturday': 'Суббота',
    'sunday': 'Воскресенье'
}

async def is_class_creator(telegram_id: int, class_id: int) -> bool:
    """Check if user is the creator of the class"""
    user = await get_user_by_telegram_id(telegram_id)
    if not user or not user.class_id:
        return False
    
    class_obj = await get_class_by_id(class_id)
    if not class_obj:
        return False
    
    return class_obj.created_by == telegram_id

@router.message(Command("add_schedule"))
async def cmd_add_schedule(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.")
        return
    
    # Check if user is class creator
    if not await is_class_creator(message.from_user.id, user.class_id):
        await message.answer("❌ Только создатель класса может добавлять расписание.")
        return
    
    args = message.text.split(maxsplit=3)
    
    if len(args) < 4:
        await message.answer(
            "Использование:\n"
            "/add_schedule [день] [номер урока] [предмет]\n\n"
            "Пример:\n"
            "/add_schedule monday 1 Математика\n\n"
            "Доступные дни: monday, tuesday, wednesday, thursday, friday, saturday, sunday"
        )
        return
    
    day_en = args[1].strip().lower()
    
    if day_en not in DAYS_RU:
        await message.answer(
            "❌ Неверный день недели.\n\n"
            "Доступные дни: monday, tuesday, wednesday, thursday, friday, saturday, sunday"
        )
        return
    
    try:
        lesson_number = int(args[2])
    except ValueError:
        await message.answer("❌ Номер урока должен быть числом.")
        return
    
    subject = args[3].strip()
    
    result = await add_schedule(user.class_id, day_en, lesson_number, subject)
    
    if not result:
        await message.answer(f"❌ Урок #{lesson_number} в {DAYS_RU[day_en]} уже существует.")
        return
    
    await message.answer(f"✅ Урок добавлен:\n{DAYS_RU[day_en]}, урок #{lesson_number}: {subject}")

@router.message(Command("remove_schedule"))
async def cmd_remove_schedule(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.")
        return
    
    # Check if user is class creator
    if not await is_class_creator(message.from_user.id, user.class_id):
        await message.answer("❌ Только создатель класса может удалять расписание.")
        return
    
    args = message.text.split(maxsplit=2)
    
    if len(args) < 3:
        await message.answer(
            "Использование:\n"
            "/remove_schedule [день] [номер урока]\n\n"
            "Пример:\n"
            "/remove_schedule monday 1"
        )
        return
    
    day_en = args[1].strip().lower()
    
    if day_en not in DAYS_RU:
        await message.answer(
            "❌ Неверный день недели.\n\n"
            "Доступные дни: monday, tuesday, wednesday, thursday, friday, saturday, sunday"
        )
        return
    
    try:
        lesson_number = int(args[2])
    except ValueError:
        await message.answer("❌ Номер урока должен быть числом.")
        return
    
    result = await remove_schedule(user.class_id, day_en, lesson_number)
    
    if not result:
        await message.answer(f"❌ Урок #{lesson_number} в {DAYS_RU[day_en]} не найден.")
        return
    
    await message.answer(f"✅ Урок удален:\n{DAYS_RU[day_en]}, урок #{lesson_number}")

@router.message(Command("add_hw"))
async def cmd_add_homework(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.")
        return
    
    # Check if user is class creator
    if not await is_class_creator(message.from_user.id, user.class_id):
        await message.answer("❌ Только создатель класса может добавлять домашние задания.")
        return
    
    args = message.text.split(maxsplit=2)
    
    if len(args) < 3:
        await message.answer(
            "Использование:\n"
            "/add_hw [предмет] [задание]\n\n"
            "Пример:\n"
            "/add_hw Математика Решить задачи 1-10 на стр. 45"
        )
        return
    
    subject = args[1].strip()
    task = args[2].strip()
    
    await add_homework(user.class_id, subject, task)
    
    await message.answer(f"✅ Домашнее задание добавлено:\n\n📌 <b>{subject}</b>\n{task}")

@router.message(Command("remove_hw"))
async def cmd_remove_homework(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.")
        return
    
    # Check if user is class creator
    if not await is_class_creator(message.from_user.id, user.class_id):
        await message.answer("❌ Только создатель класса может удалять домашние задания.")
        return
    
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer(
            "Использование:\n"
            "/remove_hw [предмет]\n\n"
            "Пример:\n"
            "/remove_hw Математика"
        )
        return
    
    subject = args[1].strip()
    
    result = await remove_homework_by_subject(user.class_id, subject)
    
    if not result:
        await message.answer(f"❌ Домашние задания по предмету '{subject}' не найдены.")
        return
    
    await message.answer(f"✅ Домашние задания по предмету '{subject}' удалены.")

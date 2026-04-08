from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from datetime import datetime

from database.setup import get_user_by_telegram_id, get_schedule_by_day, get_homeworks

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

DAYS_EN = {
    0: 'monday',
    1: 'tuesday',
    2: 'wednesday',
    3: 'thursday',
    4: 'friday',
    5: 'saturday',
    6: 'sunday'
}

@router.message(Command("schedule"))
@router.message(F.text == "📚 Расписание")
async def cmd_schedule(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.\n\nПрисоединитесь к классу:\n/join_class [название]")
        return
    
    # Get today's day
    today = datetime.now().weekday()
    day_en = DAYS_EN[today]
    day_ru = DAYS_RU[day_en]
    
    schedule = await get_schedule_by_day(user.class_id, day_en)
    
    if not schedule:
        await message.answer(f"📚 <b>Расписание на {day_ru}</b>\n\nРасписание пока не добавлено.")
        return
    
    text = f"📚 <b>Расписание на {day_ru}</b>\n\n"
    for lesson in schedule:
        text += f"{lesson.lesson_number}. {lesson.subject}\n"
    
    await message.answer(text)

@router.message(Command("schedule_day"))
async def cmd_schedule_day(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.\n\nПрисоединитесь к классу:\n/join_class [название]")
        return
    
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer(
            "Укажите день недели:\n"
            "/schedule_day [день]\n\n"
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
    
    day_ru = DAYS_RU[day_en]
    schedule = await get_schedule_by_day(user.class_id, day_en)
    
    if not schedule:
        await message.answer(f"📚 <b>Расписание на {day_ru}</b>\n\nРасписание пока не добавлено.")
        return
    
    text = f"📚 <b>Расписание на {day_ru}</b>\n\n"
    for lesson in schedule:
        text += f"{lesson.lesson_number}. {lesson.subject}\n"
    
    await message.answer(text)

@router.message(Command("hw"))
@router.message(F.text == "📖 Домашние задания")
async def cmd_homework(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.\n\nПрисоединитесь к классу:\n/join_class [название]")
        return
    
    homeworks = await get_homeworks(user.class_id)
    
    if not homeworks:
        await message.answer("📖 <b>Домашние задания</b>\n\nДомашних заданий пока нет.")
        return
    
    text = "📖 <b>Домашние задания</b>\n\n"
    for hw in homeworks:
        text += f"📌 <b>{hw.subject}</b>\n{hw.task}\n"
        if hw.deadline:
            text += f"⏰ Срок: {hw.deadline.strftime('%d.%m.%Y')}\n"
        text += "\n"
    
    await message.answer(text)

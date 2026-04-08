from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.setup import get_or_create_user, get_user_by_telegram_id, get_class_by_name, update_user_class, create_class

router = Router()

class JoinClass(StatesGroup):
    waiting_for_class_name = State()

class CreateClass(StatesGroup):
    waiting_for_class_name = State()

def get_main_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Расписание"), KeyboardButton(text="📖 Домашние задания")],
            [KeyboardButton(text="🏫 Мой класс"), KeyboardButton(text="ℹ️ Помощь")]
        ],
        resize_keyboard=True
    )
    return keyboard

@router.message(CommandStart())
async def cmd_start(message: Message):
    user = await get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name
    )
    
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Я бот для управления школьным расписанием и домашними заданиями.\n\n"
        "Для начала работы присоединись к классу командой:\n"
        "/join_class [название класса]\n\n"
        "Или создай новый класс:\n"
        "/create_class [название класса]",
        reply_markup=get_main_keyboard()
    )

@router.message(Command("help"))
@router.message(F.text == "ℹ️ Помощь")
async def cmd_help(message: Message):
    help_text = """
📚 <b>Доступные команды:</b>

<b>Основные:</b>
/start - Начать работу с ботом
/help - Показать эту справку

<b>Классы:</b>
/join_class [название] - Присоединиться к классу
/create_class [название] - Создать новый класс
/my_class - Информация о моем классе

<b>Расписание:</b>
/schedule - Расписание на сегодня
/schedule_day [день] - Расписание на конкретный день
Дни: monday, tuesday, wednesday, thursday, friday, saturday, sunday

<b>Домашние задания:</b>
/hw - Список домашних заданий

<b>Управление (для создателей класса):</b>
/add_schedule [день] [номер урока] [предмет] - Добавить урок
/remove_schedule [день] [номер урока] - Удалить урок
/add_hw [предмет] [задание] - Добавить ДЗ
/remove_hw [предмет] - Удалить ДЗ

<b>Примеры:</b>
/add_schedule monday 1 Математика
/add_hw Математика Решить задачи 1-10
"""
    await message.answer(help_text, reply_markup=get_main_keyboard())

@router.message(Command("join_class"))
async def cmd_join_class(message: Message, state: FSMContext):
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("Укажите название класса:\n/join_class [название]")
        return
    
    class_name = args[1].strip()
    class_obj = await get_class_by_name(class_name)
    
    if not class_obj:
        await message.answer(f"❌ Класс '{class_name}' не найден.\n\nСоздайте его командой:\n/create_class {class_name}")
        return
    
    await update_user_class(message.from_user.id, class_obj.id)
    await message.answer(f"✅ Вы присоединились к классу '{class_name}'!", reply_markup=get_main_keyboard())

@router.message(Command("create_class"))
async def cmd_create_class(message: Message):
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer("Укажите название класса:\n/create_class [название]")
        return
    
    class_name = args[1].strip()
    class_obj = await create_class(class_name, message.from_user.id)
    
    if not class_obj:
        await message.answer(f"❌ Класс '{class_name}' уже существует.\n\nПрисоединитесь к нему:\n/join_class {class_name}")
        return
    
    await update_user_class(message.from_user.id, class_obj.id)
    await message.answer(
        f"✅ Класс '{class_name}' создан!\n\n"
        "Вы автоматически присоединились к классу.\n"
        "Теперь вы можете добавлять расписание и домашние задания.",
        reply_markup=get_main_keyboard()
    )

@router.message(Command("my_class"))
@router.message(F.text == "🏫 Мой класс")
async def cmd_my_class(message: Message):
    user = await get_user_by_telegram_id(message.from_user.id)
    
    if not user or not user.class_id:
        await message.answer("❌ Вы не состоите ни в одном классе.\n\nПрисоединитесь к классу:\n/join_class [название]")
        return
    
    from database.setup import get_class_by_id
    class_obj = await get_class_by_id(user.class_id)
    
    if not class_obj:
        await message.answer("❌ Класс не найден.")
        return
    
    await message.answer(
        f"🏫 <b>Ваш класс:</b> {class_obj.name}\n\n"
        f"Используйте кнопки меню для просмотра расписания и домашних заданий.",
        reply_markup=get_main_keyboard()
    )

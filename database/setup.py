from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from os import getenv
from .models import Base, User, Class, Schedule, Homework

DB_NAME = getenv("DB_NAME", "school_bot.db")
DATABASE_URL = f"sqlite+aiosqlite:///{DB_NAME}"

engine = create_async_engine(DATABASE_URL, echo=False)
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_session() -> AsyncSession:
    async with async_session_maker() as session:
        return session

# User operations
async def get_or_create_user(telegram_id: int, username: str = None, first_name: str = None):
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(telegram_id=telegram_id, username=username, first_name=first_name)
            session.add(user)
            await session.commit()
            await session.refresh(user)
        
        return user

async def get_user_by_telegram_id(telegram_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalar_one_or_none()

async def update_user_class(telegram_id: int, class_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.class_id = class_id
            await session.commit()
            return True
        return False

# Class operations
async def create_class(name: str, created_by: int):
    async with async_session_maker() as session:
        # Check if class already exists
        result = await session.execute(select(Class).where(Class.name == name))
        existing_class = result.scalar_one_or_none()
        if existing_class:
            return None
        
        new_class = Class(name=name, created_by=created_by)
        session.add(new_class)
        await session.commit()
        await session.refresh(new_class)
        return new_class

async def get_class_by_name(name: str):
    async with async_session_maker() as session:
        result = await session.execute(select(Class).where(Class.name == name))
        return result.scalar_one_or_none()

async def get_class_by_id(class_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(Class).where(Class.id == class_id))
        return result.scalar_one_or_none()

# Schedule operations
async def add_schedule(class_id: int, day_of_week: str, lesson_number: int, subject: str):
    async with async_session_maker() as session:
        # Check if schedule already exists
        result = await session.execute(
            select(Schedule).where(
                Schedule.class_id == class_id,
                Schedule.day_of_week == day_of_week,
                Schedule.lesson_number == lesson_number
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            return None
        
        schedule = Schedule(
            class_id=class_id,
            day_of_week=day_of_week,
            lesson_number=lesson_number,
            subject=subject
        )
        session.add(schedule)
        await session.commit()
        await session.refresh(schedule)
        return schedule

async def get_schedule_by_day(class_id: int, day_of_week: str):
    async with async_session_maker() as session:
        result = await session.execute(
            select(Schedule).where(
                Schedule.class_id == class_id,
                Schedule.day_of_week == day_of_week
            ).order_by(Schedule.lesson_number)
        )
        return result.scalars().all()

async def remove_schedule(class_id: int, day_of_week: str, lesson_number: int):
    async with async_session_maker() as session:
        result = await session.execute(
            select(Schedule).where(
                Schedule.class_id == class_id,
                Schedule.day_of_week == day_of_week,
                Schedule.lesson_number == lesson_number
            )
        )
        schedule = result.scalar_one_or_none()
        if schedule:
            await session.delete(schedule)
            await session.commit()
            return True
        return False

# Homework operations
async def add_homework(class_id: int, subject: str, task: str, deadline=None):
    async with async_session_maker() as session:
        homework = Homework(
            class_id=class_id,
            subject=subject,
            task=task,
            deadline=deadline
        )
        session.add(homework)
        await session.commit()
        await session.refresh(homework)
        return homework

async def get_homeworks(class_id: int):
    async with async_session_maker() as session:
        result = await session.execute(
            select(Homework).where(
                Homework.class_id == class_id,
                Homework.completed == False
            ).order_by(Homework.created_at.desc())
        )
        return result.scalars().all()

async def remove_homework(homework_id: int):
    async with async_session_maker() as session:
        result = await session.execute(select(Homework).where(Homework.id == homework_id))
        homework = result.scalar_one_or_none()
        if homework:
            await session.delete(homework)
            await session.commit()
            return True
        return False

async def remove_homework_by_subject(class_id: int, subject: str):
    async with async_session_maker() as session:
        result = await session.execute(
            select(Homework).where(
                Homework.class_id == class_id,
                Homework.subject == subject,
                Homework.completed == False
            )
        )
        homeworks = result.scalars().all()
        if homeworks:
            for hw in homeworks:
                await session.delete(hw)
            await session.commit()
            return True
        return False

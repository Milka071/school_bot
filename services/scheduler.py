from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from aiogram import Bot

scheduler = AsyncIOScheduler()

async def send_daily_schedule(bot: Bot):
    """Send daily schedule reminder at 7:00 AM"""
    from database.setup import async_session_maker
    from database.models import User, Class, Schedule
    from sqlalchemy import select
    
    async with async_session_maker() as session:
        # Get all users with classes
        result = await session.execute(
            select(User).where(User.class_id.isnot(None))
        )
        users = result.scalars().all()
        
        # Get current day
        today = datetime.now().weekday()
        days_en = {
            0: 'monday',
            1: 'tuesday',
            2: 'wednesday',
            3: 'thursday',
            4: 'friday',
            5: 'saturday',
            6: 'sunday'
        }
        
        days_ru = {
            'monday': 'Понедельник',
            'tuesday': 'Вторник',
            'wednesday': 'Среда',
            'thursday': 'Четверг',
            'friday': 'Пятница',
            'saturday': 'Суббота',
            'sunday': 'Воскресенье'
        }
        
        day_en = days_en[today]
        day_ru = days_ru[day_en]
        
        for user in users:
            # Get schedule for user's class
            schedule_result = await session.execute(
                select(Schedule).where(
                    Schedule.class_id == user.class_id,
                    Schedule.day_of_week == day_en
                ).order_by(Schedule.lesson_number)
            )
            schedules = schedule_result.scalars().all()
            
            if schedules:
                text = f"🔔 <b>Доброе утро!</b>\n\n📚 <b>Расписание на {day_ru}</b>\n\n"
                for lesson in schedules:
                    text += f"{lesson.lesson_number}. {lesson.subject}\n"
                
                try:
                    await bot.send_message(user.telegram_id, text)
                except Exception as e:
                    print(f"Failed to send message to {user.telegram_id}: {e}")

async def send_homework_reminder(bot: Bot):
    """Send homework reminder at 6:00 PM"""
    from database.setup import async_session_maker
    from database.models import User, Homework
    from sqlalchemy import select
    
    async with async_session_maker() as session:
        # Get all users with classes
        result = await session.execute(
            select(User).where(User.class_id.isnot(None))
        )
        users = result.scalars().all()
        
        for user in users:
            # Get homeworks for user's class
            hw_result = await session.execute(
                select(Homework).where(
                    Homework.class_id == user.class_id,
                    Homework.completed == False
                ).order_by(Homework.created_at.desc())
            )
            homeworks = hw_result.scalars().all()
            
            if homeworks:
                text = "🔔 <b>Напоминание о домашних заданиях</b>\n\n"
                for hw in homeworks:
                    text += f"📌 <b>{hw.subject}</b>\n{hw.task}\n"
                    if hw.deadline:
                        text += f"⏰ Срок: {hw.deadline.strftime('%d.%m.%Y')}\n"
                    text += "\n"
                
                try:
                    await bot.send_message(user.telegram_id, text)
                except Exception as e:
                    print(f"Failed to send message to {user.telegram_id}: {e}")

def start_scheduler(bot: Bot):
    """Start the scheduler with all jobs"""
    
    # Send daily schedule at 7:00 AM
    scheduler.add_job(
        send_daily_schedule,
        CronTrigger(hour=7, minute=0),
        args=[bot],
        id='daily_schedule',
        replace_existing=True
    )
    
    # Send homework reminder at 6:00 PM
    scheduler.add_job(
        send_homework_reminder,
        CronTrigger(hour=18, minute=0),
        args=[bot],
        id='homework_reminder',
        replace_existing=True
    )
    
    scheduler.start()
    print("Scheduler started successfully")

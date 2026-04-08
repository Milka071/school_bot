from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    class_obj = relationship("Class", back_populates="users")

class Class(Base):
    __tablename__ = 'classes'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    created_by = Column(Integer, ForeignKey('users.telegram_id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    users = relationship("User", back_populates="class_obj")
    schedules = relationship("Schedule", back_populates="class_obj", cascade="all, delete-orphan")
    homeworks = relationship("Homework", back_populates="class_obj", cascade="all, delete-orphan")

class Schedule(Base):
    __tablename__ = 'schedules'
    
    id = Column(Integer, primary_key=True)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=False)
    day_of_week = Column(String, nullable=False)  # monday, tuesday, etc.
    lesson_number = Column(Integer, nullable=False)
    subject = Column(String, nullable=False)
    
    class_obj = relationship("Class", back_populates="schedules")

class Homework(Base):
    __tablename__ = 'homeworks'
    
    id = Column(Integer, primary_key=True)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=False)
    subject = Column(String, nullable=False)
    task = Column(String, nullable=False)
    deadline = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed = Column(Boolean, default=False)
    
    class_obj = relationship("Class", back_populates="homeworks")

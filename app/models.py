from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, date, time
from typing import Optional, List
from enum import Enum


class EventType(str, Enum):
    ONE_OFF = "one_off"
    AD_HOC = "ad_hoc"
    COURSE = "course"


class RecurrenceFrequency(str, Enum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class Weekday(str, Enum):
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"


# Persistent models (stored in database)
class Instructor(SQLModel, table=True):
    __tablename__ = "instructors"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    email: str = Field(max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    phone: Optional[str] = Field(default=None, max_length=20)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    event_instructors: List["EventInstructor"] = Relationship(back_populates="instructor")


class Event(SQLModel, table=True):
    __tablename__ = "events"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    event_type: EventType = Field(default=EventType.ONE_OFF)
    capacity: int = Field(gt=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # One-off and Ad-hoc event fields
    event_date: Optional[date] = Field(default=None)
    start_time: Optional[time] = Field(default=None)
    end_time: Optional[time] = Field(default=None)

    # Course-specific fields
    number_of_lessons: Optional[int] = Field(default=None, gt=0)
    recurrence_frequency: Optional[RecurrenceFrequency] = Field(default=None)
    recurrence_weekday: Optional[Weekday] = Field(default=None)
    course_start_date: Optional[date] = Field(default=None)
    course_end_date: Optional[date] = Field(default=None)
    lesson_start_time: Optional[time] = Field(default=None)
    lesson_end_time: Optional[time] = Field(default=None)

    # Relationships
    event_instructors: List["EventInstructor"] = Relationship(back_populates="event")
    lessons: List["Lesson"] = Relationship(back_populates="event")
    bookings: List["Booking"] = Relationship(back_populates="event")


class EventInstructor(SQLModel, table=True):
    __tablename__ = "event_instructors"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: int = Field(foreign_key="events.id")
    instructor_id: int = Field(foreign_key="instructors.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    event: Event = Relationship(back_populates="event_instructors")
    instructor: Instructor = Relationship(back_populates="event_instructors")


class Lesson(SQLModel, table=True):
    __tablename__ = "lessons"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: int = Field(foreign_key="events.id")
    lesson_number: int = Field(gt=0)
    lesson_date: date
    start_time: time
    end_time: time
    is_cancelled: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    event: Event = Relationship(back_populates="lessons")
    lesson_bookings: List["LessonBooking"] = Relationship(back_populates="lesson")


class Customer(SQLModel, table=True):
    __tablename__ = "customers"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    email: str = Field(max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    phone: Optional[str] = Field(default=None, max_length=20)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    bookings: List["Booking"] = Relationship(back_populates="customer")
    lesson_bookings: List["LessonBooking"] = Relationship(back_populates="customer")


class Booking(SQLModel, table=True):
    __tablename__ = "bookings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: int = Field(foreign_key="events.id")
    customer_id: int = Field(foreign_key="customers.id")
    number_of_spots: int = Field(default=1, gt=0)
    booking_date: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = Field(default=None, max_length=500)

    # Relationships
    event: Event = Relationship(back_populates="bookings")
    customer: Customer = Relationship(back_populates="bookings")


class LessonBooking(SQLModel, table=True):
    __tablename__ = "lesson_bookings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    lesson_id: int = Field(foreign_key="lessons.id")
    customer_id: int = Field(foreign_key="customers.id")
    number_of_spots: int = Field(default=1, gt=0)
    booking_date: datetime = Field(default_factory=datetime.utcnow)
    is_attended: bool = Field(default=False)
    notes: Optional[str] = Field(default=None, max_length=500)

    # Relationships
    lesson: Lesson = Relationship(back_populates="lesson_bookings")
    customer: Customer = Relationship(back_populates="lesson_bookings")


# Non-persistent schemas (for validation, forms, API requests/responses)
class InstructorCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    email: str = Field(max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)


class InstructorUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    is_active: Optional[bool] = Field(default=None)


class EventCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    event_type: EventType
    capacity: int = Field(gt=0)
    instructor_ids: List[int] = Field(default=[])

    # One-off and Ad-hoc event fields
    event_date: Optional[date] = Field(default=None)
    start_time: Optional[time] = Field(default=None)
    end_time: Optional[time] = Field(default=None)

    # Course-specific fields
    number_of_lessons: Optional[int] = Field(default=None, gt=0)
    recurrence_frequency: Optional[RecurrenceFrequency] = Field(default=None)
    recurrence_weekday: Optional[Weekday] = Field(default=None)
    course_start_date: Optional[date] = Field(default=None)
    course_end_date: Optional[date] = Field(default=None)
    lesson_start_time: Optional[time] = Field(default=None)
    lesson_end_time: Optional[time] = Field(default=None)


class EventUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    capacity: Optional[int] = Field(default=None, gt=0)
    instructor_ids: Optional[List[int]] = Field(default=None)

    # One-off and Ad-hoc event fields
    event_date: Optional[date] = Field(default=None)
    start_time: Optional[time] = Field(default=None)
    end_time: Optional[time] = Field(default=None)

    # Course-specific fields
    number_of_lessons: Optional[int] = Field(default=None, gt=0)
    recurrence_frequency: Optional[RecurrenceFrequency] = Field(default=None)
    recurrence_weekday: Optional[Weekday] = Field(default=None)
    course_start_date: Optional[date] = Field(default=None)
    course_end_date: Optional[date] = Field(default=None)
    lesson_start_time: Optional[time] = Field(default=None)
    lesson_end_time: Optional[time] = Field(default=None)


class CustomerCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    email: str = Field(max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)


class CustomerUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)


class BookingCreate(SQLModel, table=False):
    event_id: int
    customer_id: int
    number_of_spots: int = Field(default=1, gt=0)
    notes: Optional[str] = Field(default=None, max_length=500)


class LessonBookingCreate(SQLModel, table=False):
    lesson_id: int
    customer_id: int
    number_of_spots: int = Field(default=1, gt=0)
    notes: Optional[str] = Field(default=None, max_length=500)


class LessonUpdate(SQLModel, table=False):
    lesson_date: Optional[date] = Field(default=None)
    start_time: Optional[time] = Field(default=None)
    end_time: Optional[time] = Field(default=None)
    is_cancelled: Optional[bool] = Field(default=None)

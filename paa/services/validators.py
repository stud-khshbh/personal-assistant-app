import re
from datetime import date, datetime, time

from paa.config import MIN_PASSWORD_LENGTH
from paa.errors import ValidationError

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_RE = re.compile(r"^\+?[0-9 ()-]{7,20}$")


def validate_name(name: str) -> str:
    name = (name or "").strip()
    if not name:
        raise ValidationError("name", "Name is required")
    return name


def validate_email(email: str) -> str:
    email = (email or "").strip().lower()
    if not email:
        raise ValidationError("email", "Email is required")
    if not _EMAIL_RE.match(email):
        raise ValidationError("email", "Email format is invalid")
    return email


def validate_password(password: str, field: str = "password") -> str:
    if not password:
        raise ValidationError(field, "Password is required")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(field, f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    return password


def validate_phone(phone: str) -> str:
    phone = (phone or "").strip()
    if phone and not _PHONE_RE.match(phone):
        raise ValidationError("phone", "Phone number format is invalid")
    return phone


def parse_date(text: str, field: str = "date") -> date:
    if not (text or "").strip():
        raise ValidationError(field, "Date is required")
    try:
        return datetime.strptime((text or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(field, "Date must be in the format YYYY-MM-DD")


def parse_time(text: str, field: str = "time") -> time:
    if not (text or "").strip():
        raise ValidationError(field, "Time is required")
    try:
        return datetime.strptime(text.strip(), "%H:%M").time()
    except ValueError:
        raise ValidationError(field, "Time must be in the format HH:MM")


def parse_int(value, field: str) -> int:
    try:
        return int(str(value).strip())
    except ValueError:
        raise ValidationError(field, "Must be a whole number")

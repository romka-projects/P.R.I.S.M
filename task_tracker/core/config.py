from core.models import (
    RECURRENCE_DAILY,
    RECURRENCE_MONTHLY,
    RECURRENCE_NONE,
    RECURRENCE_WEEKLY,
)

DAY_NAMES = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"]

RECURRENCE_OPTIONS = (
    ("Una volta", RECURRENCE_NONE),
    ("Ogni giorno", RECURRENCE_DAILY),
    ("Ogni settimana", RECURRENCE_WEEKLY),
    ("Ogni mese", RECURRENCE_MONTHLY),
)

RECURRENCE_LABELS = {
    RECURRENCE_DAILY: "Ogni giorno",
    RECURRENCE_WEEKLY: "Ogni settimana",
    RECURRENCE_MONTHLY: "Ogni mese",
}

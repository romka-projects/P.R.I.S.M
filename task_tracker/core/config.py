DAY_NAMES = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"]

DAY_ACCENTS = [
    "#8b5cf6",
    "#3b82f6",
    "#06b6d4",
    "#14b8a6",
    "#facc15",
    "#f97316",
    "#ec4899",
]

RECURRENCE_NONE = ""
RECURRENCE_DAILY = "daily"
RECURRENCE_WEEKLY = "weekly"
RECURRENCE_MONTHLY = "monthly"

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

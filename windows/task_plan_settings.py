import json


class TaskPlanSettings:
    """Persists and validates the task-plan window preferences."""

    KEY = "task_plan_options"

    def __init__(self, repository, horizon_options, mode_steps):
        self.repository = repository
        self.horizon_options = horizon_options
        self.mode_steps = mode_steps
        self.values = self._load()

    def _load(self):
        raw_settings = self.repository.get(self.KEY, "")
        if not raw_settings:
            return {}
        try:
            settings = json.loads(raw_settings)
        except (TypeError, ValueError):
            return {}
        return settings if isinstance(settings, dict) else {}

    @property
    def has_exam_selection(self):
        return "selected_exam_ids" in self.values

    def horizon_label(self):
        default = "Prossimi 90 giorni"
        label = self.values.get("horizon_label", default)
        return label if label in self.horizon_options else default

    def mode(self):
        default = "Completo"
        mode = self.values.get("mode", default)
        return mode if mode in self.mode_steps else default

    def exam_ids(self):
        return self._valid_ints(self.values.get("selected_exam_ids", ()))

    def step_offsets(self):
        allowed = set(self.mode_steps["Completo"])
        raw_offsets = self.values.get("step_offsets", allowed)
        return self._valid_ints(raw_offsets) & allowed

    def include_short_plan(self):
        return bool(self.values.get("include_short_plan", True))

    def difficulty(self):
        value = self.values.get("difficulty", "Normale")
        return value if value in ("Leggera", "Normale", "Intensa") else "Normale"

    def max_tasks_per_day(self):
        try:
            return min(10, max(1, int(self.values.get("max_tasks_per_day", 4))))
        except (TypeError, ValueError):
            return 4

    def excluded_weekdays(self):
        return self._valid_ints(self.values.get("excluded_weekdays", ())) & set(range(7))

    def save(self, values):
        self.values = dict(values)
        self.repository.set(self.KEY, json.dumps(self.values))

    @staticmethod
    def _valid_ints(values):
        result = set()
        for value in values:
            try:
                result.add(int(value))
            except (TypeError, ValueError):
                continue
        return result

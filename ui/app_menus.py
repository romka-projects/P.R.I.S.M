from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QMenu, QWidget


class ModernMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(parent if isinstance(parent, QWidget) else None)

    def add_command(self, label, command, shortcut=None):
        action = self.addAction(label)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(command)
        return action

    def add_separator(self):
        return self.addSeparator()

    def post(self, x, y):
        self.exec(QPoint(int(x), int(y)))


class AppMenus:
    def __init__(
        self,
        root,
        exam_controller,
        study_plan_controller,
        window_coordinator=None,
        refresh_coordinator=None,
        data_controller=None,
    ):
        self.root = root
        self.actions = {}
        self.menu_bar = None

        self.table_menu = self.create_menu(root)
        self.table_menu.add_command(
            "Segna intero esame come superato",
            exam_controller.mark_selected_done,
        )
        self.table_menu.add_command(
            "Aggiungi alla previsione",
            exam_controller.add_selected_to_forecast,
        )
        self.table_menu.add_command(
            "Rimuovi dalla previsione",
            exam_controller.remove_selected_from_forecast,
        )
        self.table_menu.add_command(
            "Rimuovi tutti dalla previsione",
            exam_controller.clear_all_forecast,
        )
        self.table_menu.add_separator()
        self.table_menu.add_command(
            "Rimuovi tutti i suoi appelli",
            exam_controller.delete_selected_exams,
        )

        self.exam_date_menu = self.create_menu(root)
        self.exam_date_menu.add_command(
            "Modifica questa data",
            exam_controller.prepare_date_edit,
        )
        self.exam_date_menu.add_command(
            "Aggiungi esame alla previsione",
            exam_controller.add_selected_to_forecast,
        )
        self.exam_date_menu.add_command(
            "Rimuovi esame dalla previsione",
            exam_controller.remove_selected_from_forecast,
        )
        self.exam_date_menu.add_command(
            "Rimuovi tutti gli esami dalla previsione",
            exam_controller.clear_all_forecast,
        )
        self.exam_date_menu.add_separator()
        self.exam_date_menu.add_command(
            "Cancella questa data",
            exam_controller.delete_selected_date,
        )

        self.study_menu = self.create_menu(root)
        self.study_menu.add_command(
            "Aggiungi data d'appello",
            study_plan_controller.add_selected_to_input,
        )
        self.study_menu.add_command(
            "Segna direttamente come superato",
            study_plan_controller.mark_selected_done,
        )
        self.study_menu.add_separator()
        self.study_menu.add_command(
            "Aggiungi alla previsione",
            study_plan_controller.add_selected_to_forecast,
        )
        self.study_menu.add_command(
            "Rimuovi dalla previsione",
            study_plan_controller.remove_selected_from_forecast,
        )
        self.study_menu.add_command(
            "Rimuovi tutti dalla previsione",
            study_plan_controller.clear_all_forecast,
        )

        if hasattr(root, "menuBar") and (
            window_coordinator or refresh_coordinator or data_controller
        ):
            self._build_menu_bar(
                window_coordinator,
                refresh_coordinator,
                data_controller,
            )

    def create_menu(self, root):
        return ModernMenu(root)

    def _register_action(self, key, menu, label, callback, shortcut):
        action = QAction(label, self.root)
        action.setShortcut(QKeySequence(shortcut))
        action.setShortcutContext(Qt.ShortcutContext.ApplicationShortcut)
        action.setShortcutVisibleInContextMenu(True)
        action.triggered.connect(lambda _checked=False: callback())
        menu.addAction(action)
        self.root.addAction(action)
        self.actions[key] = action
        return action

    def _build_menu_bar(self, window_coordinator, refresh_coordinator, data_controller):
        self.menu_bar = self.root.menuBar()

        data_menu = self.menu_bar.addMenu("Dati")
        if data_controller is not None:
            self._register_action(
                "backup",
                data_menu,
                "Backup rapido database",
                data_controller.create_quick_backup,
                "Ctrl+B",
            )
            self._register_action(
                "export_db",
                data_menu,
                "Esporta database...",
                data_controller.export_database,
                "Ctrl+E",
            )
            self._register_action(
                "import_db",
                data_menu,
                "Importa database...",
                data_controller.import_database,
                "Ctrl+I",
            )
        if refresh_coordinator is not None:
            if data_controller is not None:
                data_menu.addSeparator()
            self._register_action(
                "refresh",
                data_menu,
                "Aggiorna dati",
                refresh_coordinator.update_table,
                "F5",
            )

        if window_coordinator is not None:
            nav_menu = self.menu_bar.addMenu("Navigazione")
            self._register_action(
                "new_exam",
                nav_menu,
                "Nuovo esame / Gestione Esami",
                window_coordinator.open_new_exam,
                "Ctrl+N",
            )
            self._register_action(
                "task_tracker",
                nav_menu,
                "Nuova task / Task Tracker",
                window_coordinator.open_task_tracker,
                "Ctrl+T",
            )
            nav_menu.addSeparator()
            self._register_action(
                "study_plan",
                nav_menu,
                "Piano di Studi",
                window_coordinator.open_study_plan,
                "Ctrl+P",
            )
            self._register_action(
                "task_plan",
                nav_menu,
                "Piano Task",
                window_coordinator.open_task_plan,
                "Ctrl+Shift+P",
            )
            self._register_action(
                "calendar",
                nav_menu,
                "Calendario",
                window_coordinator.open_calendar,
                "Ctrl+K",
            )
            self._register_action(
                "statistics",
                nav_menu,
                "Statistiche",
                window_coordinator.open_statistics,
                "Ctrl+Shift+S",
            )

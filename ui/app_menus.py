from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QMenu, QWidget

from ui.app_theme import AppTheme


class ModernMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(parent if isinstance(parent, QWidget) else None)

    def add_command(self, label, command):
        action = self.addAction(label)
        action.triggered.connect(command)
        return action

    def add_separator(self):
        return self.addSeparator()

    def post(self, x, y):
        self.exec(QPoint(int(x), int(y)))


class AppMenus:
    def __init__(self, root, exam_controller, study_plan_controller):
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

    def create_menu(self, root):
        menu = ModernMenu(root)
        return menu

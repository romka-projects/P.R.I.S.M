import ast
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class ApplicationArchitectureTests(unittest.TestCase):
    def test_exam_app_only_contains_bootstrap_and_lifecycle_methods(self):
        source_path = PROJECT_ROOT / "app" / "exam_app.py"
        tree = ast.parse(source_path.read_text(encoding="utf-8-sig"))
        exam_app = next(
            node
            for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "ExamApp"
        )
        methods = {
            node.name for node in exam_app.body if isinstance(node, ast.FunctionDef)
        }

        self.assertEqual(
            methods,
            {"__init__", "configure_home_window", "run", "on_closing"},
        )
        self.assertLessEqual(len(source_path.read_text(encoding="utf-8-sig").splitlines()), 100)

    def test_feature_windows_are_separate_components(self):
        expected = {
            "calendar_window.py": "CalendarWindow",
            "statistics_window.py": "StatisticsWindow",
        }
        for file_name, class_name in expected.items():
            source = (PROJECT_ROOT / "windows" / file_name).read_text(encoding="utf-8-sig")
            tree = ast.parse(source)
            self.assertIn(
                class_name,
                {node.name for node in tree.body if isinstance(node, ast.ClassDef)},
            )

    def test_dedicated_application_components_exist(self):
        expected_classes = {
            "exam_controller.py": "ExamController",
            "study_plan_controller.py": "StudyPlanController",
            "window_coordinator.py": "WindowCoordinator",
            "refresh_coordinator.py": "RefreshCoordinator",
        }

        for file_name, class_name in expected_classes.items():
            source = (PROJECT_ROOT / "app" / file_name).read_text(
                encoding="utf-8-sig"
            )
            tree = ast.parse(source)
            classes = {
                node.name for node in tree.body if isinstance(node, ast.ClassDef)
            }
            self.assertIn(class_name, classes)

    def test_task_plan_window_delegates_settings_and_preview(self):
        expected_classes = {
            "task_plan_settings.py": "TaskPlanSettings",
            "task_plan_preview.py": "TaskPlanPreview",
        }

        for file_name, class_name in expected_classes.items():
            source = (PROJECT_ROOT / "windows" / file_name).read_text(encoding="utf-8-sig")
            tree = ast.parse(source)
            classes = {node.name for node in tree.body if isinstance(node, ast.ClassDef)}
            self.assertIn(class_name, classes)


if __name__ == "__main__":
    unittest.main()

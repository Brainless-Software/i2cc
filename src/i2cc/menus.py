from functools import partial

from PySide6.QtWidgets import QMenu, QMenuBar, QWidget
from pytide6 import Menu

from i2cc.app import App
from i2cc.dongles.dongle_selector_dialog import select_dongle
from i2cc.find_actions_dialog import FindActionDialog
from i2cc.gui_tools import AboutDialog
from i2cc.project.projects_gui import (
    DeleteProjectDialog,
    DownloadProjectDialog,
    DownloadProjectFromURLDialog,
    NewProjectDialog,
    OpenProjectDialog,
    RenameProjectDialog,
    SaveAsProjectDialog,
)
from i2cc.settings_dialog import SettingsDialog


class FileMenu(QMenu):
    def __init__(self, parent: QMenuBar, app: App):
        super().__init__("&File", parent)

        def show_settings_window():
            pass

        def delete_project():
            if app.project.name == "default":
                app.show_error(f"Project [{app.project.name}] cannot be deleted.")
                app.update_project_selector_current_project(app.project.name)
            else:
                DeleteProjectDialog(app, app.project.name).exec()

        self.addAction("&New Project", lambda: NewProjectDialog(app).exec())
        self.addAction("&Save Project As", lambda: SaveAsProjectDialog(app).exec())
        self.addAction("&Rename Project", lambda: RenameProjectDialog.show_dialog(app))
        self.addAction("&Open Project", lambda: OpenProjectDialog(app).exec())
        self.addAction("&Delete Project", delete_project)
        self.addSeparator()
        self.addAction("E&xport Project to File", app.export_project)
        self.addAction("&Import Project from File", app.import_project)
        self.addSeparator()
        self.addAction("Do&wnload Official Project", lambda: DownloadProjectDialog(app).exec())
        self.addAction("Download Project from &URL", lambda: DownloadProjectFromURLDialog(app).exec())
        self.addSeparator()
        self.addAction("Export regList to file", app.export_regList)
        self.addAction("Import regList from file", app.import_regList)
        self.addSeparator()
        self.addAction("&Clear history", app.clear_history)
        self.addSeparator()
        self.addAction("S&ettings", lambda: SettingsDialog(app).exec())
        self.addSeparator()
        self.addAction("&Quit", lambda: app.exit_application[0]())


class DongleMenu(QMenu):
    def __init__(self, parent: QMenuBar, app: App):
        super().__init__("&Dongle", parent)
        self.addAction("&Connect", partial(select_dongle, app))
        self.addAction("&Reset Dongle", app.reset_i2c_master)


class ViewMenu(QMenu):
    def __init__(self, parent: QMenuBar, app: App):
        super().__init__("&View", parent)
        results_panel_action = self.addAction("&Generic Results Panel")
        results_panel_action.setCheckable(True)
        results_panel_action.setChecked(app.persistence.state.get_value("results_panel_visible", True))
        results_panel_action.toggled.connect(app.set_results_panel_visible)

        commands_panel_action = self.addAction("&Register Commands Panel")
        commands_panel_action.setCheckable(True)
        value = app.persistence.state.get_value("commands_panel_visible", True)
        commands_panel_action.setChecked(value)
        commands_panel_action.toggled.connect(app.set_commands_panel_visible)


class MainMenuBar(QMenuBar):
    def __init__(self, app: App, dialogs_parent: QWidget) -> None:
        super().__init__(dialogs_parent)
        self.addMenu(FileMenu(self, app))
        self.addMenu(DongleMenu(self, app))
        self.addMenu(ViewMenu(self, app))
        self.addMenu(
            Menu(
                "&Help",
                parent=self,
                actions=[
                    (
                        "Find Action... Ctrl+Shift+A",
                        lambda: FindActionDialog(app).exec(),
                    ),
                    ("&About", lambda: AboutDialog().exec()),
                ],
            )
        )

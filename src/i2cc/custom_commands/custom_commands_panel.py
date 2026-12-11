import traceback
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any

from PySide6 import QtCore
from PySide6.QtCore import QByteArray, QModelIndex, QPersistentModelIndex, Qt
from PySide6.QtGui import QAction, QKeyEvent, QKeySequence, QTextCursor
from PySide6.QtWidgets import QLabel, QMessageBox, QTextEdit
from pytide6 import Dialog, HBoxPanel, Label, Menu, Splitter, VBoxLayout, VBoxPanel, W
from qppte import QPythonPlainTextEdit

from i2cc.app import App
from i2cc.custom_commands.custom_command_editor import CustomCommandsEditor
from i2cc.custom_commands.custom_command_runner import CommandRunner
from i2cc.gui_tools import (
    InTableSearchField,
    ListTableView,
    ModalMessageDialog,
    ReactiveActionLabelWithMenu,
    TableModelAllSelectableAndEnabled,
    TableModelWithFilterAction,
    TableModelWithOneColumn,
    XButton,
    apply_filter_to_text,
)
from i2cc.project.project import CustomCommand

title_labels_css = "background-color: #404040; color: white; font-weight: bold;"


@dataclass
class CommandLabelAndId:
    label: str
    id: str


class CommandsListModel(TableModelWithOneColumn, TableModelAllSelectableAndEnabled, TableModelWithFilterAction):
    def __init__(self, app: App, code_preview_widget: QPythonPlainTextEdit | None):
        super().__init__()
        self.app = app
        self.code_preview_widget = code_preview_widget
        self.commands_to_display: list[CommandLabelAndId] = self.mk_commands_to_display()

    def update_based_on_command_table_selection_change(
        self, selection: QtCore.QItemSelection, _: QtCore.QItemSelection
    ):
        selected_indexes = selection.indexes()
        if selected_indexes == []:
            if self.code_preview_widget is not None:
                self.code_preview_widget.clear()
        else:
            selected_row = selected_indexes[0].row()
            cmd = self.app.project.get_custom_command_by_label(self.commands_to_display[selected_row].id)
            if cmd is not None and self.code_preview_widget is not None:
                self.code_preview_widget.setPlainText(cmd.source_code)

    def mk_commands_to_display(self) -> list[CommandLabelAndId]:
        return [CommandLabelAndId(c.label, c.label) for c in self.app.project.commands]

    def regenerate_commands_to_display(self):
        self.commands_to_display = self.mk_commands_to_display()

    def headerData(self, section, orientation, /, role=...) -> Any:
        if role == Qt.ItemDataRole.DisplayRole:
            return None
        else:
            return super().headerData(section, orientation, role)

    def rowCount(self, /, parent: QModelIndex | QPersistentModelIndex = ...) -> int:
        return len(self.commands_to_display)

    def data(self, index: QModelIndex | QPersistentModelIndex, /, role: int = ...) -> Any:
        if index.isValid() and role == Qt.ItemDataRole.DisplayRole:
            cmd = self.commands_to_display[index.row()]
            return cmd.label if index.column() == 0 else None
        else:
            return None

    def apply_filter(self, filter_text: str, post_filter_action: Callable[[], Any]):
        char_filter = list(filter_text)
        self.beginResetModel()
        try:
            self.commands_to_display.clear()
            commands_to_display_input = self.mk_commands_to_display()

            if char_filter == []:
                self.commands_to_display = commands_to_display_input
            else:
                for command in commands_to_display_input:
                    new_command_label = apply_filter_to_text(char_filter, command.label)
                    if new_command_label is not None:
                        self.commands_to_display.append(CommandLabelAndId(new_command_label, command.label))
        finally:
            self.endResetModel()
            post_filter_action()


class ResultsText(QTextEdit):
    def __init__(self, app: App):
        super().__init__()
        self.app = app
        self.app.stdout_capture_panel = lambda: self
        self.setPlainText(self.app.project.get_saved_captured_stdout())

    def append(self, text: str, /) -> None:
        super().append(text)
        # following ensures that we auto-scroll to the bottom of the textedit area when new text is added
        self.moveCursor(QTextCursor.MoveOperation.End)
        self.ensureCursorVisible()


class CustomCommandsAction(Enum):
    EDIT = auto()
    EXECUTE = auto()


class CustomCommandsDialog(Dialog):
    def __init__(self, app: App, windowTitle: str, action: CustomCommandsAction):
        super().__init__(app.main_window, windowTitle=windowTitle)
        self.app = app
        self.action = action
        self.resize(self.fontMetrics().height() * 25, self.fontMetrics().averageCharWidth() * 80)

        commands_table_model = CommandsListModel(app, code_preview_widget=None)
        self.commands_table = ListTableView(
            table_model=commands_table_model,
            pass_key_press_event=self.pass_key_press_event,
            on_double_clicked=lambda _: self.act(),
            hide_horizontal_header=True,
        )

        self.search_field = InTableSearchField(
            table_view=self.commands_table,
            on_key_enter=lambda _: self.act(),
            close_action=lambda: None,
        )

        self.setLayout(
            VBoxLayout(
                [
                    HBoxPanel([W(self.search_field, stretch=1)], margins=0),
                    W(self.commands_table, stretch=1),
                    HBoxPanel(
                        [W(stretch=1), XButton("OK", on_clicked=self.close), XButton("Cancel", on_clicked=self.close)],
                        margins=0,
                    ),
                ],
                margins=0,
            )
        )

    def pass_key_press_event(self) -> Callable[[QKeyEvent], None]:
        def key_pressed(event: QKeyEvent) -> None:
            match event.key():
                case Qt.Key.Key_Return | Qt.Key.Key_Enter:
                    self.act()
                    return
                case _:
                    self.search_field.keyPressEvent(event)

        return key_pressed

    def act(self):
        match self.action:
            case CustomCommandsAction.EDIT:
                self.close()
                edit_selected_command(self.app, self.commands_table)
            case CustomCommandsAction.EXECUTE:
                self.close()
                eval_selected_command(self.app, self.commands_table)


def edit_selected_command(app: App, commands_table: ListTableView):
    match get_selected_command(app, commands_table):
        case (cmd, _):
            for e in app.command_editors.values():
                if e.original_cmd is not None and e.original_cmd.label == cmd.label:
                    e.showNormal()
                    e.raise_()
                    e.activateWindow()
                    return

            CustomCommandsEditor(app, cmd).show()


def get_selected_command(app: App, commands_table: ListTableView) -> tuple[CustomCommand, int] | None:
    selected_row = commands_table.get_selected_row()
    if selected_row == -1:
        return None
    else:
        label = commands_table.table_model.commands_to_display[selected_row].id
        return app.project.get_custom_command_by_label(label), selected_row


def eval_selected_command(app: App, commands_table: ListTableView):
    selected_indexes: list[QModelIndex] = commands_table.selectedIndexes()
    if selected_indexes is None or len(selected_indexes) == 0:
        return
    try:
        selected_row = selected_indexes[0].row()

        command_label = commands_table.table_model.commands_to_display[selected_row].id
        cmd: CustomCommand | None = app.project.get_custom_command_by_label(command_label)
        if cmd is not None:
            CommandRunner(app).run_command(cmd)
    except Exception as ex:
        if isinstance(ex, ValueError):
            app.show_error(str(ex))
        else:
            tb_lines = traceback.format_exception(type(ex), ex, ex.__traceback__)
            x = "".join(tb_lines[2:])
            app.show_error(str(x))


class CustomCommandsPanel(VBoxPanel):
    def __init__(self, app: App):
        super().__init__(background_color=App.colors.background_common, margins=(7, 7, 7, 0))
        self.app = app
        self.app.request_commands_reload = self.request_commands_reload

        self._code_preview_widget = QPythonPlainTextEdit(
            app.main_window, settings=app.get_code_editor_settings(), readOnly=True
        )

        app.set_code_settings = lambda settings: settings.apply(self.code_preview_widget)
        commands_table_model = CommandsListModel(app, self.code_preview_widget)
        self.commands_table = ListTableView(
            table_model=commands_table_model,
            pass_key_press_event=self.pass_key_press_event,
            on_double_clicked=self.on_commands_table_double_clicked,
            hide_horizontal_header=True,
        )
        self.commands_table.selectionModel().selectionChanged.connect(
            commands_table_model.update_based_on_command_table_selection_change
        )

        action = QAction("Edit", self)
        action.setShortcut(QtCore.QKeyCombination(QtCore.Qt.KeyboardModifier.ControlModifier, Qt.Key.Key_E))
        action.triggered.connect(self.edit_selected_command)
        self.addAction(action)

        action = QAction("New", self)
        action.setShortcut(QtCore.QKeyCombination(QtCore.Qt.KeyboardModifier.ControlModifier, Qt.Key.Key_N))
        action.triggered.connect(self.define_new_command)
        self.addAction(action)

        action = QAction("Delete", self)
        action.setShortcut(QtCore.QKeyCombination(QtCore.Qt.KeyboardModifier.NoModifier, Qt.Key.Key_Delete))
        action.triggered.connect(self.delete_selected_command)
        self.addAction(action)

        self.context_menu = Menu(
            parent=self,
            actions=[
                ("Run", self.eval_selected_command),
                Menu.Separator,
                ("New", self.define_new_command),
                ("Edit", self.edit_selected_command),
                ("Delete", self.delete_selected_command),
            ],
        )

        self.context_menu.actions()[0].setShortcutVisibleInContextMenu(True)
        self.context_menu.actions()[0].setShortcut(QKeySequence("Enter"))

        self.context_menu.actions()[2].setShortcutVisibleInContextMenu(True)
        self.context_menu.actions()[2].setShortcut(QKeySequence("Ctrl+N"))

        self.context_menu.actions()[3].setShortcutVisibleInContextMenu(True)
        self.context_menu.actions()[3].setShortcut(QKeySequence("Ctrl+E"))

        self.context_menu.actions()[4].setShortcutVisibleInContextMenu(True)
        self.context_menu.actions()[4].setShortcut(QKeySequence("Delete"))

        self.commands_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.commands_table.customContextMenuRequested.connect(
            lambda pos: self.context_menu.popup(self.commands_table.viewport().mapToGlobal(pos))
        )

        self.results_text = ResultsText(app)
        self.app.append_custom_commands_log_stdout = self.results_text.append

        self.search_field = InTableSearchField(
            table_view=self.commands_table,
            on_key_enter=lambda _: self.eval_selected_command(),
            close_action=lambda: None,
        )

        code_preview_panel = VBoxPanel(
            [
                HBoxPanel(
                    [(Label(" Command Code ", css=title_labels_css)), W(stretch=1)],
                    margins=0,
                ),
                self.code_preview_widget,
            ],
            margins=(0, 0, 0, 10),
            spacing=0,
        )
        self.results_and_preview_splitter = Splitter(
            Qt.Orientation.Vertical,
            childrenCollapsible=False,
            handleWidth=3,
            widgets=[
                code_preview_panel,
                VBoxPanel(
                    [
                        HBoxPanel(
                            [(Label(" Output Console ", css=title_labels_css)), W(stretch=1)],
                            margins=0,
                        ),
                        self.results_text,
                    ],
                    margins=0,
                    spacing=0,
                ),
            ],
            margins=0,
        )
        self.custom_commands_main_splitter = Splitter(
            Qt.Orientation.Horizontal,
            childrenCollapsible=False,
            handleWidth=8,
            widgets=[
                VBoxPanel(
                    [
                        HBoxPanel(
                            [(Label(" Commands/Actions ", css=title_labels_css)), W(stretch=1)],
                            margins=0,
                        ),
                        self.commands_table,
                    ],
                    margins=0,
                    spacing=0,
                ),
                self.results_and_preview_splitter,
            ],
        )

        button_new_command = XButton("Define new command", on_clicked=self.define_new_command)
        button_edit_command = XButton("Edit selected command", on_clicked=self.edit_selected_command)
        button_delete_command = XButton("Delete selected command", on_clicked=self.delete_selected_command)
        button_run_command = XButton("Run command", on_clicked=self.eval_selected_command)

        def set_buttons_visible(visible: bool) -> None:
            button_new_command.setVisible(visible)
            button_edit_command.setVisible(visible)
            button_delete_command.setVisible(visible)
            button_run_command.setVisible(visible)
            self.app.persistence.state.set_value("commands_buttons_show", visible)

        config_label = ReactiveActionLabelWithMenu()
        show_buttons_action = config_label.addMenuAction("Show buttons")
        show_buttons_action.setCheckable(True)
        show_commands_buttons = self.app.persistence.state.get_value("commands_buttons_show", True)
        set_buttons_visible(show_commands_buttons)
        show_buttons_action.setChecked(show_commands_buttons)
        show_buttons_action.triggered.connect(set_buttons_visible)

        show_code_preview_action = config_label.addMenuAction("Show command code")
        show_code_preview_action.setCheckable(True)
        show_code_preview = self.app.persistence.state.get_value("code_preview_show", True)
        show_code_preview_action.setChecked(show_code_preview)
        code_preview_panel.setVisible(show_code_preview)

        def show_code_preview_callback():
            is_checked = show_code_preview_action.isChecked()
            self.app.persistence.state.set_value("code_preview_show", is_checked)
            code_preview_panel.setVisible(is_checked)

        show_code_preview_action.triggered.connect(show_code_preview_callback)

        self.withWidgets(
            HBoxPanel(
                widgets=[
                    button_new_command,
                    button_edit_command,
                    button_delete_command,
                    QLabel("        "),
                    button_run_command,
                    W(stretch=1),
                    config_label,
                ],
                margins=0,
            ),
            self.search_field,
            W(self.custom_commands_main_splitter, stretch=2),
        )

    @property
    def code_preview_widget(self) -> QPythonPlainTextEdit:
        return self._code_preview_widget

    def pass_key_press_event(self) -> Callable[[QKeyEvent], None]:
        def key_pressed(event: QKeyEvent) -> None:
            match event.key():
                case Qt.Key.Key_Return | Qt.Key.Key_Enter:
                    eval_selected_command(self.app, self.commands_table)
                case Qt.Key.Key_Delete:
                    self.delete_selected_command()
                case _:
                    self.search_field.keyPressEvent(event)

        return key_pressed

    def eval_selected_command(self):
        eval_selected_command(self.app, self.commands_table)

    def on_commands_table_double_clicked(self, _: QModelIndex):
        eval_selected_command(self.app, self.commands_table)

    def define_new_command(self):
        CustomCommandsEditor(self.app, cmd=None, new_command=True).show()

    def delete_selected_command(self):
        match get_selected_command(self.app, self.commands_table):
            case (cmd, row):
                ret = ModalMessageDialog.question(
                    self.app.main_window,
                    "Delete custom command?",
                    "Please confirm that you want to delete this command?",
                )
                if ret == QMessageBox.StandardButton.Yes:
                    try:
                        self.commands_table.table_model.beginResetModel()
                        self.app.project.delete_custom_command(cmd.label)
                        self.commands_table.table_model.regenerate_commands_to_display()
                    finally:
                        self.commands_table.table_model.endResetModel()
                    self.commands_table.selectRow(min(self.commands_table.table_model.rowCount() - 1, row))

    def edit_selected_command(self):
        edit_selected_command(self.app, self.commands_table)

    def request_commands_reload(self, keep_selection: bool):
        self.code_preview_widget.clear()
        selected_row = self.commands_table.get_selected_row()
        try:
            self.commands_table.table_model.beginResetModel()
            self.commands_table.table_model.regenerate_commands_to_display()
        finally:
            self.commands_table.table_model.endResetModel()
        if keep_selection:
            self.commands_table.selectRow(selected_row)
        else:
            # keep_selection is False when project just opens, for example when we are switching between projects
            # or on start up when previously opened project is loaded. Thus, we use this flag to see if there is a
            # command called __start__ and if it does, then evaluate it.
            self.search_field.clear()
            for row, c in enumerate(self.commands_table.table_model.commands_to_display):
                if c.id == "__start__":
                    self.commands_table.selectRow(row)
                    eval_selected_command(self.app, self.commands_table)
                    return

    def save_state(self):
        self.app.persistence.state.set_value(
            "custom_commands_main_splitter_state",
            self.custom_commands_main_splitter.saveState()
            .toBase64(QByteArray.Base64Option.Base64Encoding)
            .data()
            .decode("utf-8"),
        )

        self.app.persistence.state.set_value(
            "results_and_preview_splitter_state",
            self.results_and_preview_splitter.saveState()
            .toBase64(QByteArray.Base64Option.Base64Encoding)
            .data()
            .decode("utf-8"),
        )

    def restore(self):
        spl_state = self.app.persistence.state.get_value("custom_commands_main_splitter_state")
        if spl_state is not None:
            self.custom_commands_main_splitter.restoreState(QByteArray.fromBase64(spl_state.encode("utf-8")))

        spl_state = self.app.persistence.state.get_value("results_and_preview_splitter_state")
        if spl_state is not None:
            self.results_and_preview_splitter.restoreState(QByteArray.fromBase64(spl_state.encode("utf-8")))

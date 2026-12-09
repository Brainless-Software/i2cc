from i2c_api.log import (
    ACK,
    DATA_MISO,
    DATA_MOSI,
    NACK,
    READ,
    RESTART,
    START,
    STOP,
    WRITE,
    I2CTransactionElement,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QSizePolicy, QTextEdit


def i2c_log_message_to_str(e: I2CTransactionElement) -> str:
    match e:
        case START():
            return "<span style='background-color: lightblue;'>S</span>"
        case STOP():
            return "<span style='background-color: lightblue;'>P</span>"
        case RESTART():
            return "<span style='background-color: lightblue;'>Sr</span>"
        case READ():
            return "<span style='background-color: lightblue;'>R</span>"
        case WRITE():
            return "<span style='background-color: lightblue;'>W</span>"
        case ACK():
            return "<span style='background-color: lightgreen;'>Ack</span>"
        case NACK():
            return "<span style='background-color: red; color: white;'>Nack</span>"
        case DATA_MOSI(payload):
            return f"<span style='background-color: yellow;'>{payload.bin}</span>"
        case DATA_MISO(payload):
            return f"<span style='background-color: pink;'>{payload.bin}</span>"
        case _:
            return ""


class LogLineLabel(QTextEdit):
    append_i2c_log_message = Signal(str)

    def __init__(self):
        super().__init__()
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setAcceptRichText(True)
        self.setReadOnly(True)

        # Calculate exact single-line height
        margins = self.contentsMargins()
        single_line_height = (
            self.fontMetrics().lineSpacing()
            + (int(self.document().documentMargin()) * 2)
            + margins.top()
            + margins.bottom()
            + self.frameWidth() * 2
        )
        self.setFixedHeight(single_line_height)
        self.setText("<em>Last I2C operation:</em>")
        self.log_messages = []

        self.append_i2c_log_message.connect(self.setText)

    def setText(self, text: str, /) -> None:
        super().setText(text)
        self.moveCursor(QTextCursor.MoveOperation.End)
        self.ensureCursorVisible()

    def set_i2c_log_message(self, log_message: list[I2CTransactionElement]):
        self.log_messages.append(log_message)
        if len(self.log_messages) > 4:
            self.log_messages = self.log_messages[-4:]
        message = "<span style='background-color: white; color: black;'> ￭ </span>".join(
            [" ".join([i2c_log_message_to_str(e) for e in lm]) for lm in self.log_messages]
        )
        self.append_i2c_log_message.emit(message)

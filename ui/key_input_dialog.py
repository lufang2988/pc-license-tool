from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton,
)
from PySide6.QtCore import Signal


class KeyInputDialog(QDialog):
    key_confirmed = Signal(str)

    def __init__(self, current_key: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle("填写KEY")
        self.setFixedSize(400, 140)
        self._init_ui(current_key)

    def _init_ui(self, current_key: str):
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("请输入授权KEY:"))

        self._key_input = QLineEdit()
        self._key_input.setText(current_key)
        self._key_input.setPlaceholderText("例如: SDJ-niqwneqirtq")
        self._key_input.setMinimumHeight(32)
        layout.addWidget(self._key_input)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        confirm_btn = QPushButton("确认")
        confirm_btn.setFixedWidth(80)
        confirm_btn.clicked.connect(self._on_confirm)
        btn_layout.addWidget(confirm_btn)

        cancel_btn = QPushButton("取消")
        cancel_btn.setFixedWidth(80)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)

    def _on_confirm(self):
        key = self._key_input.text().strip()
        if key:
            self.key_confirmed.emit(key)
            self.accept()

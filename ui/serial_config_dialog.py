from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton, QGroupBox, QGridLayout,
)
from PySide6.QtCore import Signal
from models.data_models import SerialConfig
from utils.config_manager import ConfigManager


class SerialConfigDialog(QDialog):
    config_saved = Signal(SerialConfig)

    def __init__(self, config: SerialConfig, parent=None):
        super().__init__(parent)
        self.setWindowTitle("串口配置")
        self.setFixedSize(360, 320)
        self._config = config
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        group = QGroupBox("串口参数")
        grid = QGridLayout(group)

        grid.addWidget(QLabel("串口号:"), 0, 0)
        self._port_combo = QComboBox()
        self._port_combo.setEditable(True)
        self._port_combo.addItems(["COM1", "COM2", "COM3", "COM4", "COM5"])
        self._port_combo.setCurrentText(self._config.port)
        grid.addWidget(self._port_combo, 0, 1)

        grid.addWidget(QLabel("波特率:"), 1, 0)
        self._baud_combo = QComboBox()
        self._baud_combo.addItems(["9600", "19200", "38400", "57600", "115200", "921600"])
        self._baud_combo.setCurrentText(str(self._config.baudrate))
        grid.addWidget(self._baud_combo, 1, 1)

        grid.addWidget(QLabel("数据位:"), 2, 0)
        self._data_combo = QComboBox()
        self._data_combo.addItems(["7", "8"])
        self._data_combo.setCurrentText(str(self._config.data_bits))
        grid.addWidget(self._data_combo, 2, 1)

        grid.addWidget(QLabel("停止位:"), 3, 0)
        self._stop_combo = QComboBox()
        self._stop_combo.addItems(["1", "1.5", "2"])
        self._stop_combo.setCurrentText(str(self._config.stop_bits))
        grid.addWidget(self._stop_combo, 3, 1)

        grid.addWidget(QLabel("校验位:"), 4, 0)
        self._parity_combo = QComboBox()
        self._parity_combo.addItems(["None", "Odd", "Even", "Mark", "Space"])
        self._parity_combo.setCurrentText(self._config.parity)
        grid.addWidget(self._parity_combo, 4, 1)

        grid.addWidget(QLabel("超时(秒):"), 5, 0)
        self._timeout_combo = QComboBox()
        self._timeout_combo.addItems(["1", "2", "3", "5", "10"])
        self._timeout_combo.setCurrentText(str(self._config.timeout))
        grid.addWidget(self._timeout_combo, 5, 1)

        layout.addWidget(group)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        save_btn = QPushButton("保存")
        save_btn.setFixedWidth(80)
        save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(save_btn)

        cancel_btn = QPushButton("取消")
        cancel_btn.setFixedWidth(80)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)

    def _on_save(self):
        self._config = SerialConfig(
            port=self._port_combo.currentText(),
            baudrate=int(self._baud_combo.currentText()),
            data_bits=int(self._data_combo.currentText()),
            stop_bits=float(self._stop_combo.currentText()),
            parity=self._parity_combo.currentText(),
            timeout=int(self._timeout_combo.currentText()),
        )
        ConfigManager().update_serial_config(self._config)
        self.config_saved.emit(self._config)
        self.accept()

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QFrame,
    QFileDialog, QMessageBox, QSizePolicy,
)
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QFont, QColor, QPainter, QLinearGradient, QRadialGradient

from models.data_models import SerialConfig
from core.license_manager import LicenseManager
from core.workers import ConnectWorker, DisconnectWorker, AuthQueryWorker
from ui.serial_config_dialog import SerialConfigDialog
from ui.key_input_dialog import KeyInputDialog
from utils.config_manager import ConfigManager
from utils.logger import Logger
from utils.excel_exporter import ExcelExporter


STYLE_SHEET = """
QMainWindow {
    background-color: #f0f2f5;
}

QFrame {
    background-color: white;
    border: none;
    border-radius: 8px;
}

QLabel {
    color: #2c3e50;
    font-size: 14px;
}

QPushButton {
    background-color: #3498db;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 10px 20px;
    font-weight: bold;
    font-size: 14px;
}

QPushButton:hover {
    background-color: #2980b9;
}

QPushButton:pressed {
    background-color: #21618c;
}

QPushButton:disabled {
    background-color: #bdc3c7;
    color: #7f8c8d;
}

QTextEdit {
    background-color: #2c3e50;
    color: #ecf0f1;
    border: none;
    border-radius: 6px;
    padding: 8px;
}
"""


class StatusIndicator(QWidget):
    """状态指示灯组件 - 带发光效果"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._color = QColor(189, 195, 199)
        self._glow_color = QColor(189, 195, 199, 80)
        self.setFixedSize(36, 36)

    def set_color(self, color: QColor):
        self._color = color
        self._glow_color = QColor(color.red(), color.green(), color.blue(), 80)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 绘制发光效果
        painter.setBrush(self._glow_color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, 36, 36)

        # 绘制主体
        painter.setBrush(self._color)
        painter.drawEllipse(6, 6, 24, 24)

        # 绘制高光
        painter.setBrush(QColor(255, 255, 255, 100))
        painter.drawEllipse(10, 10, 16, 12)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._config = ConfigManager()
        self._logger = Logger()
        self._manager = LicenseManager(
            mock_mode=self._config.mock_mode,
            server_url=self._config.server_url,
            server_timeout=self._config.server_timeout,
        )
        self._connect_worker = None
        self._disconnect_worker = None
        self._auth_worker = None

        self.setWindowTitle("PC授权工装工具 V1.0")
        self.setMinimumSize(900, 600)
        self.resize(1050, 680)
        self.setStyleSheet(STYLE_SHEET)
        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        self._build_top_bar(main_layout)

        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(16)
        main_layout.addWidget(content_widget, 1)

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(16)
        content_layout.addWidget(left_widget, 3)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.addWidget(right_widget, 2)

        self._build_auth_status_section(left_layout)
        self._build_stats_section(left_layout)
        left_layout.addStretch()

        self._build_log_section(right_layout)

    def _build_top_bar(self, parent_layout):
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setFixedHeight(70)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 12, 20, 12)

        # 左侧标题区域
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)

        status_title = QLabel("设备连接状态")
        status_title.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        status_title.setStyleSheet("color: #2c3e50;")
        title_layout.addWidget(status_title)

        self._connection_info = QLabel("未连接")
        self._connection_info.setFont(QFont("Microsoft YaHei", 12))
        self._connection_info.setStyleSheet("color: #7f8c8d;")
        title_layout.addWidget(self._connection_info)

        layout.addLayout(title_layout)
        layout.addStretch()

        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self._connect_btn = QPushButton("连接")
        self._connect_btn.setFixedSize(110, 40)
        self._connect_btn.clicked.connect(self._on_connect)
        btn_layout.addWidget(self._connect_btn)

        self._disconnect_btn = QPushButton("断开")
        self._disconnect_btn.setFixedSize(110, 40)
        self._disconnect_btn.setEnabled(False)
        self._disconnect_btn.setStyleSheet("background-color: #e74c3c;")
        self._disconnect_btn.clicked.connect(self._on_disconnect)
        btn_layout.addWidget(self._disconnect_btn)

        config_btn = QPushButton("串口配置")
        config_btn.setFixedSize(110, 40)
        config_btn.setStyleSheet("background-color: #95a5a6;")
        config_btn.clicked.connect(self._on_serial_config)
        btn_layout.addWidget(config_btn)

        layout.addLayout(btn_layout)
        parent_layout.addWidget(frame)

    def _build_auth_status_section(self, parent_layout):
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setMinimumHeight(120)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        title = QLabel("授权状态")
        title.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)

        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #ecf0f1; border: none;")
        separator.setFixedHeight(2)
        layout.addWidget(separator)

        status_row = QHBoxLayout()
        status_row.setSpacing(16)
        self._status_indicator = StatusIndicator()
        status_row.addWidget(self._status_indicator)

        self._status_label = QLabel("未连接")
        self._status_label.setFont(QFont("Microsoft YaHei", 16))
        self._status_label.setStyleSheet("color: #7f8c8d;")
        status_row.addWidget(self._status_label)
        status_row.addStretch()

        layout.addLayout(status_row)
        parent_layout.addWidget(frame)

    def _build_stats_section(self, parent_layout):
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setMinimumHeight(220)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # 可用授权数
        self._available_label = QLabel("可用授权数: --")
        self._available_label.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        self._available_label.setStyleSheet("color: #27ae60;")
        layout.addWidget(self._available_label)

        # 总授权数
        self._total_label = QLabel("总授权数: --")
        self._total_label.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        self._total_label.setStyleSheet("color: #2980b9;")
        layout.addWidget(self._total_label)

        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #ecf0f1; border: none;")
        separator.setFixedHeight(2)
        layout.addWidget(separator)

        # KEY行
        key_row = QHBoxLayout()
        key_row.setSpacing(12)
        self._key_label = QLabel("当前使用KEY:")
        self._key_label.setFont(QFont("Microsoft YaHei", 14))
        self._key_label.setStyleSheet("color: #2c3e50;")
        key_row.addWidget(self._key_label)

        self._key_value = QLabel("--")
        self._key_value.setFont(QFont("Microsoft YaHei", 14))
        self._key_value.setStyleSheet("color: #7f8c8d;")
        key_row.addWidget(self._key_value)

        key_row.addStretch()

        self._key_btn = QPushButton("填写KEY")
        self._key_btn.setFixedSize(110, 36)
        self._key_btn.clicked.connect(self._on_fill_key)
        key_row.addWidget(self._key_btn)
        layout.addLayout(key_row)

        # 服务器状态
        self._server_status_label = QLabel("授权服务器状态: --")
        self._server_status_label.setFont(QFont("Microsoft YaHei", 14))
        self._server_status_label.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(self._server_status_label)

        layout.addStretch()

        # 导出按钮
        export_row = QHBoxLayout()
        export_row.addStretch()
        export_btn = QPushButton("授权表格导出")
        export_btn.setFixedSize(150, 40)
        export_btn.setStyleSheet("background-color: #9b59b6;")
        export_btn.clicked.connect(self._on_export)
        export_row.addWidget(export_btn)
        layout.addLayout(export_row)

        parent_layout.addWidget(frame)

    def _build_log_section(self, parent_layout):
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)

        log_title = QLabel("日志打印")
        log_title.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        log_title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(log_title)

        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #ecf0f1; border: none;")
        separator.setFixedHeight(2)
        layout.addWidget(separator)

        self._log_text = QTextEdit()
        self._log_text.setReadOnly(True)
        self._log_text.setFont(QFont("Consolas", 11))
        layout.addWidget(self._log_text, 1)

        parent_layout.addWidget(frame, 1)

    def _connect_signals(self):
        self._logger.emitter.log_record.connect(self._on_log_received)

    @Slot(str)
    def _on_log_received(self, msg: str):
        self._log_text.append(msg)

    def _on_connect(self):
        serial_config = self._config.serial_config
        self._connect_btn.setEnabled(False)
        self._connection_info.setText(f"{serial_config.port} 连接中...")
        self._connection_info.setStyleSheet("color: #f39c12;")
        self._status_indicator.set_color(QColor(189, 195, 199))
        self._status_label.setText("连接中...")
        self._status_label.setStyleSheet("color: #7f8c8d;")
        self._logger.info(f"正在连接串口 {serial_config.port}...")

        self._connect_worker = ConnectWorker(self._manager, serial_config)
        self._connect_worker.finished.connect(self._on_connect_finished)
        self._connect_worker.start()

    @Slot(bool, str)
    def _on_connect_finished(self, success: bool, msg: str):
        self._connect_worker = None
        if success:
            self._connect_btn.setEnabled(False)
            self._disconnect_btn.setEnabled(True)
            info = self._manager.device_info
            self._connection_info.setText(f"{info.cpu_id} | {info.device_model}")
            self._connection_info.setStyleSheet("color: #27ae60;")
            self._status_indicator.set_color(QColor(189, 195, 199))
            self._status_label.setText("已连接")
            self._status_label.setStyleSheet("color: #27ae60;")
            self._logger.info(f"设备连接成功: {msg}")
            self._do_auth_query()
        else:
            self._connect_btn.setEnabled(True)
            self._connection_info.setText("连接失败")
            self._connection_info.setStyleSheet("color: #e74c3c;")
            self._status_label.setText("连接失败")
            self._status_label.setStyleSheet("color: #e74c3c;")
            self._logger.error(f"设备连接失败: {msg}")

    def _on_disconnect(self):
        self._disconnect_btn.setEnabled(False)
        self._logger.info("正在断开连接...")
        self._disconnect_worker = DisconnectWorker(self._manager)
        self._disconnect_worker.finished.connect(self._on_disconnect_finished)
        self._disconnect_worker.start()

    @Slot(bool, str)
    def _on_disconnect_finished(self, success: bool, msg: str):
        self._disconnect_worker = None
        self._connect_btn.setEnabled(True)
        self._disconnect_btn.setEnabled(False)
        self._connection_info.setText("未连接")
        self._connection_info.setStyleSheet("color: #7f8c8d;")
        self._status_indicator.set_color(QColor(189, 195, 199))
        self._status_label.setText("已断开")
        self._status_label.setStyleSheet("color: #7f8c8d;")
        self._available_label.setText("可用授权数: --")
        self._available_label.setStyleSheet("color: #7f8c8d;")
        self._total_label.setText("总授权数: --")
        self._total_label.setStyleSheet("color: #7f8c8d;")
        self._key_value.setText("--")
        self._server_status_label.setText("授权服务器状态: --")
        self._server_status_label.setStyleSheet("color: #7f8c8d;")
        self._logger.info(msg)

    def _do_auth_query(self):
        self._server_status_label.setText("授权服务器状态: 连接中...")
        self._server_status_label.setStyleSheet("color: #f39c12;")
        self._logger.info("正在查询授权状态...")
        self._auth_worker = AuthQueryWorker(self._manager)
        self._auth_worker.finished.connect(self._on_auth_finished)
        self._auth_worker.start()

    @Slot(object)
    def _on_auth_finished(self, response):
        self._auth_worker = None
        if response.code == 0:
            self._status_indicator.set_color(QColor(39, 174, 96))
            self._status_label.setText("通过")
            self._status_label.setStyleSheet("color: #27ae60; font-weight: bold;")
            self._available_label.setText(f"可用授权数: {response.available_count}")
            self._available_label.setStyleSheet("color: #27ae60;")
            self._total_label.setText(f"总授权数: {response.total_count}")
            self._total_label.setStyleSheet("color: #2980b9;")
            self._key_value.setText(self._manager.current_key or "--")
            self._server_status_label.setText("授权服务器状态: 在线")
            self._server_status_label.setStyleSheet("color: #27ae60;")
            self._logger.info(f"授权查询成功, 可用={response.available_count}, 总计={response.total_count}")
        else:
            self._status_indicator.set_color(QColor(231, 76, 60))
            self._status_label.setText("不通过")
            self._status_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
            self._available_label.setText("可用授权数: 0")
            self._available_label.setStyleSheet("color: #e74c3c;")
            self._total_label.setText(f"总授权数: {response.total_count}")
            self._total_label.setStyleSheet("color: #2980b9;")
            self._key_value.setText(self._manager.current_key or "--")
            self._server_status_label.setText("授权服务器状态: 在线")
            self._server_status_label.setStyleSheet("color: #27ae60;")
            self._logger.warning(f"授权查询结果: {response.message}")

    def _on_serial_config(self):
        dialog = SerialConfigDialog(self._config.serial_config, self)
        dialog.config_saved.connect(self._on_config_saved)
        dialog.exec()

    @Slot(SerialConfig)
    def _on_config_saved(self, config: SerialConfig):
        self._logger.info(f"串口配置已更新: {config.port} {config.baudrate}bps")

    def _on_fill_key(self):
        dialog = KeyInputDialog(self._manager.current_key, self)
        dialog.key_confirmed.connect(self._on_key_confirmed)
        dialog.exec()

    @Slot(str)
    def _on_key_confirmed(self, key: str):
        self._manager.set_key(key)
        self._logger.info(f"KEY已设置: {key}")
        if self._manager.is_connected:
            self._do_auth_query()

    def _on_export(self):
        if not self._manager.records:
            QMessageBox.information(self, "提示", "暂无授权记录可导出")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出授权记录", "授权记录.xlsx", "Excel文件 (*.xlsx)"
        )
        if filepath:
            try:
                ExcelExporter.export(self._manager.records, filepath)
                self._logger.info(f"导出成功: {filepath}")
                QMessageBox.information(self, "成功", f"授权记录已导出到:\n{filepath}")
            except Exception as e:
                self._logger.error(f"导出失败: {e}")
                QMessageBox.warning(self, "失败", f"导出失败: {e}")

    def closeEvent(self, event):
        if self._manager.is_connected:
            self._manager.disconnect()
        event.accept()

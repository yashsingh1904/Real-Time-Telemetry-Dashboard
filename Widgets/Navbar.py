from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, Signal, Slot, QTimer
import time

class Navbar(QWidget):
    download_csv_signal = Signal()
    
    def __init__(self):
        super().__init__()
        self.setFixedHeight(40)
        self.setObjectName("navbar")
        self.setStyleSheet("""
            QWidget#navbar {
                background-color: #000000;
                border-bottom: 1px solid #ff0000;
            }
            QLabel {
                color: #ffffff;
                font-size: 14px;
                font-weight: bold;
                font-family: EncodeSans;
            }
            QPushButton {
                background-color: #ff0000;
                color: #ffffff;
                border-radius: 4px;
                padding: 5px 10px;
                font-weight: bold;
                font-family: EncodeSans;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
        """)
        
        # Create layout
        self.layout = QHBoxLayout()
        self.layout.setContentsMargins(10, 0, 10, 0)
        self.layout.setSpacing(0)
        self.setLayout(self.layout)
        
        # Team ID
        self.team_id_label = QLabel("Team ID: 2024-ASI-ROCKETERY-051")
        
        # Flight Status
        self.flight_status_label = QLabel("Flight Status: CONNECTED")
        
        # Real Time
        self.real_time_label = QLabel("Local Time: 00:00:00")
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)  # Update every second
        
        # Download CSV Button
        self.download_button = QPushButton("Download CSV")
        self.download_button.clicked.connect(self.on_download_clicked)
        
        # Add widgets to layout with equal spacing
        self.layout.addWidget(self.team_id_label, 1)
        self.layout.addWidget(self.flight_status_label, 1)
        self.layout.addWidget(self.real_time_label, 1)
        self.layout.addWidget(self.download_button, 1)
        
        # Initialize time
        self.update_time()
    
    @Slot()
    def update_time(self):
        current_time = time.strftime("%H:%M:%S")
        self.real_time_label.setText(f"Local Time: {current_time}")
    
    @Slot()
    def on_download_clicked(self):
        self.download_csv_signal.emit()
    
    @Slot(str)
    def update_flight_status(self, status):
        self.flight_status_label.setText(f"Flight Status: {status}")
        
        # Change color based on status
        if status == "CONNECTED":
            self.flight_status_label.setStyleSheet("color: #5bfd13; font-size: 14px; font-weight: bold;")
        elif status == "DISCONNECTED":
            self.flight_status_label.setStyleSheet("color: #ff0000; font-size: 14px; font-weight: bold;")
        else:
            self.flight_status_label.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold;")
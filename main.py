import os
import sys
import signal
import time
from dotenv import load_dotenv
from pathlib import Path

from PySide6.QtCore import *
from PySide6.QtWidgets import *
from PySide6.QtGui import *

from Widgets.DataTable import DataTable
from Widgets.AccelerationDisplay import AccelerationDisplay
from Widgets.Altitude import Altitude
from Widgets.PackageInfo import PackageInfo
from Widgets.Status import Status
from Widgets.MapGPS import MapGPS
from Widgets.Image import ImageDisplay
from Widgets.Serial import SerialWidget, DataPacket
from Widgets.ThreeDimensionalXYZ import ThreeDimensionalXyzWidget
from Widgets.RYP import RollYawPitchWidget
from Widgets.Navbar import Navbar

class RocketInterface(QMainWindow):
    def __init__(self):
        super().__init__()
        
        load_dotenv()
        self.graphsUpdateTime = int(os.getenv('GRAPHS_UPDATE_TIMER', 1))
        self.mapsUpdateTime = int(os.getenv('MAPS_UPDATE_TIMER', 1))
        self.lastUpdate = time.time()
        self.maptimer = time.time()
        
        self.setWindowTitle("DTU Rocketry Ground Station")
        self.setObjectName("main_window")
        icon_path = Path(__file__).parent / "Assets" / "logo.png"
        self.setWindowIcon(QIcon(str(icon_path)))

        self.main_widget = QWidget(self)
        self.main_widget.setStyleSheet("background-color: #000;")
        self.setCentralWidget(self.main_widget)

        # Widgets
        self.navbar = Navbar()
        self.rocketAltitude = Altitude("Rocket", color="#00ffff")
        self.xyzAccel = AccelerationDisplay("Acceleration")
        self.xyzGyro = ThreeDimensionalXyzWidget("Gyroscope")
        self.rypGraph = RollYawPitchWidget()
        self.packageAltitude = Altitude("Package", color="#006fff")
        self.statusDisplay = Status("Datas")
        self.dataTableWidget = DataTable()
        self.rocketMapWidget = MapGPS("Rocket")
        self.packageMapWidget = MapGPS("Package")
        self.packageInfoWidget = PackageInfo()
        self.logoWidget = ImageDisplay()
        self.serialWidget = SerialWidget() # We disabled the 'sending' part inside this widget's code
        self.resetButton = QPushButton("Reset Overlay")
        self.resetButton.clicked.connect(self.reset_overlay)
        self.resetButton.setStyleSheet("background-color: #ff0000; font-size: 15px; border-radius: 5px; font-weight: bold; color: #ffffff;")
        self.resetButton.setFixedHeight(25)
        self.resetButton.setFixedWidth(150)
        
        # Layouts
        self.main_layout = QGridLayout(self.main_widget)
        self.left_layout = QGridLayout()
        self.right_layout = QGridLayout()
        
        self.main_layout.setSpacing(10)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        
        self.main_layout.addWidget(self.navbar, 0, 0, 1, 2)
        self.main_layout.addLayout(self.left_layout, 1, 0)
        self.main_layout.addLayout(self.right_layout, 1, 1)

        self.left_layout.addWidget(self.rypGraph, 0, 0)
        self.left_layout.addWidget(self.packageInfoWidget, 0, 1)
        self.left_layout.addWidget(self.xyzAccel, 1, 0)
        self.left_layout.addWidget(self.xyzGyro, 1, 1)
        self.left_layout.addWidget(self.rocketAltitude, 2, 0)
        self.left_layout.addWidget(self.packageAltitude, 2, 1)

        maps_widget = QWidget()
        maps_widget_layout = QVBoxLayout(maps_widget)
        maps_title = QLabel("Rocket and Package Maps")
        maps_title.setAlignment(Qt.AlignCenter)
        maps_title.setStyleSheet("background-color: #ff0000; font-size: 20px; font-weight: bold; color: #ffffff; border-radius: 3px;")
        maps_title.setFixedHeight(40)
        
        maps_grid = QGridLayout()
        maps_grid.addWidget(self.rocketMapWidget, 0, 0)
        maps_grid.addWidget(self.packageMapWidget, 0, 1)
        
        maps_widget_layout.addWidget(maps_title)
        maps_widget_layout.addLayout(maps_grid)
        maps_widget.setStyleSheet("background-color: #201702; border: 2px solid #ff0000; border-radius: 5px;")
        
        self.right_layout.addWidget(self.dataTableWidget, 0, 0)
        self.right_layout.addWidget(maps_widget, 1, 0)
        
        serial_logo_layout = QHBoxLayout()
        serial_logo_layout.addWidget(self.serialWidget)
        serial_logo_layout.addWidget(self.logoWidget)
        
        self.right_layout.addLayout(serial_logo_layout, 2, 0)
        self.right_layout.addWidget(self.resetButton, 3, 0, alignment=Qt.AlignCenter)
        
        self.main_layout.setColumnStretch(0, 6)
        self.main_layout.setColumnStretch(1, 4)
        
        # Signals and Slots
        self.serialWidget.data_packet_signal.connect(self.update_data)
        self.serialWidget.connection_status_signal.connect(self.navbar.update_flight_status)
        self.navbar.download_csv_signal.connect(self.save_data_to_csv)
        self.telemetry_data = []

    @Slot(DataPacket)
    def update_data(self, dataPacket):
        # This print statement confirms the signal has reached main.py
        print(f"DEBUG: update_data slot triggered with packet number: {dataPacket.packets}")
        
        # This will always update with the latest data
        self.dataTableWidget.update_data(dataPacket)
        
        # Store data for CSV export
        data_row = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "altitude": dataPacket.altitude, "gps_altitude": dataPacket.gpsAltitude,
            "gps_latitude": dataPacket.gpsLatitude, "gps_longitude": dataPacket.gpsLongitude,
            "payload_altitude": dataPacket.payloadAltitude, "payload_latitude": dataPacket.payloadLatitude,
            "payload_longitude": dataPacket.payloadLongitude,
            "gyro_x": dataPacket.gyroX, "gyro_y": dataPacket.gyroY, "gyro_z": dataPacket.gyroZ,
            "accel_x": dataPacket.accelX, "accel_y": dataPacket.accelY, "accel_z": dataPacket.accelZ,
            "roll": dataPacket.roll, "pitch": dataPacket.pitch, "yaw": dataPacket.yaw,
            "battery": dataPacket.battery, "temperature": dataPacket.temperature, "status": dataPacket.status
        }
        self.telemetry_data.append(data_row)

        current_time = time.time()
        if current_time - self.lastUpdate >= self.graphsUpdateTime:
            print("DEBUG: --- Updating Graphs ---")
            self.rocketAltitude.update(dataPacket.altitude)
            self.packageAltitude.update(dataPacket.payloadAltitude)
            self.statusDisplay.update(dataPacket.status)
            self.xyzAccel.update(dataPacket.accelX, dataPacket.accelY, dataPacket.accelZ, dataPacket.accelTotal)
            self.xyzGyro.update(dataPacket.gyroX, dataPacket.gyroY, dataPacket.gyroZ)
            self.rypGraph.update(dataPacket.roll, dataPacket.yaw, dataPacket.pitch)
            self.packageInfoWidget.update(dataPacket.battery, dataPacket.temperature)
            self.lastUpdate = current_time

        if current_time - self.maptimer >= self.mapsUpdateTime:
            print("DEBUG: --- Updating Maps ---")
            self.rocketMapWidget.update([dataPacket.gpsLatitude, dataPacket.gpsLongitude])
            self.packageMapWidget.update([dataPacket.payloadLatitude, dataPacket.payloadLongitude])
            self.maptimer = current_time

    def reset_overlay(self):
        self.serialWidget.stop_transfer()
        self.xyzAccel.reset()
        self.xyzGyro.reset()
        self.rocketAltitude.reset()
        self.packageAltitude.reset()
        self.rypGraph.reset()
        self.packageInfoWidget.reset()
        self.dataTableWidget.update_data(DataPacket()) # Reset table to zeros
        print("DEBUG: --- OVERLAY RESET ---")
        
    def save_data_to_csv(self):
        # This function is unchanged but included for completeness
        if not self.telemetry_data:
            QMessageBox.warning(self, "No Data", "No telemetry data available to save.")
            return
            
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Telemetry Data",
            f"rocket_telemetry_{time.strftime('%Y%m%d_%H%M%S')}.csv",
            "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
            
        try:
            import csv
            with open(file_path, 'w', newline='') as csvfile:
                if self.telemetry_data:
                    fieldnames = self.telemetry_data[0].keys()
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.telemetry_data)
                    
            QMessageBox.information(self, "Success", f"Telemetry data saved to {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save data: {str(e)}")


def handle_keyboard_interrupt(signum, frame):
    QApplication.instance().quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    signal.signal(signal.SIGINT, handle_keyboard_interrupt)
    window = RocketInterface()
    window.showMaximized()
    sys.exit(app.exec())
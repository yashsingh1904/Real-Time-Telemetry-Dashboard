from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QComboBox, QPushButton, QMessageBox, QApplication
from PySide6.QtCore import Signal, Slot, Qt
import sys
import threading
import serial
from dotenv import load_dotenv
import os
import serial.tools.list_ports

load_dotenv()

class DataPacket:
    def __init__(self):
        self.altitude = 0.0
        self.gpsAltitude = 0.0
        self.gpsLatitude = 28.7504
        self.gpsLongitude = 77.1177
        self.payloadAltitude = 0.0
        self.payloadLatitude = 28.7504
        self.payloadLongitude = 77.1177
        self.gyroX = 0.0
        self.gyroY = 0.0
        self.gyroZ = 0.0
        self.accelX = 0.0
        self.accelY = 0.0
        self.accelZ = 0.0
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.packets = 0
        self.humidity = 0.0
        self.temperature = 0.0
        self.status = 0
        self.checksum = 0
        self.accelTotal = 0.0
        self.stageAltitude = 0.0
        self.battery = 9.0
        self.stageLatitude = 0.0
        self.stageLongitude = 0.0
        self.aci = 0.0

    def assign_values(self, values):
        # This is the parser for your 21-value data string.
        # You must update the indexes here to match your data.
        expected_length = 20
        if len(values) != expected_length:
            raise ValueError(f"Received {len(values)} values, but expected {expected_length}")

        self.packets = int(values[2])
        self.altitude = float(values[3])
        self.gpsLatitude = float(values[7])
        self.gpsLongitude = float(values[8])
        self.temperature = float(values[5])
        self.accelX = float(values[11])
        self.accelY = float(values[12])
        self.accelZ = float(values[13])
        self.gyroX = float(values[14])
        self.gyroY = float(values[15])
        self.gyroZ = float(values[16])
        # self.pitch = float(values[19])
        # self.roll = float(values[20])
        self.accelTotal = (self.accelX**2 + self.accelY**2 + self.accelZ**2)**0.5
        self.gpsAltitude = self.altitude
        self.payloadAltitude = self.altitude * 0.98
        print("DEBUG: Data packet successfully parsed.")


class SerialWidget(QWidget):
    data_packet_signal = Signal(DataPacket)
    connection_status_signal = Signal(str)
    def __init__(self):
        super().__init__()
        self.dataPacket = DataPacket()
        self.serial_reading = None
        self.is_running = False

        self.setObjectName("serialWidget")
        self.setStyleSheet("""QWidget#subWidget {
                                 background-color: #201702; border: 2px solid #ff0000; border-radius: 5px; padding: 5px;
                               }""")
        self.subWidget = QWidget()
        self.subWidget.setObjectName("subWidget")
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.subWidget)

        sub_layout = QVBoxLayout(self.subWidget)

        self.title_label = QLabel("Data Transfer Settings")
        self.title_label.setStyleSheet("background-color: #ff0000; font-size: 20px; border-radius: 5px; font-weight: bold; font-family: EncodeSans; color: #ffffff;")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFixedHeight(40)
        sub_layout.addWidget(self.title_label)

        self.data_reading_layout = QGridLayout()
        self.data_reading_device = QComboBox()
        self.data_reading_device.addItem("Select device...")
        self.data_reading_device.addItems(self.list_com_ports())
        self.data_reading_device.setStyleSheet("border: 1px solid #ff0000; border-radius: 5px; margin: 4px; padding: 4px; background-color: #201702; font-size: 16px; color: #fff;")
        self.data_reading_layout.addWidget(QLabel("Reading Device:"), 0, 0)
        self.data_reading_layout.addWidget(self.data_reading_device, 0, 1)

        self.baudrate_reading = QComboBox()
        self.baudrate_reading.addItems(["9600", "57600", "115200"])
        self.baudrate_reading.setCurrentText("115200")
        self.baudrate_reading.setStyleSheet("border: 1px solid #ff0000; border-radius: 5px; margin: 8px; background-color: #201702; font-size: 10px; color: #fff;")
        self.data_reading_layout.addWidget(QLabel("BR:"), 0, 2)
        self.data_reading_layout.addWidget(self.baudrate_reading, 0, 3)
        sub_layout.addLayout(self.data_reading_layout)

        self.buttonsLayout = QHBoxLayout()
        self.start_button = QPushButton("Start")
        self.start_button.setFixedHeight(30)
        self.start_button.clicked.connect(self.start_transfer)
        self.start_button.setStyleSheet("background-color: #ff0000; font-size: 12px; max-width: 150px; border-radius: 5px; font-weight: bold; color: #ffffff;")
        self.stop_button = QPushButton("Stop")
        self.stop_button.setFixedHeight(30)
        self.stop_button.clicked.connect(self.stop_transfer)
        self.stop_button.setStyleSheet("background-color: #ff0000; font-size: 12px; max-width: 150px; border-radius: 5px; font-weight: bold; color: #ffffff;")
        self.buttonsLayout.addWidget(self.start_button)
        self.buttonsLayout.addWidget(self.stop_button)
        sub_layout.addLayout(self.buttonsLayout)

    def list_com_ports(self):
        ports = serial.tools.list_ports.comports()
        return [f"{port.device} - {port.description}" for port in ports]

    @Slot()
    def start_transfer(self):
        reading_port = self.data_reading_device.currentText().split(" ")[0]
        baudrate_reading = int(self.baudrate_reading.currentText())

        if "Select" in reading_port:
            QMessageBox.warning(self, "Warning", "Please select a reading device.")
            return

        try:
            self.serial_reading = serial.Serial(reading_port, baudrate_reading, timeout=1)
            self.is_running = True
            self.transfer_thread = threading.Thread(target=self.transfer_data, daemon=True)
            self.transfer_thread.start()
            self.connection_status_signal.emit("CONNECTED")
        except Exception as e:
            QMessageBox.critical(self, "Connection Error", f"Failed to connect: {str(e)}")

    def transfer_data(self):
        while self.is_running:
            raw_line = ""
            try:
                raw_line = self.serial_reading.readline()
                if not raw_line:
                    continue

                decoded_line = raw_line.decode("utf-8").strip()
                
                if " -> " in decoded_line:
                    packet_str = decoded_line.split(" -> ")[1]
                else:
                    packet_str = decoded_line
                
                if not packet_str:
                    continue
                
                cleaned_str = packet_str.replace('|', ',')
                packet_values = cleaned_str.split(",")
                self.dataPacket.assign_values(packet_values)
                
                self.data_packet_signal.emit(self.dataPacket)

            except Exception as e:
                print(f"DEBUG ERROR processing line: {e} | Raw line received: '{raw_line}'")

    @Slot()
    def stop_transfer(self):
        self.is_running = False
        if hasattr(self, 'transfer_thread'):
            self.transfer_thread.join()
        if self.serial_reading and self.serial_reading.is_open:
            self.serial_reading.close()
        
        self.connection_status_signal.emit("DISCONNECTED")
        print("DEBUG: Serial communication stopped.")

    def closeEvent(self, event):
        self.stop_transfer()
        super().closeEvent(event)
from PySide6.QtWidgets import QApplication, QLabel, QGridLayout, QVBoxLayout, QWidget
from PySide6.QtCore import Qt
from Widgets.Serial import DataPacket # Use the single, authoritative DataPacket class

class DataTable(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background-color: #201702;")

        # Create the title label
        self.title_label = QLabel("Data Packet Information")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFixedHeight(40)
        self.title_label.setStyleSheet("background-color: #ff0000; font-size: 20px; font-weight: bold; font-family: EncodeSans; color: #ffffff; padding: 5px; border-radius: 2px;")

        # Create labels for each data point
        self.labels = {}
        self.data_names = [
            "Altitude", "GPS Altitude", "GPS Latitude", "GPS Longitude",
            "Payload Altitude", "Payload Latitude", "Payload Longitude",
            "Gyroscope X", "Gyroscope Y", "Gyroscope Z",
            "Acceleration X", "Acceleration Y", "Acceleration Z",
            "Angle", "Yaw", "Roll", "Pitch",
            "Humidity", "Temperature", "Status", "Packets", "Checksum",
            "Parachute 1", "Parachute 2"
        ]

        # Create grid layout
        self.grid_layout = QGridLayout()

        # Create and add labels to layout
        row = 0
        col = 0
        for name in self.data_names:
            label = QLabel(f"{name}: 0.0")
            label.setStyleSheet("font-size: 16px; font-weight: medium; font-family: EncodeSans; color: #fff; padding: 5px;")
            self.labels[name] = label
            self.grid_layout.addWidget(label, row, col)
            row += 1
            if row > 7:  # Change column every 8 rows for 3 columns layout
                row = 0
                col += 1

        # Create border widget
        self.border_widget = QWidget()
        self.border_widget.setStyleSheet("border: 2px solid #ff0000; border-radius: 5px; padding: 10px;")
        self.border_layout = QVBoxLayout(self.border_widget)
        self.border_layout.addWidget(self.title_label)
        self.border_layout.addLayout(self.grid_layout)

        # Create main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.addWidget(self.border_widget)
        self.setLayout(self.main_layout)

        # Set initial styles for new labels
        self.labels["Parachute 1"].setStyleSheet("font-size: 18px; font-weight: bold; font-family: EncodeSans; color: #fff; padding: 5px; border: 0px;")
        self.labels["Parachute 2"].setStyleSheet("font-size: 18px; font-weight: bold; font-family: EncodeSans; color: #fff; padding: 5px; border: 0px;")

    def update_data(self, packet: DataPacket):
        # Update labels with data from DataPacket using the corrected, consistent names
        self.labels["Altitude"].setText(f"Altitude: {packet.altitude:.2f}")
        self.labels["GPS Altitude"].setText(f"GPS Altitude: {packet.gpsAltitude:.2f}")
        self.labels["GPS Latitude"].setText(f"GPS Latitude: {packet.gpsLatitude:.6f}")
        self.labels["GPS Longitude"].setText(f"GPS Longitude: {packet.gpsLongitude:.6f}")
        self.labels["Payload Altitude"].setText(f"Payload Altitude: {packet.payloadAltitude:.2f}")
        self.labels["Payload Latitude"].setText(f"Payload Latitude: {packet.payloadLatitude:.6f}")
        self.labels["Payload Longitude"].setText(f"Payload Longitude: {packet.payloadLongitude:.6f}")
        self.labels["Gyroscope X"].setText(f"Gyroscope X: {packet.gyroX:.2f}")
        self.labels["Gyroscope Y"].setText(f"Gyroscope Y: {packet.gyroY:.2f}")
        self.labels["Gyroscope Z"].setText(f"Gyroscope Z: {packet.gyroZ:.2f}")
        self.labels["Acceleration X"].setText(f"Acceleration X: {packet.accelX:.2f}")
        self.labels["Acceleration Y"].setText(f"Acceleration Y: {packet.accelY:.2f}")
        self.labels["Acceleration Z"].setText(f"Acceleration Z: {packet.accelZ:.2f}")
        self.labels["Angle"].setText(f"Angle: {packet.aci:.2f}") # Corrected from .angle to .aci
        self.labels["Yaw"].setText(f"Yaw: {packet.yaw:.2f}")
        self.labels["Roll"].setText(f"Roll: {packet.roll:.2f}")
        self.labels["Pitch"].setText(f"Pitch: {packet.pitch:.2f}")
        self.labels["Humidity"].setText(f"Humidity: {packet.humidity:.2f}")
        self.labels["Temperature"].setText(f"Temperature: {packet.temperature:.2f}")
        self.labels["Status"].setText(f"Status: {packet.status}")
        self.labels["Packets"].setText(f"Packets: {packet.packets}")
        self.labels["Checksum"].setText(f"Checksum: {packet.checksum}")

        # Update the parachute labels based on status
        status = packet.status
        parachute_open_style = "font-size: 18px; font-weight: bold; font-family: EncodeSans; color: #5bfd13; padding: 5px; border: 0px;"
        parachute_closed_style = "font-size: 18px; font-weight: bold; font-family: EncodeSans; color: #dd1113; padding: 5px; border: 0px;"

        if status in [4, 5, 6]: # Drogue deployed
            self.labels["Parachute 1"].setText("Parachute 1: Open")
            self.labels["Parachute 1"].setStyleSheet(parachute_open_style)
        else:
            self.labels["Parachute 1"].setText("Parachute 1: Closed")
            self.labels["Parachute 1"].setStyleSheet(parachute_closed_style)

        if status in [5, 6]: # Main deployed
            self.labels["Parachute 2"].setText("Parachute 2: Open")
            self.labels["Parachute 2"].setStyleSheet(parachute_open_style)
        else:
            self.labels["Parachute 2"].setText("Parachute 2: Closed")
            self.labels["Parachute 2"].setStyleSheet(parachute_closed_style)


if __name__ == "__main__":
    app = QApplication([])
    widget = DataTable()
    
    # --- Test with a sample packet ---
    test_packet = DataPacket()
    test_packet.altitude = 123.45
    test_packet.gyroX = 5.67
    test_packet.accelZ = -9.81
    test_packet.status = 4
    
    widget.update_data(test_packet)
    widget.show()
    
    app.exec()
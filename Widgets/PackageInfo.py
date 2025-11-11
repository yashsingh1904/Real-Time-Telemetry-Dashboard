import sys
import numpy as np
import matplotlib.pyplot as plt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QApplication
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

class PackageInfo(QWidget):
    """
    A widget to display plots for Battery Voltage and Temperature.
    """
    def __init__(self):
        super().__init__()

        # --- Basic Layout Setup ---
        main_layout = QVBoxLayout(self)
        self.label_layout = QHBoxLayout()
        main_layout.setContentsMargins(5, 5, 5, 5)

        # --- Title and Value Labels ---
        self.title_label = QLabel("Battery and Temperature")
        self.battery_label = QLabel("Battery: 0.00V")
        self.temperature_label = QLabel("Temp: 0.00°C")

        # --- Matplotlib Figure and Subplots ---
        self.figure, (self.battery_ax, self.temp_ax) = plt.subplots(1, 2, figsize=(10, 4))
        self.canvas = FigureCanvasQTAgg(self.figure)

        # --- Data Initialization ---
        self.time_data = []
        self.battery_data, self.temp_data = [], []
        self.time_step = 0
        
        # Initialize line objects for efficient updates
        self.battery_line, = self.battery_ax.plot([], [], lw=2, label='Voltage')
        self.temp_line, = self.temp_ax.plot([], [], lw=2, label='Temp', color='orange')
        
        # --- Styling ---
        self.apply_styles()
        
        # --- Final Layout Assembly ---
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.canvas)
        main_layout.addLayout(self.label_layout)
        for label in [self.battery_label, self.temperature_label]:
            self.label_layout.addWidget(label)
        
    def apply_styles(self):
        # --- Theme Colors ---
        plot_border_color = '#ff0000'
        plot_bg_color = '#201702'
        text_color = '#fdb513'
        
        self.setStyleSheet(f"background-color: {plot_bg_color}; border: 2px solid {plot_border_color}; border-radius: 5px;")
        
        # --- Label Styles ---
        self.title_label.setStyleSheet(f"background-color: {plot_border_color}; font-size: 20px; font-weight: bold; font-family: EncodeSans; color: {plot_bg_color}; border-radius: 2px;")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFixedHeight(40)

        label_style_sheet = "font-size: 18px; font-weight: bold; font-family: EncodeSans; background-color: transparent; border: none;"
        self.battery_label.setStyleSheet(f"color: {self.battery_line.get_color()}; {label_style_sheet}")
        self.temperature_label.setStyleSheet(f"color: {self.temp_line.get_color()}; {label_style_sheet}")

        # --- Plot Styling ---
        self.figure.patch.set_facecolor(plot_bg_color)
        
        # Common settings for both axes
        for ax in [self.battery_ax, self.temp_ax]:
            ax.set_facecolor(plot_bg_color)
            for spine in ax.spines.values():
                spine.set_edgecolor(plot_border_color)
            ax.tick_params(axis='x', colors=text_color)
            ax.tick_params(axis='y', colors=text_color)
            ax.grid(True, color=plot_border_color, linestyle='-.', linewidth=0.5)
            ax.set_xlim(0, 90)
            ax.set_xlabel('Time (s)', color=text_color)
        
        # Specific settings for battery axis
        self.battery_ax.set_ylim(0, 12) # 0V to 12V range
        self.battery_ax.set_ylabel('Voltage (V)', color=text_color)
        
        # Specific settings for temperature axis
        self.temp_ax.set_ylim(0, 100) # 0°C to 100°C range
        self.temp_ax.set_ylabel('Temp (°C)', color=text_color)
        
        self.figure.tight_layout(pad=2.0)

    def update(self, battery, temperature):
        """
        Updates the plots with new battery and temperature data.
        """
        self.battery_label.setText(f"Battery: {battery:.2f}V")
        self.temperature_label.setText(f"Temp: {temperature:.2f}°C")
        
        if self.time_step > 90:
            return

        self.time_data.append(self.time_step)
        self.battery_data.append(battery)
        self.temp_data.append(temperature)
        self.time_step += 1

        # Efficiently update line data
        self.battery_line.set_data(self.time_data, self.battery_data)
        self.temp_line.set_data(self.time_data, self.temp_data)
        
        self.canvas.draw()

    def reset(self):
        """
        Resets the graph to its initial state.
        """
        self.time_data = []
        self.battery_data, self.temp_data = [], []
        self.time_step = 0
        self.update(0, 0)

# --- Main execution block for testing this widget by itself ---
def main():
    app = QApplication(sys.argv)
    widget = PackageInfo()
    
    timer = QTimer()
    simulation_step = 0
    
    def update_graph_with_sample_data():
        nonlocal simulation_step
        if simulation_step <= 90:
            # Simulate battery voltage slowly dropping from 9V
            battery = max(0, 9.0 - (simulation_step / 15)) + np.random.uniform(-0.1, 0.1)
            
            # Simulate temperature rising and stabilizing
            temp = min(75, 25 + simulation_step * 1.5) + np.random.uniform(-0.5, 0.5)
            
            widget.update(battery, temp)
            simulation_step += 1
        else:
            timer.stop()

    timer.timeout.connect(update_graph_with_sample_data)
    timer.start(100)
    
    widget.resize(800, 400)
    widget.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
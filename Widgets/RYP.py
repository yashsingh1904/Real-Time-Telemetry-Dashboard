import sys
import numpy as np
import matplotlib.pyplot as plt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QApplication
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

class RollYawPitchWidget(QWidget):
    """
    A widget to display real-time plots for Roll, Yaw, and Pitch data.
    """
    def __init__(self):
        super().__init__()

        # --- Basic Layout Setup ---
        main_layout = QVBoxLayout(self)
        self.label_layout = QHBoxLayout()
        main_layout.setContentsMargins(5, 5, 5, 5)

        # --- Title and Value Labels ---
        self.title_label = QLabel("Roll, Yaw, Pitch")
        self.r_label = QLabel("Roll: 0.00°")
        self.y_label = QLabel("Yaw: 0.00°")
        self.p_label = QLabel("Pitch: 0.00°")

        # --- Matplotlib Figure and Axes Setup ---
        self.figure, self.ax = plt.subplots()
        self.canvas = FigureCanvasQTAgg(self.figure)

        # --- Data Initialization ---
        self.time_data = []
        self.roll_data, self.yaw_data, self.pitch_data = [], [], []
        self.time_step = 0
        
        # Initialize line objects for efficient updates
        self.roll_line, = self.ax.plot([], [], lw=2, label='Roll')
        self.yaw_line, = self.ax.plot([], [], lw=2, label='Yaw')
        self.pitch_line, = self.ax.plot([], [], lw=2, label='Pitch')
        
        # --- Styling ---
        self.apply_styles()
        
        # --- Final Layout Assembly ---
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.canvas)
        main_layout.addLayout(self.label_layout)
        for label in [self.r_label, self.y_label, self.p_label]:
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
        self.r_label.setStyleSheet(f"color: {self.roll_line.get_color()}; {label_style_sheet}")
        self.y_label.setStyleSheet(f"color: {self.yaw_line.get_color()}; {label_style_sheet}")
        self.p_label.setStyleSheet(f"color: {self.pitch_line.get_color()}; {label_style_sheet}")

        # --- Plot Styling ---
        self.figure.patch.set_facecolor(plot_bg_color)
        self.ax.set_facecolor(plot_bg_color)
        for spine in self.ax.spines.values():
            spine.set_edgecolor(plot_border_color)
        self.ax.tick_params(axis='x', colors=text_color)
        self.ax.tick_params(axis='y', colors=text_color)
        self.ax.grid(True, color=plot_border_color, linestyle='-.', linewidth=0.5)
        self.ax.legend(loc='upper right', facecolor=plot_bg_color, edgecolor=plot_border_color, labelcolor=text_color)
        self.ax.set_xlim(0, 90)
        self.ax.set_ylim(-180, 180) # Y-axis range from -180 to 180 degrees
        self.ax.set_xlabel('Time (s)', color=text_color)
        self.ax.set_ylabel('Angle (°)', color=text_color)
        self.figure.tight_layout(pad=1.0)

    def update(self, r, y, p):
        """
        Updates the plot with new roll, yaw, and pitch data.
        """
        # Update labels with the latest values
        self.r_label.setText(f"Roll: {r:.2f}°")
        self.y_label.setText(f"Yaw: {y:.2f}°")
        self.p_label.setText(f"Pitch: {p:.2f}°")
        
        # Stop plotting past the fixed time range
        if self.time_step > 90:
            return

        # Append new data
        self.time_data.append(self.time_step)
        self.roll_data.append(r)
        self.yaw_data.append(y)
        self.pitch_data.append(p)
        self.time_step += 1

        # Efficiently update line data
        self.roll_line.set_data(self.time_data, self.roll_data)
        self.yaw_line.set_data(self.time_data, self.yaw_data)
        self.pitch_line.set_data(self.time_data, self.pitch_data)
        
        self.canvas.draw()

    def reset(self):
        """
        Resets the graph to its initial state.
        """
        self.time_data = []
        self.roll_data, self.yaw_data, self.pitch_data = [], [], []
        self.time_step = 0
        self.update(0, 0, 0)

# --- Main execution block for testing this widget by itself ---
def main():
    """Main function to run the application for testing."""
    app = QApplication(sys.argv)
    widget = RollYawPitchWidget()
    
    # --- Data Simulation using QTimer ---
    timer = QTimer()
    simulation_step = 0
    
    def update_graph_with_sample_data():
        nonlocal simulation_step
        if simulation_step <= 90:
            # Simulate a continuous roll
            roll = (simulation_step * 8) % 360 - 180 # Fast continuous roll
            
            # Simulate a slow gravity turn (pitching over)
            pitch = min(simulation_step * 2, 90) # Pitch from 0 to 90 degrees
            
            # Simulate some yaw oscillation due to wind
            yaw = np.sin(simulation_step * np.pi / 20) * 15 
            
            widget.update(roll, yaw, pitch)
            simulation_step += 1
        else:
            timer.stop()
            print("Simulation finished.")

    timer.timeout.connect(update_graph_with_sample_data)
    timer.start(100) # Update every 100 milliseconds
    
    widget.resize(800, 500)
    widget.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
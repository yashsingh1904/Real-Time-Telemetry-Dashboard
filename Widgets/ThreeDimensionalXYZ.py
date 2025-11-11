import sys
import numpy as np
import matplotlib.pyplot as plt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QApplication
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

class ThreeDimensionalXyzWidget(QWidget):
    """
    A widget to display a 3D vector plot and a 2D time-series plot for 3-axis data (e.g., Gyroscope).
    """
    def __init__(self, name="Default"):
        super().__init__()

        # --- Basic Layout Setup ---
        main_layout = QVBoxLayout(self)
        graph_layout = QHBoxLayout()
        self.label_layout = QHBoxLayout()
        main_layout.setContentsMargins(5, 5, 5, 5)

        # --- Title and Value Labels ---
        self.name_label = QLabel(name)
        self.x_label = QLabel("X: 0.00")
        self.y_label = QLabel("Y: 0.00")
        self.z_label = QLabel("Z: 0.00")

        # --- 3D Vector Plot Setup ---
        self.figure3d = plt.Figure()
        self.canvas3d = FigureCanvasQTAgg(self.figure3d)
        self.ax3d = self.figure3d.add_subplot(111, projection='3d')
        self.ax3d.view_init(elev=20, azim=45)
        
        # --- 2D Line Plot Setup ---
        self.figure2d, self.ax2d = plt.subplots()
        self.canvas2d = FigureCanvasQTAgg(self.figure2d)

        # --- Data Initialization ---
        self.time_data = []
        self.x_data, self.y_data, self.z_data = [], [], []
        self.time_step = 0
        
        # Initialize line objects for the 2D plot for efficient updates
        self.x_line, = self.ax2d.plot([], [], lw=2, label='X')
        self.y_line, = self.ax2d.plot([], [], lw=2, label='Y')
        self.z_line, = self.ax2d.plot([], [], lw=2, label='Z')

        # --- Styling ---
        self.apply_styles()

        # --- Final Layout Assembly ---
        main_layout.addWidget(self.name_label)
        main_layout.addLayout(graph_layout)
        main_layout.addLayout(self.label_layout)
        graph_layout.addWidget(self.canvas2d, 2)
        graph_layout.addWidget(self.canvas3d, 1)
        for label in [self.x_label, self.y_label, self.z_label]:
            self.label_layout.addWidget(label)
        
        self.update_3d_plot(0, 0, 0)

    def apply_styles(self):
        # --- Theme Colors ---
        plot_border_color = '#ff0000'
        plot_bg_color = '#201702'
        text_color = '#fdb513'
        
        self.setStyleSheet(f"background-color: {plot_bg_color}; border: 2px solid {plot_border_color}; border-radius: 5px;")
        
        # --- Label Styles ---
        self.name_label.setStyleSheet(f"background-color: {plot_border_color}; font-size: 20px; font-weight: bold; font-family: EncodeSans; color: {plot_bg_color}; border-radius: 2px;")
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setFixedHeight(40)

        label_style_sheet = "font-size: 18px; font-weight: bold; font-family: EncodeSans; background-color: transparent; border: none;"
        self.x_label.setStyleSheet(f"color: {self.x_line.get_color()}; {label_style_sheet}")
        self.y_label.setStyleSheet(f"color: {self.y_line.get_color()}; {label_style_sheet}")
        self.z_label.setStyleSheet(f"color: {self.z_line.get_color()}; {label_style_sheet}")

        # --- 3D Plot Styling ---
        self.figure3d.patch.set_facecolor(plot_bg_color)
        self.ax3d.set_facecolor(plot_bg_color)
        self.ax3d.set_xlim([-360, 360]); self.ax3d.set_ylim([-360, 360]); self.ax3d.set_zlim([-360, 360])
        self.ax3d.set_xlabel('X', color=text_color); self.ax3d.set_ylabel('Y', color=text_color); self.ax3d.set_zlabel('Z', color=text_color)
        for axis in [self.ax3d.xaxis, self.ax3d.yaxis, self.ax3d.zaxis]:
            axis.pane.fill = False
            axis.line.set_color(text_color)
        self.ax3d.tick_params(colors=text_color)

        # --- 2D Plot Styling ---
        self.figure2d.patch.set_facecolor(plot_bg_color)
        self.ax2d.set_facecolor(plot_bg_color)
        for spine in self.ax2d.spines.values():
            spine.set_edgecolor(plot_border_color)
        self.ax2d.tick_params(axis='x', colors=text_color)
        self.ax2d.tick_params(axis='y', colors=text_color)
        self.ax2d.grid(True, color=plot_border_color, linestyle='-.', linewidth=0.5)
        self.ax2d.legend(loc='upper right', facecolor=plot_bg_color, edgecolor=plot_border_color, labelcolor=text_color)
        self.ax2d.set_xlim(0, 90)
        self.ax2d.set_ylim(-360, 360)
        self.ax2d.set_xlabel('Time (s)', color=text_color)
        self.ax2d.set_ylabel('Angular Velocity (°/s)', color=text_color)
        self.figure2d.tight_layout(pad=2.0)
        
    def update(self, x, y, z):
        self.x_label.setText(f"X: {x:.2f}")
        self.y_label.setText(f"Y: {y:.2f}")
        self.z_label.setText(f"Z: {z:.2f}")
        
        self.update_3d_plot(x, y, z)
        self.update_2d_plot(x, y, z)

    def update_3d_plot(self, x, y, z):
        self.ax3d.clear()
        self.ax3d.quiver(0, 0, 0, x, 0, 0, color=self.x_line.get_color(), arrow_length_ratio=0.1)
        self.ax3d.quiver(0, 0, 0, 0, y, 0, color=self.y_line.get_color(), arrow_length_ratio=0.1)
        self.ax3d.quiver(0, 0, 0, 0, 0, z, color=self.z_line.get_color(), arrow_length_ratio=0.1)
        self.ax3d.quiver(0, 0, 0, x, y, z, color='white', linestyle='--', arrow_length_ratio=0.1)
        self.canvas3d.draw()

    def update_2d_plot(self, x, y, z):
        if self.time_step > 90:
            return

        self.time_data.append(self.time_step)
        self.x_data.append(x)
        self.y_data.append(y)
        self.z_data.append(z)
        self.time_step += 1

        self.x_line.set_data(self.time_data, self.x_data)
        self.y_line.set_data(self.time_data, self.y_data)
        self.z_line.set_data(self.time_data, self.z_data)
        
        self.canvas2d.draw()

    def reset(self):
        self.time_data = []
        self.x_data, self.y_data, self.z_data = [], [], []
        self.time_step = 0
        self.update(0, 0, 0)

# --- Main execution block for testing this widget by itself ---
def main():
    app = QApplication(sys.argv)
    widget = ThreeDimensionalXyzWidget("Gyroscope")
    
    timer = QTimer()
    simulation_step = 0
    
    def update_graph_with_sample_data():
        nonlocal simulation_step
        if simulation_step <= 90:
            x = np.sin(simulation_step * np.pi / 30) * 300 + np.random.randn() * 10
            y = np.cos(simulation_step * np.pi / 45) * 250 + np.random.randn() * 10
            z = np.sin(simulation_step * np.pi / 15) * 350 + np.random.randn() * 10
            
            widget.update(x, y, z)
            simulation_step += 1
        else:
            timer.stop()

    timer.timeout.connect(update_graph_with_sample_data)
    timer.start(100)
    
    widget.resize(1000, 600)
    widget.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
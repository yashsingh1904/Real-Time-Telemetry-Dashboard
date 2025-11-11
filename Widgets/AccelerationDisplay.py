import sys
import numpy as np
import matplotlib.pyplot as plt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QApplication
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

class AccelerationDisplay(QWidget):
    """
    A widget to display a 3D vector plot and a 2D time-series plot for acceleration.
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
        self.sum_label = QLabel("Total: 0.00")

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
        self.x_data, self.y_data, self.z_data, self.sum_data = [], [], [], []
        self.time_step = 0
        
        # Initialize line objects for the 2D plot for efficient updates
        self.x_line, = self.ax2d.plot([], [], lw=2, label='X')
        self.y_line, = self.ax2d.plot([], [], lw=2, label='Y')
        self.z_line, = self.ax2d.plot([], [], lw=2, label='Z')
        self.sum_line, = self.ax2d.plot([], [], lw=2, label='Total', color='white', linestyle='--')

        # --- Styling ---
        self.apply_styles()

        # --- Final Layout Assembly ---
        main_layout.addWidget(self.name_label)
        main_layout.addLayout(graph_layout)
        main_layout.addLayout(self.label_layout)
        graph_layout.addWidget(self.canvas2d, 2) # More space for the line plot
        graph_layout.addWidget(self.canvas3d, 1) # Less space for the 3D plot
        for label in [self.x_label, self.y_label, self.z_label, self.sum_label]:
            self.label_layout.addWidget(label)
        
        # Initialize the 3D plot with zero vectors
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
        self.sum_label.setStyleSheet(f"color: white; {label_style_sheet}")

        # --- 3D Plot Styling ---
        self.figure3d.patch.set_facecolor(plot_bg_color)
        self.ax3d.set_facecolor(plot_bg_color)
        self.ax3d.set_xlim([-30, 30]); self.ax3d.set_ylim([-30, 30]); self.ax3d.set_zlim([-30, 30])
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
        self.ax2d.set_ylim(-30, 30)
        self.ax2d.set_xlabel('Time (s)', color=text_color)
        self.ax2d.set_ylabel('Acceleration (m/s²)', color=text_color)
        self.figure2d.tight_layout(pad=2.0)
        
    def update(self, x, y, z, sum_value):
        # Update labels with the latest values
        self.x_label.setText(f"X: {x:.2f}")
        self.y_label.setText(f"Y: {y:.2f}")
        self.z_label.setText(f"Z: {z:.2f}")
        self.sum_label.setText(f"Total: {sum_value:.2f}")
        
        # Efficiently update the 3D and 2D plots
        self.update_3d_plot(x, y, z)
        self.update_2d_plot(x, y, z, sum_value)

    def update_3d_plot(self, x, y, z):
        self.ax3d.clear() # Clearing is necessary for quiver plots
        self.ax3d.quiver(0, 0, 0, x, 0, 0, color=self.x_line.get_color(), arrow_length_ratio=0.1)
        self.ax3d.quiver(0, 0, 0, 0, y, 0, color=self.y_line.get_color(), arrow_length_ratio=0.1)
        self.ax3d.quiver(0, 0, 0, 0, 0, z, color=self.z_line.get_color(), arrow_length_ratio=0.1)
        self.ax3d.quiver(0, 0, 0, x, y, z, color='white', linestyle='--', arrow_length_ratio=0.1)
        self.canvas3d.draw()

    def update_2d_plot(self, x, y, z, sum_value):
        if self.time_step > 90:
            return

        # Update the line graph data
        self.time_data.append(self.time_step)
        self.x_data.append(x)
        self.y_data.append(y)
        self.z_data.append(z)
        self.sum_data.append(sum_value)
        self.time_step += 1

        # Efficiently update line data instead of redrawing the whole plot
        self.x_line.set_data(self.time_data, self.x_data)
        self.y_line.set_data(self.time_data, self.y_data)
        self.z_line.set_data(self.time_data, self.z_data)
        self.sum_line.set_data(self.time_data, self.sum_data)
        
        self.canvas2d.draw()

    def reset(self):
        self.time_data = []
        self.x_data, self.y_data, self.z_data, self.sum_data = [], [], [], []
        self.time_step = 0
        self.update(0, 0, 0, 0)

# --- Main execution block for testing this widget by itself ---
def main():
    """Main function to run the application for testing."""
    app = QApplication(sys.argv)
    widget = AccelerationDisplay("Gyroscope")
    
    # --- Data Simulation using QTimer ---
    timer = QTimer()
    simulation_step = 0
    
    def update_graph_with_sample_data():
        nonlocal simulation_step
        if simulation_step <= 90:
            x = np.sin(simulation_step * np.pi / 45) * 20 + np.random.randn()
            y = np.cos(simulation_step * np.pi / 45) * 15 + np.random.randn()
            z = np.sin(simulation_step * np.pi / 20) * 10 + np.random.randn()
            total = np.sqrt(x**2 + y**2 + z**2)
            
            widget.update(x, y, z, total)
            simulation_step += 1
        else:
            timer.stop()
            print("Simulation finished.")

    timer.timeout.connect(update_graph_with_sample_data)
    timer.start(100) # Update every 100 milliseconds
    
    widget.resize(1000, 600)
    widget.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
import sys
import numpy as np
import matplotlib.pyplot as plt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QApplication
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

class Altitude(QWidget):
    """
    A widget to display a real-time plot of altitude data.
    """
    def __init__(self, name: str, color="#00ffff"):
        super().__init__()
        self.name = name
        self.color = color

        # --- Layout setup ---
        self.subWidget = QWidget()
        main_layout = QVBoxLayout(self.subWidget)
        self.subWidgetLayout = QVBoxLayout(self)
        self.subWidgetLayout.addWidget(self.subWidget)
        self.subWidgetLayout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(5)

        # --- Title Label ---
        self.altitude_label = QLabel(f"{name} Altitude")
        self.altitude_label.setAlignment(Qt.AlignCenter)
        self.altitude_label.setFixedHeight(40)

        # --- Current Value Label ---
        self.currentValueLabel = QLabel("0.00m")
        self.currentValueLabel.setAlignment(Qt.AlignCenter)

        # --- Matplotlib Figure and Axes ---
        self.figure, self.ax = plt.subplots()
        self.canvas = FigureCanvasQTAgg(self.figure)

        # --- Data Initialization ---
        self.altitude_line, = self.ax.plot([], [], color=self.color, lw=2, label=name)
        self.altitude_data = []
        self.time_range = []
        self.time_step = 0

        # --- Styling ---
        plot_border_color = '#ff0000'
        plot_bg_color = '#201702'
        text_color = '#fdb513'
        
        self.setStyleSheet(f"background-color: {plot_bg_color}; border: 2px solid {plot_border_color}; border-radius: 5px;")
        
        self.altitude_label.setStyleSheet(
            f"background-color: {plot_border_color}; font-size: 20px; font-weight: bold; font-family: EncodeSans; color: {plot_bg_color}; border-radius: 2px;")
            
        self.currentValueLabel.setStyleSheet(
            f"color: {self.color}; font-size: 24px; font-weight: bold; font-family: EncodeSans; background-color: transparent; border: none;")

        # Style the plot to match the theme
        self.figure.patch.set_facecolor(plot_bg_color)
        self.ax.set_facecolor(plot_bg_color)
        self.ax.spines['top'].set_color(plot_border_color)
        self.ax.spines['right'].set_color(plot_border_color)
        self.ax.spines['left'].set_color(plot_border_color)
        self.ax.spines['bottom'].set_color(plot_border_color)
        self.ax.tick_params(axis='x', colors=text_color)
        self.ax.tick_params(axis='y', colors=text_color)
        self.ax.grid(True, color=plot_border_color, linestyle='-.', linewidth=0.5)

        # Set axis limits and labels once during initialization for efficiency
        self.ax.set_xlim(0, 90)
        self.ax.set_ylim(0, 1100)
        self.ax.set_xlabel('Time (s)', color=text_color)
        self.ax.set_ylabel('Height (m)', color=text_color)
        
        # Add a visible target line and legend
        self.ax.axhline(y=900, color='red', linestyle='--', linewidth=2)
        self.ax.legend(loc='upper left', facecolor=plot_bg_color, edgecolor=plot_border_color, labelcolor=text_color)

        # --- Final Layout ---
        main_layout.addWidget(self.altitude_label)
        main_layout.addWidget(self.canvas)
        main_layout.addWidget(self.currentValueLabel)

    def update(self, altitudeData: float):
        """
        Updates the plot with a new altitude data point.
        """
        # For live data, you would use a real time value.
        # For this fixed-axis plot, we just use a step counter.
        if self.time_step > 90:
            # If you want the graph to scroll, you'd implement that logic here.
            # For now, it just stops plotting past 90s.
            return
            
        self.altitude_data.append(altitudeData)
        self.time_range.append(self.time_step)
        self.time_step += 1

        self.altitude_line.set_data(self.time_range, self.altitude_data)
        self.currentValueLabel.setText(f"{altitudeData:.2f}m")
        
        # Redraw the canvas to show the new data
        self.canvas.draw()

    def reset(self):
        """
        Resets the graph to its initial state.
        """
        self.altitude_data = []
        self.time_range = []
        self.time_step = 0
        self.altitude_line.set_data([], [])
        self.currentValueLabel.setText("0.00m")
        self.canvas.draw()

# --- Main execution block for testing this widget by itself ---
def main():
    """Main function to run the application for testing."""
    app = QApplication(sys.argv)
    widget = Altitude(name="Rocket Altitude", color="#00ffff")

    # --- Data Simulation using QTimer ---
    timer = QTimer()
    simulation_step = 0
    
    def update_graph_with_sample_data():
        nonlocal simulation_step
        if simulation_step <= 90:
            # Simulate a simple launch profile: up then down
            if simulation_step < 45:
                altitude = -(1000/45**2) * (simulation_step - 45)**2 + 1000
            else:
                altitude = -(1000/(45**2)) * (simulation_step - 45)**2 + 1000
            
            # Add some random noise for realism
            altitude += np.random.uniform(-10, 10)
            
            # Update the widget with the new data point
            widget.update(max(0, altitude))
            simulation_step += 1
        else:
            timer.stop()
            print("Simulation finished.")

    timer.timeout.connect(update_graph_with_sample_data)
    timer.start(100)  # Update every 100 milliseconds

    widget.resize(600, 500)
    widget.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
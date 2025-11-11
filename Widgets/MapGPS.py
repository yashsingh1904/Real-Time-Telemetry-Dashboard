import folium
from PySide6.QtCore import *
from PySide6.QtWidgets import *
from PySide6.QtGui import *
from PySide6.QtWebEngineWidgets import QWebEngineView

class MapGPS(QWidget):
    def __init__(self, name):
        super().__init__()
        self.name = name
        dtu_location = [28.7504, 77.1177] # Delhi Technological University
        map = folium.Map(location=dtu_location, zoom_start=15)
        folium.Marker(dtu_location, popup="Delhi Technological University").add_to(map)
        map.save(f"./Assets/map_{name}.html")

        self.layout = QVBoxLayout(self)
        self.setLayout(self.layout)

        self.web = QWebEngineView()
        self.web.setHtml(open(f"./Assets/map_{name}.html").read())

        self.layout.addWidget(self.web)


    def update(self, location):
        map = folium.Map(location=location, zoom_start=12)
        folium.Marker(location, popup=self.name).add_to(map)
        map.save(f"./Assets/map_{self.name}.html")
        self.web.setHtml(open(f"./Assets/map_{self.name}.html").read())
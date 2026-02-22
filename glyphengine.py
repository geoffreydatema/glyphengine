import sys
import random
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QPushButton, QSlider, QLabel, 
                               QGraphicsView, QGraphicsScene, QFileDialog,
                               QComboBox)
from PySide6.QtGui import QPainter, QPen, QColor, QImage, QBrush
from PySide6.QtCore import Qt

class GlyphGeneratorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # ==========================================
        # CONFIGURATION VARIABLES
        # ==========================================
        self.base_height = 200           
        self.preview_height = 32         
        self.canvas_padding = 10         
        
        self.default_stroke_width = 6    
        self.default_density = 10        
        self.max_seed = 4096             # Maximum value for the random seed
        
        self.grid_configs = {
            0: (3, 3), # 1:1 Square
            1: (5, 3), # 2:3 A bit wider
            2: (9, 3)  # 1:3 Quite wide
        }
        # ==========================================

        self.setWindowTitle("Conlang Glyph Generator")
        self.resize(1280, 720)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # --- TOP ROW: CONTROLS ---
        controls_panel = QWidget()
        controls_layout = QHBoxLayout(controls_panel)

        # 1. Aspect Ratio
        self.ratio_label = QLabel("Glyph Shape:")
        controls_layout.addWidget(self.ratio_label)
        
        self.ratio_combo = QComboBox()
        self.ratio_combo.addItem("1:1 (Square)")
        self.ratio_combo.addItem("2:3 (A bit wider)")
        self.ratio_combo.addItem("1:3 (Quite wide)")
        self.ratio_combo.currentIndexChanged.connect(self.update_canvas_size)
        controls_layout.addWidget(self.ratio_combo)

        # 2. Seed Slider (NEW)
        self.seed_label = QLabel("Seed: 1")
        controls_layout.addWidget(self.seed_label)
        
        self.seed_slider = QSlider(Qt.Orientation.Horizontal)
        self.seed_slider.setMinimum(1)
        self.seed_slider.setMaximum(self.max_seed)
        self.seed_slider.setValue(1)
        self.seed_slider.setFixedWidth(120)
        self.seed_slider.valueChanged.connect(self.update_seed_label)
        controls_layout.addWidget(self.seed_slider)

        # 3. Stroke Width
        self.width_label = QLabel(f"Stroke Width: {self.default_stroke_width}")
        controls_layout.addWidget(self.width_label)
        
        self.width_slider = QSlider(Qt.Orientation.Horizontal)
        self.width_slider.setMinimum(1)
        self.width_slider.setMaximum(20)
        self.width_slider.setValue(self.default_stroke_width)
        self.width_slider.setFixedWidth(100)
        self.width_slider.valueChanged.connect(self.update_width_label)
        controls_layout.addWidget(self.width_slider)

        # 4. Density
        self.density_label = QLabel(f"Density: {self.default_density}")
        controls_layout.addWidget(self.density_label)
        
        self.density_slider = QSlider(Qt.Orientation.Horizontal)
        self.density_slider.setMinimum(1)
        self.density_slider.setMaximum(25) 
        self.density_slider.setValue(self.default_density)
        self.density_slider.setFixedWidth(100)
        self.density_slider.valueChanged.connect(self.update_density_label)
        controls_layout.addWidget(self.density_slider)

        # 5. Buttons
        self.generate_btn = QPushButton("Randomize Seed")
        self.generate_btn.clicked.connect(self.randomize_seed)
        controls_layout.addWidget(self.generate_btn)

        self.save_btn = QPushButton("Save Image")
        self.save_btn.clicked.connect(self.save_image)
        controls_layout.addWidget(self.save_btn)

        controls_layout.addStretch()

        # --- BOTTOM AREA: CANVAS & PREVIEW ---
        canvas_panel = QWidget()
        canvas_layout = QVBoxLayout(canvas_panel)
        
        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor("white")))

        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.preview_view = QGraphicsView(self.scene)
        self.preview_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.preview_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.preview_view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.preview_view.setStyleSheet("border: 1px solid lightgray;")

        large_wrapper = QHBoxLayout()
        large_wrapper.addStretch()
        large_wrapper.addWidget(self.view)
        large_wrapper.addStretch()

        small_wrapper = QHBoxLayout()
        small_wrapper.addStretch()
        small_wrapper.addWidget(self.preview_view)
        small_wrapper.addStretch()

        canvas_layout.addLayout(large_wrapper)
        canvas_layout.addSpacing(20)
        canvas_layout.addLayout(small_wrapper)
        canvas_layout.addStretch()

        main_layout.addWidget(controls_panel)
        main_layout.addWidget(canvas_panel)
        
        main_layout.setStretch(0, 0) 
        main_layout.setStretch(1, 1) 

        self.update_canvas_size()

    # --- UI UPDATE METHODS ---
    def update_seed_label(self, value):
        self.seed_label.setText(f"Seed: {value}")
        self.generate_random_glyph()

    def update_width_label(self, value):
        self.width_label.setText(f"Stroke Width: {value}")
        self.generate_random_glyph()

    def update_density_label(self, value):
        self.density_label.setText(f"Density: {value}")
        self.generate_random_glyph()

    def randomize_seed(self):
        # Pick a random seed and update the slider. 
        # The slider's valueChanged signal will automatically trigger the drawing!
        new_seed = random.randint(1, self.max_seed)
        self.seed_slider.setValue(new_seed)

    def update_canvas_size(self):
        index = self.ratio_combo.currentIndex()
        if index == 0:   
            width = self.base_height
        elif index == 1: 
            width = int(self.base_height * 1.5)
        else:            
            width = int(self.base_height * 3)
            
        self.scene.setSceneRect(0, 0, width, self.base_height)
        self.view.setFixedSize(width + 2, self.base_height + 2) 
        
        scale_factor = self.preview_height / self.base_height
        preview_width = width * scale_factor
        
        self.preview_view.setFixedSize(int(preview_width + 2), int(self.preview_height + 2))
        self.preview_view.resetTransform()
        self.preview_view.scale(scale_factor, scale_factor)
        
        self.generate_random_glyph()

    # --- DRAWING LOGIC ---
    def generate_random_glyph(self):
        self.scene.clear()
        
        # 1. Reset the random engine using the seed slider's value
        current_seed = self.seed_slider.value()
        random.seed(current_seed)
        
        stroke_width = self.width_slider.value()
        num_strokes = self.density_slider.value()
        
        pen = QPen(QColor("black"))
        pen.setWidth(stroke_width)
        pen.setCapStyle(Qt.PenCapStyle.SquareCap)   
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin) 

        w = self.scene.width()
        h = self.scene.height()
        pad = self.canvas_padding
        
        ratio_index = self.ratio_combo.currentIndex()
        cols, rows = self.grid_configs[ratio_index]
        
        x_coords = [pad + i * ((w - 2 * pad) / (cols - 1)) for i in range(cols)]
        y_coords = [pad + i * ((h - 2 * pad) / (rows - 1)) for i in range(rows)]
        
        grid_points = [(x, y) for x in x_coords for y in y_coords]

        # 2. Because the seed is locked above, this loop will always pick 
        # the exact same sequence of points for a given seed number.
        for _ in range(num_strokes):
            p1, p2 = random.sample(grid_points, 2)
            self.scene.addLine(p1[0], p1[1], p2[0], p2[1], pen)

    def save_image(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Glyph", "", "PNG Files (*.png);;JPEG Files (*.jpg)")
        if file_path:
            image = QImage(self.scene.sceneRect().size().toSize(), QImage.Format.Format_ARGB32)
            image.fill(Qt.GlobalColor.white)
            
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            self.scene.render(painter)
            painter.end()
            image.save(file_path)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GlyphGeneratorApp()
    window.show()
    sys.exit(app.exec())
"""
Enhanced GUI for Multi-Channel Image Fusion and Colocalization Analysis
Professional user interface with smooth interactions
"""

import napari
import numpy as np
from pathlib import Path
from PIL import Image
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                            QLabel, QSlider, QComboBox, QGroupBox, QFileDialog,
                            QTextEdit, QTabWidget, QProgressBar, QCheckBox,
                            QSpinBox, QDoubleSpinBox, QListWidget, QSplitter,
                            QFrame, QScrollArea, QRadioButton, QButtonGroup)
from qtpy.QtCore import Qt, QTimer, Signal
from qtpy.QtGui import QFont, QColor, QPalette
from scipy.stats import pearsonr
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import warnings
warnings.filterwarnings('ignore')


class ColocalizationAnalyzer:
    """Colocalization analysis engine"""
    
    @staticmethod
    def calculate_pearson(channel1, channel2, mask=None):
        """Calculate Pearson correlation coefficient"""
        if mask is not None:
            channel1 = channel1[mask]
            channel2 = channel2[mask]
        
        c1_flat = channel1.flatten()
        c2_flat = channel2.flatten()
        
        non_zero = (c1_flat > 0) & (c2_flat > 0)
        c1_flat = c1_flat[non_zero]
        c2_flat = c2_flat[non_zero]
        
        if len(c1_flat) < 2:
            return 0.0
        
        correlation, _ = pearsonr(c1_flat, c2_flat)
        return correlation
    
    @staticmethod
    def calculate_manders(channel1, channel2, threshold1=None, threshold2=None):
        """Calculate Manders colocalization coefficients"""
        if threshold1 is None:
            threshold1 = np.mean(channel1)
        if threshold2 is None:
            threshold2 = np.mean(channel2)
        
        mask1 = channel1 > threshold1
        mask2 = channel2 > threshold2
        colocalized = mask1 & mask2
        
        m1 = np.sum(channel1[colocalized]) / np.sum(channel1[mask1]) if np.sum(channel1[mask1]) > 0 else 0
        m2 = np.sum(channel2[colocalized]) / np.sum(channel2[mask2]) if np.sum(channel2[mask2]) > 0 else 0
        
        return m1, m2
    
    @staticmethod
    def calculate_overlap_coefficient(channel1, channel2):
        """Calculate overlap coefficient"""
        c1_flat = channel1.flatten()
        c2_flat = channel2.flatten()
        
        non_zero = (c1_flat > 0) & (c2_flat > 0)
        c1_flat = c1_flat[non_zero]
        c2_flat = c2_flat[non_zero]
        
        if len(c1_flat) == 0:
            return 0.0, 0.0
        
        k1 = np.sum(c1_flat * c2_flat) / np.sum(c1_flat * c1_flat) if np.sum(c1_flat * c1_flat) > 0 else 0
        k2 = np.sum(c1_flat * c2_flat) / np.sum(c2_flat * c2_flat) if np.sum(c2_flat * c2_flat) > 0 else 0
        
        return k1, k2


class ScatterPlotWidget(QWidget):
    """Custom widget for scatter plot visualization"""
    
    def __init__(self):
        super().__init__()
        self.figure = Figure(figsize=(6, 6), facecolor='#f0f0f0')
        self.canvas = FigureCanvas(self.figure)
        
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
        
    def plot_colocalization(self, channel1, channel2, title="Channel Colocalization"):
        """Create scatter plot"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        c1_flat = channel1.flatten()
        c2_flat = channel2.flatten()
        
        # Subsample for performance
        if len(c1_flat) > 10000:
            indices = np.random.choice(len(c1_flat), 10000, replace=False)
            c1_flat = c1_flat[indices]
            c2_flat = c2_flat[indices]
        
        ax.scatter(c1_flat, c2_flat, alpha=0.3, s=2, c='#2E86AB')
        ax.set_xlabel('Channel 1 Intensity', fontsize=10, fontweight='bold')
        ax.set_ylabel('Channel 2 Intensity', fontsize=10, fontweight='bold')
        ax.set_title(title, fontsize=12, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, linestyle='--')
        
        # Calculate and display correlation
        if len(c1_flat) > 1:
            correlation, _ = pearsonr(c1_flat, c2_flat)
            ax.text(0.05, 0.95, f'Pearson R: {correlation:.3f}', 
                   transform=ax.transAxes, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='white', alpha=0.8),
                   fontsize=10, fontweight='bold')
        
        self.canvas.draw()


class ControlPanel(QWidget):
    """Main control panel with all analysis controls"""
    
    analysis_requested = Signal(str, str)  # Signal for analysis request
    
    def __init__(self, viewer):
        super().__init__()
        self.viewer = viewer
        self.channels = {}
        self.analyzer = ColocalizationAnalyzer()
        
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        
        # Title
        title = QLabel("Multi-Channel Analysis & Colocalization")
        title.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #2E86AB; padding: 10px; background-color: #E8F4F8; border-radius: 5px;")
        main_layout.addWidget(title)
        
        # Create tabs for organized controls
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #2E86AB;
                border-radius: 5px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #E8F4F8;
                padding: 10px 20px;
                margin-right: 5px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #2E86AB;
                color: white;
                font-weight: bold;
            }
        """)
        
        # Tab 1: Load Images
        load_tab = self.create_load_tab()
        tabs.addTab(load_tab, "📁 Load Images")
        
        # Tab 2: Analysis
        analysis_tab = self.create_analysis_tab()
        tabs.addTab(analysis_tab, "🔬 Analysis")
        
        # Tab 3: Visualization
        viz_tab = self.create_visualization_tab()
        tabs.addTab(viz_tab, "📊 Visualization")
        
        # Tab 4: Results
        results_tab = self.create_results_tab()
        tabs.addTab(results_tab, "📈 Results")
        
        main_layout.addWidget(tabs)
        
        # Status bar at bottom
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("""
            padding: 8px;
            background-color: #4CAF50;
            color: white;
            border-radius: 5px;
            font-weight: bold;
        """)
        main_layout.addWidget(self.status_label)
        
        self.setLayout(main_layout)
        self.setMinimumWidth(400)
        
    def create_load_tab(self):
        """Create image loading tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Load Images Group
        load_group = QGroupBox("Load Images")
        load_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2E86AB;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                color: #2E86AB;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        load_layout = QVBoxLayout()
        
        # Load RGB Image
        btn_load_rgb = QPushButton("📷 Load RGB Image")
        btn_load_rgb.setStyleSheet(self.get_button_style())
        btn_load_rgb.clicked.connect(self.load_rgb_image)
        load_layout.addWidget(btn_load_rgb)
        
        # Load Multi-channel TIFF
        btn_load_tiff = QPushButton("🔬 Load Multi-Channel TIFF")
        btn_load_tiff.setStyleSheet(self.get_button_style())
        btn_load_tiff.clicked.connect(self.load_multichannel_tiff)
        load_layout.addWidget(btn_load_tiff)
        
        # Load from folder
        btn_load_folder = QPushButton("📁 Load from Images Folder")
        btn_load_folder.setStyleSheet(self.get_button_style())
        btn_load_folder.clicked.connect(self.load_from_folder)
        load_layout.addWidget(btn_load_folder)
        
        # Load synthetic data
        btn_load_synthetic = QPushButton("🎲 Load Synthetic Data")
        btn_load_synthetic.setStyleSheet(self.get_button_style())
        btn_load_synthetic.clicked.connect(self.load_synthetic_data)
        load_layout.addWidget(btn_load_synthetic)
        
        load_group.setLayout(load_layout)
        layout.addWidget(load_group)
        
        # Loaded Channels List
        channels_group = QGroupBox("Loaded Channels")
        channels_group.setStyleSheet(load_group.styleSheet())
        channels_layout = QVBoxLayout()
        
        self.channels_list = QListWidget()
        self.channels_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #ccc;
                border-radius: 3px;
                padding: 5px;
            }
            QListWidget::item:selected {
                background-color: #2E86AB;
                color: white;
            }
        """)
        channels_layout.addWidget(self.channels_list)
        
        btn_clear = QPushButton("🗑️ Clear All Channels")
        btn_clear.setStyleSheet(self.get_button_style("#e74c3c"))
        btn_clear.clicked.connect(self.clear_channels)
        channels_layout.addWidget(btn_clear)
        
        channels_group.setLayout(channels_layout)
        layout.addWidget(channels_group)
        
        layout.addStretch()
        tab.setLayout(layout)
        return tab
    
    def create_analysis_tab(self):
        """Create analysis controls tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Channel Selection
        selection_group = QGroupBox("Select Channels for Analysis")
        selection_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2E86AB;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                color: #2E86AB;
            }
        """)
        selection_layout = QVBoxLayout()
        
        # Channel 1 selection
        ch1_layout = QHBoxLayout()
        ch1_layout.addWidget(QLabel("Channel 1:"))
        self.channel1_combo = QComboBox()
        self.channel1_combo.setStyleSheet("padding: 5px; border: 1px solid #ccc; border-radius: 3px;")
        ch1_layout.addWidget(self.channel1_combo)
        selection_layout.addLayout(ch1_layout)
        
        # Channel 2 selection
        ch2_layout = QHBoxLayout()
        ch2_layout.addWidget(QLabel("Channel 2:"))
        self.channel2_combo = QComboBox()
        self.channel2_combo.setStyleSheet("padding: 5px; border: 1px solid #ccc; border-radius: 3px;")
        ch2_layout.addWidget(self.channel2_combo)
        selection_layout.addLayout(ch2_layout)
        
        selection_group.setLayout(selection_layout)
        layout.addWidget(selection_group)
        
        # Analysis Options
        options_group = QGroupBox("Analysis Options")
        options_group.setStyleSheet(selection_group.styleSheet())
        options_layout = QVBoxLayout()
        
        self.auto_threshold_check = QCheckBox("Auto Threshold")
        self.auto_threshold_check.setChecked(True)
        options_layout.addWidget(self.auto_threshold_check)
        
        self.show_mask_check = QCheckBox("Show Colocalization Mask")
        self.show_mask_check.setChecked(True)
        options_layout.addWidget(self.show_mask_check)
        
        self.show_scatter_check = QCheckBox("Show Scatter Plot")
        self.show_scatter_check.setChecked(True)
        options_layout.addWidget(self.show_scatter_check)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        # Analyze Button
        btn_analyze = QPushButton("🔬 Run Colocalization Analysis")
        btn_analyze.setStyleSheet(self.get_button_style("#4CAF50"))
        btn_analyze.setMinimumHeight(50)
        btn_analyze.clicked.connect(self.run_analysis)
        layout.addWidget(btn_analyze)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #2E86AB;
                border-radius: 5px;
                text-align: center;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        layout.addStretch()
        tab.setLayout(layout)
        return tab
    
    def create_visualization_tab(self):
        """Create visualization controls tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Blending Mode
        blend_group = QGroupBox("Blending Mode")
        blend_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2E86AB;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        blend_layout = QVBoxLayout()
        
        self.blend_combo = QComboBox()
        self.blend_combo.addItems(['additive', 'translucent', 'opaque'])
        self.blend_combo.setStyleSheet("padding: 5px;")
        self.blend_combo.currentTextChanged.connect(self.update_blending)
        blend_layout.addWidget(self.blend_combo)
        
        blend_group.setLayout(blend_layout)
        layout.addWidget(blend_group)
        
        # Colormap Selection
        colormap_group = QGroupBox("Channel Colormaps")
        colormap_group.setStyleSheet(blend_group.styleSheet())
        colormap_layout = QVBoxLayout()
        
        colormaps = ['red', 'green', 'blue', 'magenta', 'cyan', 'yellow', 'gray', 'viridis']
        
        for i in range(3):
            h_layout = QHBoxLayout()
            h_layout.addWidget(QLabel(f"Channel {i+1}:"))
            combo = QComboBox()
            combo.addItems(colormaps)
            combo.setCurrentIndex(i)
            combo.setStyleSheet("padding: 5px;")
            h_layout.addWidget(combo)
            colormap_layout.addLayout(h_layout)
            setattr(self, f'colormap{i+1}_combo', combo)
        
        colormap_group.setLayout(colormap_layout)
        layout.addWidget(colormap_group)
        
        # Quick Actions
        actions_group = QGroupBox("Quick Actions")
        actions_group.setStyleSheet(blend_group.styleSheet())
        actions_layout = QVBoxLayout()
        
        btn_reset_view = QPushButton("🔄 Reset View")
        btn_reset_view.setStyleSheet(self.get_button_style())
        btn_reset_view.clicked.connect(lambda: self.viewer.reset_view())
        actions_layout.addWidget(btn_reset_view)
        
        btn_screenshot = QPushButton("📸 Take Screenshot")
        btn_screenshot.setStyleSheet(self.get_button_style())
        btn_screenshot.clicked.connect(self.take_screenshot)
        actions_layout.addWidget(btn_screenshot)
        
        actions_group.setLayout(actions_layout)
        layout.addWidget(actions_group)
        
        layout.addStretch()
        tab.setLayout(layout)
        return tab
    
    def create_results_tab(self):
        """Create results display tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Results text area
        results_group = QGroupBox("Analysis Results")
        results_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2E86AB;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        results_layout = QVBoxLayout()
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ccc;
                border-radius: 3px;
                padding: 10px;
                font-family: 'Courier New', monospace;
                font-size: 10pt;
            }
        """)
        self.results_text.setPlainText("No analysis performed yet.\n\nLoad images and run analysis to see results here.")
        results_layout.addWidget(self.results_text)
        
        # Export button
        btn_export = QPushButton("💾 Export Results")
        btn_export.setStyleSheet(self.get_button_style())
        btn_export.clicked.connect(self.export_results)
        results_layout.addWidget(btn_export)
        
        results_group.setLayout(results_layout)
        layout.addWidget(results_group)
        
        # Scatter plot
        scatter_group = QGroupBox("Scatter Plot")
        scatter_group.setStyleSheet(results_group.styleSheet())
        scatter_layout = QVBoxLayout()
        
        self.scatter_widget = ScatterPlotWidget()
        scatter_layout.addWidget(self.scatter_widget)
        
        scatter_group.setLayout(scatter_layout)
        layout.addWidget(scatter_group)
        
        tab.setLayout(layout)
        return tab
    
    def get_button_style(self, color="#2E86AB"):
        """Get consistent button styling"""
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 11pt;
            }}
            QPushButton:hover {{
                background-color: {self.lighten_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self.darken_color(color)};
            }}
        """
    
    def lighten_color(self, color):
        """Lighten a hex color"""
        return color  # Simplified for now
    
    def darken_color(self, color):
        """Darken a hex color"""
        return color  # Simplified for now
    
    def update_status(self, message, color="#4CAF50"):
        """Update status label"""
        self.status_label.setText(message)
        self.status_label.setStyleSheet(f"""
            padding: 8px;
            background-color: {color};
            color: white;
            border-radius: 5px;
            font-weight: bold;
        """)
    
    def load_rgb_image(self):
        """Load RGB image and split into channels"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select RGB Image", 
            str(Path.home()), 
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff)"
        )
        
        if file_path:
            try:
                self.update_status("Loading image...", "#FFA500")
                img = Image.open(file_path)
                img_array = np.array(img)
                
                if len(img_array.shape) == 3 and img_array.shape[2] >= 3:
                    # Clear existing layers
                    self.viewer.layers.clear()
                    self.channels.clear()
                    
                    # Split RGB channels
                    self.channels['Red'] = img_array[:, :, 0]
                    self.channels['Green'] = img_array[:, :, 1]
                    self.channels['Blue'] = img_array[:, :, 2]
                    
                    # Add to viewer
                    self.viewer.add_image(self.channels['Red'], name='Red', colormap='red', blending='additive')
                    self.viewer.add_image(self.channels['Green'], name='Green', colormap='green', blending='additive')
                    self.viewer.add_image(self.channels['Blue'], name='Blue', colormap='blue', blending='additive')
                    
                    self.update_channel_lists()
                    self.update_status(f"✅ Loaded: {Path(file_path).name}")
                else:
                    self.update_status("⚠️ Not an RGB image", "#FFA500")
            except Exception as e:
                self.update_status(f"❌ Error: {str(e)}", "#e74c3c")
    
    def load_multichannel_tiff(self):
        """Load multi-channel TIFF"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Multi-Channel TIFF", 
            str(Path.home()), 
            "TIFF Images (*.tif *.tiff)"
        )
        
        if file_path:
            try:
                from tifffile import imread
                self.update_status("Loading TIFF...", "#FFA500")
                
                img_array = imread(file_path)
                self.viewer.layers.clear()
                self.channels.clear()
                
                colormaps = ['red', 'green', 'blue', 'magenta', 'cyan']
                
                if len(img_array.shape) >= 3:
                    for i in range(min(img_array.shape[0], 5)):
                        channel_name = f'Channel_{i+1}'
                        self.channels[channel_name] = img_array[i]
                        self.viewer.add_image(
                            img_array[i], 
                            name=channel_name, 
                            colormap=colormaps[i % len(colormaps)],
                            blending='additive'
                        )
                    
                    self.update_channel_lists()
                    self.update_status(f"✅ Loaded {len(self.channels)} channels from TIFF")
                else:
                    self.update_status("⚠️ Not a multi-channel TIFF", "#FFA500")
            except Exception as e:
                self.update_status(f"❌ Error: {str(e)}", "#e74c3c")
    
    def load_from_folder(self):
        """Load first image from Images folder"""
        images_dir = Path(__file__).parent / "Images"
        if images_dir.exists():
            image_files = list(images_dir.glob('*.jpg')) + list(images_dir.glob('*.jpeg')) + list(images_dir.glob('*.png'))
            if image_files:
                try:
                    self.update_status(f"Loading {image_files[0].name}...", "#FFA500")
                    img = Image.open(image_files[0])
                    img_array = np.array(img)
                    
                    if len(img_array.shape) == 3 and img_array.shape[2] >= 3:
                        self.viewer.layers.clear()
                        self.channels.clear()
                        
                        self.channels['Red'] = img_array[:, :, 0]
                        self.channels['Green'] = img_array[:, :, 1]
                        self.channels['Blue'] = img_array[:, :, 2]
                        
                        self.viewer.add_image(self.channels['Red'], name='Red', colormap='red', blending='additive')
                        self.viewer.add_image(self.channels['Green'], name='Green', colormap='green', blending='additive')
                        self.viewer.add_image(self.channels['Blue'], name='Blue', colormap='blue', blending='additive')
                        
                        self.update_channel_lists()
                        self.update_status(f"✅ Loaded: {image_files[0].name}")
                except Exception as e:
                    self.update_status(f"❌ Error: {str(e)}", "#e74c3c")
            else:
                self.update_status("⚠️ No images in folder", "#FFA500")
        else:
            self.update_status("⚠️ Images folder not found", "#FFA500")
    
    def load_synthetic_data(self):
        """Load synthetic data"""
        synthetic_dir = Path(__file__).parent / "Synthetic_Data"
        if synthetic_dir.exists():
            tiff_files = list(synthetic_dir.glob('*.tif'))
            if tiff_files:
                try:
                    from tifffile import imread
                    self.update_status(f"Loading {tiff_files[0].name}...", "#FFA500")
                    
                    img_array = imread(tiff_files[0])
                    self.viewer.layers.clear()
                    self.channels.clear()
                    
                    colormaps = ['red', 'green', 'blue']
                    
                    for i in range(min(img_array.shape[0], 3)):
                        channel_name = ['Red', 'Green', 'Blue'][i]
                        self.channels[channel_name] = img_array[i]
                        self.viewer.add_image(
                            img_array[i], 
                            name=channel_name, 
                            colormap=colormaps[i],
                            blending='additive'
                        )
                    
                    self.update_channel_lists()
                    self.update_status(f"✅ Loaded synthetic data: {tiff_files[0].name}")
                except Exception as e:
                    self.update_status(f"❌ Error: {str(e)}", "#e74c3c")
            else:
                self.update_status("⚠️ No synthetic data found. Run generate_test_data.py first!", "#FFA500")
        else:
            self.update_status("⚠️ Synthetic_Data folder not found", "#FFA500")
    
    def clear_channels(self):
        """Clear all channels"""
        self.viewer.layers.clear()
        self.channels.clear()
        self.update_channel_lists()
        self.update_status("Cleared all channels")
    
    def update_channel_lists(self):
        """Update channel list and combo boxes"""
        self.channels_list.clear()
        self.channel1_combo.clear()
        self.channel2_combo.clear()
        
        for name in self.channels.keys():
            self.channels_list.addItem(f"✓ {name}")
            self.channel1_combo.addItem(name)
            self.channel2_combo.addItem(name)
        
        # Set default selections
        if len(self.channels) >= 2:
            self.channel1_combo.setCurrentIndex(0)
            self.channel2_combo.setCurrentIndex(1)
    
    def run_analysis(self):
        """Run colocalization analysis"""
        ch1_name = self.channel1_combo.currentText()
        ch2_name = self.channel2_combo.currentText()
        
        if not ch1_name or not ch2_name:
            self.update_status("⚠️ Select two channels first!", "#FFA500")
            return
        
        if ch1_name == ch2_name:
            self.update_status("⚠️ Select different channels!", "#FFA500")
            return
        
        try:
            self.update_status("🔬 Analyzing...", "#FFA500")
            self.progress_bar.setValue(20)
            
            channel1 = self.channels[ch1_name]
            channel2 = self.channels[ch2_name]
            
            # Calculate metrics
            self.progress_bar.setValue(40)
            pearson = self.analyzer.calculate_pearson(channel1, channel2)
            
            self.progress_bar.setValue(60)
            m1, m2 = self.analyzer.calculate_manders(channel1, channel2)
            
            self.progress_bar.setValue(80)
            k1, k2 = self.analyzer.calculate_overlap_coefficient(channel1, channel2)
            
            # Display results
            results = f"""
╔══════════════════════════════════════════════════════════════╗
║  COLOCALIZATION ANALYSIS RESULTS                             ║
╚══════════════════════════════════════════════════════════════╝

Channels Analyzed: {ch1_name} vs {ch2_name}
Analysis Date: {Path(__file__).parent}

─────────────────────────────────────────────────────────────
CORRELATION METRICS
─────────────────────────────────────────────────────────────
Pearson Correlation (R):     {pearson:>8.4f}
  → Interpretation: {'Strong positive' if pearson > 0.7 else 'Moderate' if pearson > 0.4 else 'Weak'} correlation

─────────────────────────────────────────────────────────────
MANDERS COEFFICIENTS
─────────────────────────────────────────────────────────────
M1 ({ch1_name} in {ch2_name}):      {m1:>8.4f}
M2 ({ch2_name} in {ch1_name}):      {m2:>8.4f}
  → {m1*100:.1f}% of {ch1_name} colocalizes with {ch2_name}
  → {m2*100:.1f}% of {ch2_name} colocalizes with {ch1_name}

─────────────────────────────────────────────────────────────
OVERLAP COEFFICIENTS
─────────────────────────────────────────────────────────────
K1 (Overlap coefficient):    {k1:>8.4f}
K2 (Overlap coefficient):    {k2:>8.4f}

─────────────────────────────────────────────────────────────
SUMMARY
─────────────────────────────────────────────────────────────
Overall Colocalization: {'High' if pearson > 0.7 else 'Moderate' if pearson > 0.4 else 'Low'}
Signal Overlap: {((m1 + m2) / 2 * 100):.1f}% average
"""
            
            self.results_text.setPlainText(results)
            
            # Show scatter plot
            if self.show_scatter_check.isChecked():
                self.scatter_widget.plot_colocalization(
                    channel1, channel2, 
                    f"{ch1_name} vs {ch2_name}"
                )
            
            # Show colocalization mask
            if self.show_mask_check.isChecked():
                threshold1 = np.mean(channel1) + np.std(channel1)
                threshold2 = np.mean(channel2) + np.std(channel2)
                coloc_mask = (channel1 > threshold1) & (channel2 > threshold2)
                
                # Remove old mask if exists
                mask_layers = [layer for layer in self.viewer.layers if 'Colocalization' in layer.name]
                for layer in mask_layers:
                    self.viewer.layers.remove(layer)
                
                self.viewer.add_image(
                    coloc_mask.astype(float), 
                    name=f'Colocalization_Mask',
                    colormap='yellow',
                    blending='additive',
                    opacity=0.5
                )
            
            self.progress_bar.setValue(100)
            self.update_status(f"✅ Analysis complete: R={pearson:.3f}")
            
            # Reset progress bar after 2 seconds
            QTimer.singleShot(2000, lambda: self.progress_bar.setValue(0))
            
        except Exception as e:
            self.update_status(f"❌ Error: {str(e)}", "#e74c3c")
            self.progress_bar.setValue(0)
    
    def update_blending(self, mode):
        """Update blending mode for all layers"""
        for layer in self.viewer.layers:
            if hasattr(layer, 'blending'):
                layer.blending = mode
    
    def take_screenshot(self):
        """Take screenshot of viewer"""
        try:
            save_path, _ = QFileDialog.getSaveFileName(
                self, "Save Screenshot", 
                str(Path.home() / "napari_screenshot.png"),
                "PNG Images (*.png)"
            )
            
            if save_path:
                screenshot = self.viewer.screenshot()
                Image.fromarray(screenshot).save(save_path)
                self.update_status(f"✅ Screenshot saved: {Path(save_path).name}")
        except Exception as e:
            self.update_status(f"❌ Error saving screenshot: {str(e)}", "#e74c3c")
    
    def export_results(self):
        """Export analysis results to file"""
        try:
            save_path, _ = QFileDialog.getSaveFileName(
                self, "Export Results", 
                str(Path.home() / "colocalization_results.txt"),
                "Text Files (*.txt)"
            )
            
            if save_path:
                with open(save_path, 'w') as f:
                    f.write(self.results_text.toPlainText())
                self.update_status(f"✅ Results exported: {Path(save_path).name}")
        except Exception as e:
            self.update_status(f"❌ Error exporting: {str(e)}", "#e74c3c")


def main():
    """Main application entry point"""
    print("\n" + "="*70)
    print("  ENHANCED NAPARI - Multi-Channel Analysis GUI")
    print("="*70)
    print("\nStarting enhanced user interface...")
    
    # Create viewer with custom theme
    viewer = napari.Viewer(title="Napari - Multi-Channel Analysis (Enhanced GUI)")
    
    # Create and add control panel
    control_panel = ControlPanel(viewer)
    viewer.window.add_dock_widget(control_panel, area='right', name='Control Panel')
    
    # Welcome message
    print("\n✅ Enhanced GUI loaded successfully!")
    print("\n📋 Features:")
    print("  • Smooth, tabbed interface")
    print("  • Multiple image loading options")
    print("  • Real-time analysis with progress tracking")
    print("  • Interactive scatter plots")
    print("  • Export capabilities")
    print("  • Professional styling")
    print("\n🚀 Ready to analyze! Load images from the 'Load Images' tab.")
    print("="*70 + "\n")
    
    napari.run()


if __name__ == "__main__":
    main()

"""
Multi-Channel Image Fusion and Colocalization Analysis using Napari

This script provides tools for:
- Loading multi-channel images
- Channel fusion and blending
- Colocalization analysis
- Pearson and Manders correlation coefficients
- Interactive visualization
"""

import napari
import numpy as np
from PIL import Image
from pathlib import Path
from scipy import ndimage
from scipy.stats import pearsonr
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from qtpy.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QComboBox, QSlider
from qtpy.QtCore import Qt


class ColocalizationAnalyzer:
    """Class to perform colocalization analysis on multi-channel images"""
    
    @staticmethod
    def calculate_pearson(channel1, channel2, mask=None):
        """Calculate Pearson correlation coefficient"""
        if mask is not None:
            channel1 = channel1[mask]
            channel2 = channel2[mask]
        
        # Flatten arrays
        c1_flat = channel1.flatten()
        c2_flat = channel2.flatten()
        
        # Remove zero intensities
        non_zero = (c1_flat > 0) & (c2_flat > 0)
        c1_flat = c1_flat[non_zero]
        c2_flat = c2_flat[non_zero]
        
        if len(c1_flat) < 2:
            return 0.0
        
        correlation, _ = pearsonr(c1_flat, c2_flat)
        return correlation
    
    @staticmethod
    def calculate_manders(channel1, channel2, threshold1=None, threshold2=None):
        """
        Calculate Manders colocalization coefficients (M1 and M2)
        M1: fraction of channel1 that colocalizes with channel2
        M2: fraction of channel2 that colocalizes with channel1
        """
        # Apply thresholds if provided
        if threshold1 is None:
            threshold1 = np.mean(channel1)
        if threshold2 is None:
            threshold2 = np.mean(channel2)
        
        # Create masks
        mask1 = channel1 > threshold1
        mask2 = channel2 > threshold2
        
        # Calculate Manders coefficients
        colocalized = mask1 & mask2
        
        m1 = np.sum(channel1[colocalized]) / np.sum(channel1[mask1]) if np.sum(channel1[mask1]) > 0 else 0
        m2 = np.sum(channel2[colocalized]) / np.sum(channel2[mask2]) if np.sum(channel2[mask2]) > 0 else 0
        
        return m1, m2
    
    @staticmethod
    def calculate_overlap_coefficient(channel1, channel2):
        """Calculate overlap coefficient (K1 and K2)"""
        c1_flat = channel1.flatten()
        c2_flat = channel2.flatten()
        
        # Remove zeros
        non_zero = (c1_flat > 0) & (c2_flat > 0)
        c1_flat = c1_flat[non_zero]
        c2_flat = c2_flat[non_zero]
        
        if len(c1_flat) == 0:
            return 0.0, 0.0
        
        k1 = np.sum(c1_flat * c2_flat) / np.sum(c1_flat * c1_flat)
        k2 = np.sum(c1_flat * c2_flat) / np.sum(c2_flat * c2_flat)
        
        return k1, k2
    
    @staticmethod
    def create_scatter_plot(channel1, channel2, title="Channel Colocalization"):
        """Create scatter plot for colocalization visualization"""
        fig, ax = plt.subplots(figsize=(6, 6))
        
        c1_flat = channel1.flatten()
        c2_flat = channel2.flatten()
        
        # Subsample for performance if needed
        if len(c1_flat) > 10000:
            indices = np.random.choice(len(c1_flat), 10000, replace=False)
            c1_flat = c1_flat[indices]
            c2_flat = c2_flat[indices]
        
        ax.scatter(c1_flat, c2_flat, alpha=0.3, s=1)
        ax.set_xlabel('Channel 1 Intensity')
        ax.set_ylabel('Channel 2 Intensity')
        ax.set_title(title)
        
        # Calculate and display correlation
        if len(c1_flat) > 1:
            correlation, _ = pearsonr(c1_flat, c2_flat)
            ax.text(0.05, 0.95, f'Pearson R: {correlation:.3f}', 
                   transform=ax.transAxes, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        return fig


class MultiChannelViewer:
    """Main application for multi-channel image fusion and analysis"""
    
    def __init__(self, viewer):
        self.viewer = viewer
        self.analyzer = ColocalizationAnalyzer()
        self.channels = {}
        
    def load_rgb_as_channels(self, image_path):
        """Load RGB image and split into channels"""
        img = Image.open(image_path)
        img_array = np.array(img)
        
        if len(img_array.shape) == 3 and img_array.shape[2] >= 3:
            # Split RGB channels
            r_channel = img_array[:, :, 0]
            g_channel = img_array[:, :, 1]
            b_channel = img_array[:, :, 2]
            
            self.channels = {
                'Red': r_channel,
                'Green': g_channel,
                'Blue': b_channel
            }
            
            # Add channels to viewer with appropriate colormaps
            self.viewer.add_image(r_channel, name='Red Channel', colormap='red', blending='additive')
            self.viewer.add_image(g_channel, name='Green Channel', colormap='green', blending='additive')
            self.viewer.add_image(b_channel, name='Blue Channel', colormap='blue', blending='additive')
            
            print(f"Loaded {image_path.name} and split into RGB channels")
            return True
        else:
            print(f"Image {image_path.name} is not RGB")
            return False
    
    def load_multichannel_tiff(self, image_path):
        """Load multi-channel TIFF file"""
        try:
            from tifffile import imread
            img_array = imread(image_path)
            
            if len(img_array.shape) >= 3:
                # Assume first dimension is channels
                for i in range(img_array.shape[0]):
                    channel_name = f'Channel_{i+1}'
                    self.channels[channel_name] = img_array[i]
                    self.viewer.add_image(img_array[i], name=channel_name, blending='additive')
                
                print(f"Loaded {image_path.name} with {img_array.shape[0]} channels")
                return True
        except Exception as e:
            print(f"Error loading TIFF: {e}")
            return False
    
    def create_fusion_image(self, channels_dict, weights=None):
        """Create fused image from multiple channels"""
        if weights is None:
            weights = [1.0] * len(channels_dict)
        
        # Normalize channels
        normalized_channels = []
        for channel in channels_dict.values():
            if channel.max() > 0:
                normalized = channel.astype(float) / channel.max()
                normalized_channels.append(normalized)
        
        # Create weighted fusion
        fusion = np.zeros_like(normalized_channels[0])
        for channel, weight in zip(normalized_channels, weights):
            fusion += channel * weight
        
        fusion = fusion / len(normalized_channels)
        return fusion
    
    def analyze_colocalization(self, channel1_name, channel2_name):
        """Perform colocalization analysis between two channels"""
        if channel1_name not in self.channels or channel2_name not in self.channels:
            print("Channels not found!")
            return
        
        channel1 = self.channels[channel1_name]
        channel2 = self.channels[channel2_name]
        
        # Calculate metrics
        pearson = self.analyzer.calculate_pearson(channel1, channel2)
        m1, m2 = self.analyzer.calculate_manders(channel1, channel2)
        k1, k2 = self.analyzer.calculate_overlap_coefficient(channel1, channel2)
        
        # Print results
        print("\n" + "="*50)
        print(f"Colocalization Analysis: {channel1_name} vs {channel2_name}")
        print("="*50)
        print(f"Pearson Correlation Coefficient: {pearson:.4f}")
        print(f"Manders Coefficient M1: {m1:.4f}")
        print(f"Manders Coefficient M2: {m2:.4f}")
        print(f"Overlap Coefficient K1: {k1:.4f}")
        print(f"Overlap Coefficient K2: {k2:.4f}")
        print("="*50 + "\n")
        
        # Create scatter plot
        fig = self.analyzer.create_scatter_plot(
            channel1, channel2, 
            title=f"{channel1_name} vs {channel2_name}"
        )
        plt.show()
        
        # Create colocalization mask
        threshold1 = np.mean(channel1) + np.std(channel1)
        threshold2 = np.mean(channel2) + np.std(channel2)
        coloc_mask = (channel1 > threshold1) & (channel2 > threshold2)
        
        self.viewer.add_image(
            coloc_mask.astype(float), 
            name=f'Colocalization_{channel1_name}_{channel2_name}',
            colormap='yellow',
            blending='additive'
        )
        
        return {
            'pearson': pearson,
            'manders_m1': m1,
            'manders_m2': m2,
            'overlap_k1': k1,
            'overlap_k2': k2
        }


def main():
    """Main function to run the multi-channel analysis application"""
    
    # Create viewer
    viewer = napari.Viewer(title="Multi-Channel Image Fusion & Colocalization Analysis")
    
    # Create analyzer
    app = MultiChannelViewer(viewer)
    
    # Define images directory
    images_dir = Path(__file__).parent / "Images"
    
    # Load first RGB image as example
    image_files = list(images_dir.glob('*.jpg')) + list(images_dir.glob('*.jpeg'))
    
    if image_files:
        print(f"\nLoading {image_files[0].name} for analysis...")
        app.load_rgb_as_channels(image_files[0])
        
        # Perform automatic colocalization analysis
        print("\nPerforming colocalization analysis...")
        
        # Analyze Red vs Green
        print("\n--- Red vs Green Channel Analysis ---")
        app.analyze_colocalization('Red', 'Green')
        
        # Analyze Red vs Blue
        print("\n--- Red vs Blue Channel Analysis ---")
        app.analyze_colocalization('Red', 'Blue')
        
        # Analyze Green vs Blue
        print("\n--- Green vs Blue Channel Analysis ---")
        app.analyze_colocalization('Green', 'Blue')
        
        print("\n" + "="*60)
        print("INSTRUCTIONS:")
        print("="*60)
        print("1. Use layer controls to toggle channels on/off")
        print("2. Adjust opacity and blending modes in the layer list")
        print("3. Yellow overlay shows colocalized regions")
        print("4. Check terminal for quantitative metrics")
        print("5. Scatter plots show intensity correlations")
        print("="*60 + "\n")
    else:
        print("No images found in Images folder!")
    
    # Start napari
    napari.run()


if __name__ == "__main__":
    print("Starting Multi-Channel Image Fusion & Colocalization Analysis...")
    main()

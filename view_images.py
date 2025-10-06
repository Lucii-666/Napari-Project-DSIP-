"""
Napari Image Viewer - Simple script to view images from the Images folder
"""
import napari
from PIL import Image
import numpy as np
from pathlib import Path

def load_and_view_images():
    """Load images from the Images folder and display them in Napari"""
    
    # Create a napari viewer
    viewer = napari.Viewer()
    
    # Define the images directory
    images_dir = Path(__file__).parent / "Images"
    
    # Supported image formats
    image_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff']
    
    # Load and add images to the viewer
    for img_path in images_dir.iterdir():
        if img_path.suffix.lower() in image_extensions:
            try:
                # Load image using PIL
                img = Image.open(img_path)
                # Convert to numpy array
                img_array = np.array(img)
                
                # Add image as a layer
                viewer.add_image(img_array, name=img_path.stem)
                print(f"Loaded: {img_path.name}")
            except Exception as e:
                print(f"Error loading {img_path.name}: {e}")
    
    # Start the napari event loop
    napari.run()

if __name__ == "__main__":
    print("Starting Napari Image Viewer...")
    print("Loading images from the Images folder...")
    load_and_view_images()

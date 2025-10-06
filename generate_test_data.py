"""
Generate Synthetic Multi-Channel Microscopy Data for Testing

This script creates synthetic multi-channel images that mimic
fluorescence microscopy data for testing colocalization analysis.
"""

import numpy as np
from PIL import Image
from pathlib import Path
from scipy import ndimage


def generate_synthetic_cells(size=(512, 512), num_cells=20, seed=42):
    """Generate synthetic cell-like structures"""
    np.random.seed(seed)
    
    # Create empty channels
    channel1 = np.zeros(size, dtype=np.float32)
    channel2 = np.zeros(size, dtype=np.float32)
    channel3 = np.zeros(size, dtype=np.float32)
    
    # Generate random cell positions
    for i in range(num_cells):
        # Random position
        x = np.random.randint(50, size[0] - 50)
        y = np.random.randint(50, size[1] - 50)
        
        # Random size
        radius = np.random.randint(15, 35)
        
        # Create circular structure
        y_grid, x_grid = np.ogrid[:size[0], :size[1]]
        mask = (x_grid - x)**2 + (y_grid - y)**2 <= radius**2
        
        # Add to channels with different intensities
        intensity1 = np.random.uniform(0.5, 1.0)
        intensity2 = np.random.uniform(0.3, 0.8)
        intensity3 = np.random.uniform(0.4, 0.9)
        
        # Add with some colocalization
        if np.random.rand() > 0.3:  # 70% colocalization
            channel1[mask] += intensity1
            channel2[mask] += intensity2
        else:
            if np.random.rand() > 0.5:
                channel1[mask] += intensity1
            else:
                channel2[mask] += intensity2
        
        # Third channel partially independent
        if np.random.rand() > 0.5:
            channel3[mask] += intensity3
    
    # Add Gaussian blur to simulate microscopy PSF
    channel1 = ndimage.gaussian_filter(channel1, sigma=2)
    channel2 = ndimage.gaussian_filter(channel2, sigma=2)
    channel3 = ndimage.gaussian_filter(channel3, sigma=2)
    
    # Add noise
    channel1 += np.random.normal(0, 0.05, size)
    channel2 += np.random.normal(0, 0.05, size)
    channel3 += np.random.normal(0, 0.05, size)
    
    # Normalize to 0-255
    channel1 = np.clip(channel1 * 255, 0, 255).astype(np.uint8)
    channel2 = np.clip(channel2 * 255, 0, 255).astype(np.uint8)
    channel3 = np.clip(channel3 * 255, 0, 255).astype(np.uint8)
    
    return channel1, channel2, channel3


def generate_synthetic_structures(size=(512, 512), seed=42):
    """Generate synthetic structures with known colocalization"""
    np.random.seed(seed)
    
    # Create channels
    channel1 = np.zeros(size, dtype=np.float32)
    channel2 = np.zeros(size, dtype=np.float32)
    
    # Generate filamentous structures (high colocalization)
    num_filaments = 15
    for i in range(num_filaments):
        x_start = np.random.randint(0, size[0])
        y_start = np.random.randint(0, size[1])
        
        length = np.random.randint(50, 150)
        angle = np.random.uniform(0, 2 * np.pi)
        
        x_points = (x_start + np.arange(length) * np.cos(angle)).astype(int)
        y_points = (y_start + np.arange(length) * np.sin(angle)).astype(int)
        
        # Keep points within bounds
        valid = (x_points >= 0) & (x_points < size[0]) & (y_points >= 0) & (y_points < size[1])
        x_points = x_points[valid]
        y_points = y_points[valid]
        
        intensity1 = np.random.uniform(0.7, 1.0)
        intensity2 = np.random.uniform(0.6, 0.9)
        
        channel1[x_points, y_points] = intensity1
        channel2[x_points, y_points] = intensity2
    
    # Generate punctate structures (partial colocalization)
    num_puncta = 50
    for i in range(num_puncta):
        x = np.random.randint(5, size[0] - 5)
        y = np.random.randint(5, size[1] - 5)
        
        radius = 3
        y_grid, x_grid = np.ogrid[:size[0], :size[1]]
        mask = (x_grid - x)**2 + (y_grid - y)**2 <= radius**2
        
        intensity = np.random.uniform(0.5, 1.0)
        
        # 60% colocalization for puncta
        if np.random.rand() > 0.4:
            channel1[mask] += intensity
            channel2[mask] += intensity * 0.8
        else:
            if np.random.rand() > 0.5:
                channel1[mask] += intensity
            else:
                channel2[mask] += intensity
    
    # Smooth and add noise
    channel1 = ndimage.gaussian_filter(channel1, sigma=1.5)
    channel2 = ndimage.gaussian_filter(channel2, sigma=1.5)
    
    channel1 += np.random.normal(0, 0.03, size)
    channel2 += np.random.normal(0, 0.03, size)
    
    # Normalize
    channel1 = np.clip(channel1 * 255, 0, 255).astype(np.uint8)
    channel2 = np.clip(channel2 * 255, 0, 255).astype(np.uint8)
    
    return channel1, channel2


def save_multichannel_tiff(channels, output_path):
    """Save channels as multi-channel TIFF"""
    from tifffile import imwrite
    
    # Stack channels
    multichannel_array = np.stack(channels, axis=0)
    
    # Save as TIFF
    imwrite(output_path, multichannel_array, photometric='minisblack')
    print(f"Saved multi-channel TIFF: {output_path}")


def save_rgb_composite(channels, output_path):
    """Save channels as RGB composite image"""
    # Ensure we have 3 channels
    if len(channels) < 3:
        # Pad with zeros if needed
        while len(channels) < 3:
            channels.append(np.zeros_like(channels[0]))
    
    # Stack as RGB
    rgb_array = np.stack(channels[:3], axis=2)
    
    # Save as PNG
    img = Image.fromarray(rgb_array.astype(np.uint8))
    img.save(output_path)
    print(f"Saved RGB composite: {output_path}")


def main():
    """Generate synthetic test data"""
    
    # Create output directory
    output_dir = Path(__file__).parent / "Synthetic_Data"
    output_dir.mkdir(exist_ok=True)
    
    print("Generating synthetic multi-channel microscopy data...")
    print("=" * 60)
    
    # Generate cell-like structures
    print("\n1. Generating synthetic cells...")
    ch1, ch2, ch3 = generate_synthetic_cells(seed=42)
    
    # Save as multi-channel TIFF
    save_multichannel_tiff(
        [ch1, ch2, ch3],
        output_dir / "synthetic_cells_multichannel.tif"
    )
    
    # Save RGB composite
    save_rgb_composite(
        [ch1, ch2, ch3],
        output_dir / "synthetic_cells_rgb.png"
    )
    
    # Save individual channels
    Image.fromarray(ch1).save(output_dir / "synthetic_cells_channel1.png")
    Image.fromarray(ch2).save(output_dir / "synthetic_cells_channel2.png")
    Image.fromarray(ch3).save(output_dir / "synthetic_cells_channel3.png")
    
    print("\n2. Generating synthetic structures...")
    ch1_struct, ch2_struct = generate_synthetic_structures(seed=123)
    
    # Save structures
    save_multichannel_tiff(
        [ch1_struct, ch2_struct],
        output_dir / "synthetic_structures_multichannel.tif"
    )
    
    save_rgb_composite(
        [ch1_struct, ch2_struct, np.zeros_like(ch1_struct)],
        output_dir / "synthetic_structures_rgb.png"
    )
    
    Image.fromarray(ch1_struct).save(output_dir / "synthetic_structures_channel1.png")
    Image.fromarray(ch2_struct).save(output_dir / "synthetic_structures_channel2.png")
    
    # Generate high colocalization example
    print("\n3. Generating high colocalization example...")
    ch1_high, ch2_high, ch3_high = generate_synthetic_cells(seed=999)
    
    # Create very high colocalization by making channels similar
    ch2_high = (ch1_high * 0.8 + ch2_high * 0.2).astype(np.uint8)
    
    save_multichannel_tiff(
        [ch1_high, ch2_high, ch3_high],
        output_dir / "high_colocalization.tif"
    )
    
    save_rgb_composite(
        [ch1_high, ch2_high, ch3_high],
        output_dir / "high_colocalization_rgb.png"
    )
    
    print("\n" + "=" * 60)
    print("✅ Synthetic data generation complete!")
    print(f"📁 Files saved to: {output_dir}")
    print("\nGenerated files:")
    print("  - synthetic_cells_multichannel.tif (3 channels)")
    print("  - synthetic_cells_rgb.png (composite)")
    print("  - synthetic_cells_channel*.png (individual)")
    print("  - synthetic_structures_multichannel.tif (2 channels)")
    print("  - synthetic_structures_rgb.png (composite)")
    print("  - high_colocalization.tif (high correlation)")
    print("\nUse these files with multichannel_analysis.py for testing!")
    print("=" * 60)


if __name__ == "__main__":
    main()

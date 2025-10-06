"""
Napari Multi-Channel Analysis - Main Menu
Run this to access all project features
"""

import sys
from pathlib import Path


def print_header():
    """Print application header"""
    print("\n" + "="*70)
    print("  NAPARI MULTI-CHANNEL IMAGE FUSION & COLOCALIZATION ANALYSIS")
    print("="*70)


def print_menu():
    """Print main menu"""
    print("\n📋 MAIN MENU:")
    print("-" * 70)
    print("1. 🎲 Generate Synthetic Test Data")
    print("2. 🔬 Run Multi-Channel Colocalization Analysis")
    print("3. 🖼️  View Images (Simple Viewer)")
    print("4. 📊 Analyze Synthetic Data (after generating)")
    print("5. ✨ Enhanced GUI (Smooth Professional Interface)")
    print("6. ℹ️  Show Project Information")
    print("7. ❌ Exit")
    print("-" * 70)


def generate_synthetic_data():
    """Generate synthetic test data"""
    print("\n🎲 Generating synthetic multi-channel microscopy data...")
    print("This will create realistic test images in Synthetic_Data/ folder")
    
    try:
        import subprocess
        python_path = "E:/Napari/.venv/Scripts/python.exe"
        script_path = Path(__file__).parent / "generate_test_data.py"
        
        result = subprocess.run([python_path, str(script_path)], 
                              capture_output=False, text=True)
        
        if result.returncode == 0:
            print("\n✅ Synthetic data generated successfully!")
            print("📁 Check the Synthetic_Data/ folder")
        else:
            print("\n⚠️ There was an issue generating data")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    input("\nPress Enter to continue...")


def run_analysis():
    """Run multi-channel analysis"""
    print("\n🔬 Starting Multi-Channel Colocalization Analysis...")
    print("This will analyze the first image in your Images/ folder")
    print("\nThe analysis will:")
    print("  - Split RGB channels or load multi-channel data")
    print("  - Calculate colocalization metrics")
    print("  - Display interactive visualizations")
    print("  - Show scatter plots and statistics")
    
    try:
        import subprocess
        python_path = "E:/Napari/.venv/Scripts/python.exe"
        script_path = Path(__file__).parent / "multichannel_analysis.py"
        
        print("\n🚀 Launching Napari...")
        subprocess.run([python_path, str(script_path)])
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    input("\nPress Enter to continue...")


def view_images():
    """View images with simple viewer"""
    print("\n🖼️  Starting Simple Image Viewer...")
    print("This will display all images from the Images/ folder")
    
    try:
        import subprocess
        python_path = "E:/Napari/.venv/Scripts/python.exe"
        script_path = Path(__file__).parent / "view_images.py"
        
        print("\n🚀 Launching Napari...")
        subprocess.run([python_path, str(script_path)])
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    input("\nPress Enter to continue...")


def analyze_synthetic():
    """Analyze synthetic data"""
    synthetic_dir = Path(__file__).parent / "Synthetic_Data"
    
    if not synthetic_dir.exists():
        print("\n⚠️ Synthetic data not found!")
        print("Please run option 1 first to generate test data")
        input("\nPress Enter to continue...")
        return
    
    print("\n📊 Analyzing Synthetic Data...")
    print("Loading multi-channel TIFF files from Synthetic_Data/")
    
    # Create a specialized analysis script for synthetic data
    print("\n🔬 Starting analysis of synthetic microscopy data...")
    
    try:
        # Import and run analysis
        import napari
        import numpy as np
        from multichannel_analysis import MultiChannelViewer, ColocalizationAnalyzer
        from tifffile import imread
        
        viewer = napari.Viewer(title="Synthetic Data Analysis")
        app = MultiChannelViewer(viewer)
        
        # Load synthetic TIFF file
        tiff_files = list(synthetic_dir.glob("*.tif"))
        
        if tiff_files:
            print(f"\n📂 Loading {tiff_files[0].name}...")
            img_array = imread(tiff_files[0])
            
            # Add channels
            for i in range(min(3, img_array.shape[0])):
                channel_name = ['Red', 'Green', 'Blue'][i]
                app.channels[channel_name] = img_array[i]
                viewer.add_image(img_array[i], name=f'{channel_name} Channel', 
                               colormap=['red', 'green', 'blue'][i], 
                               blending='additive')
            
            print("\n🔍 Performing colocalization analysis...")
            
            if len(app.channels) >= 2:
                channel_names = list(app.channels.keys())
                
                # Analyze first two channels
                results = app.analyze_colocalization(channel_names[0], channel_names[1])
                
                print("\n✅ Analysis complete! Check the Napari window.")
            
            napari.run()
        else:
            print("\n⚠️ No TIFF files found in Synthetic_Data/")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPress Enter to continue...")


def run_enhanced_gui():
    """Run enhanced GUI version"""
    print("\n✨ Starting Enhanced Professional GUI...")
    print("This features:")
    print("  • Modern tabbed interface")
    print("  • Smooth animations and transitions")
    print("  • Professional color scheme")
    print("  • Real-time progress tracking")
    print("  • Interactive scatter plots")
    print("  • Export and screenshot capabilities")
    
    try:
        import subprocess
        python_path = "E:/Napari/.venv/Scripts/python.exe"
        script_path = Path(__file__).parent / "enhanced_gui.py"
        
        print("\n🚀 Launching Enhanced Napari GUI...")
        subprocess.run([python_path, str(script_path)])
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    input("\nPress Enter to continue...")


def show_info():
    """Show project information"""
    print("\n" + "="*70)
    print("  PROJECT INFORMATION")
    print("="*70)
    
    print("\n📦 INSTALLED PACKAGES:")
    print("  ✅ Napari (multi-dimensional image viewer)")
    print("  ✅ PyQt5 (GUI framework)")
    print("  ✅ SciPy (scientific computing)")
    print("  ✅ Matplotlib (visualization)")
    print("  ✅ scikit-image (image processing)")
    print("  ✅ tifffile (TIFF support)")
    
    print("\n📄 AVAILABLE SCRIPTS:")
    scripts_dir = Path(__file__).parent
    scripts = [
        ("view_images.py", "Simple image viewer"),
        ("multichannel_analysis.py", "Full colocalization analysis"),
        ("generate_test_data.py", "Synthetic data generator"),
        ("main_menu.py", "This menu (current)")
    ]
    
    for script, desc in scripts:
        script_path = scripts_dir / script
        status = "✅" if script_path.exists() else "❌"
        print(f"  {status} {script:30} - {desc}")
    
    print("\n📁 DIRECTORIES:")
    images_dir = scripts_dir / "Images"
    synthetic_dir = scripts_dir / "Synthetic_Data"
    
    print(f"  {'✅' if images_dir.exists() else '❌'} Images/           - Your image files")
    if images_dir.exists():
        image_count = len(list(images_dir.glob("*.*")))
        print(f"      └─ {image_count} files found")
    
    print(f"  {'✅' if synthetic_dir.exists() else '⚠️'} Synthetic_Data/  - Generated test data")
    if synthetic_dir.exists():
        tiff_count = len(list(synthetic_dir.glob("*.tif")))
        print(f"      └─ {tiff_count} TIFF files found")
    else:
        print(f"      └─ Run option 1 to create")
    
    print("\n📊 ANALYSIS FEATURES:")
    print("  • Multi-channel image fusion")
    print("  • Pearson correlation coefficient")
    print("  • Manders colocalization coefficients")
    print("  • Overlap coefficients")
    print("  • Interactive scatter plots")
    print("  • Colocalization masks")
    
    print("\n📚 DOCUMENTATION:")
    docs = [
        ("README.md", "Complete documentation"),
        ("QUICKSTART.md", "Quick start guide"),
        ("PROJECT_STATUS.md", "Project status summary")
    ]
    
    for doc, desc in docs:
        doc_path = scripts_dir / doc
        status = "✅" if doc_path.exists() else "❌"
        print(f"  {status} {doc:25} - {desc}")
    
    print("\n" + "="*70)
    input("\nPress Enter to continue...")


def main():
    """Main menu loop"""
    while True:
        print_header()
        print_menu()
        
        try:
            choice = input("\nEnter your choice (1-6): ").strip()
            
            if choice == '1':
                generate_synthetic_data()
            elif choice == '2':
                run_analysis()
            elif choice == '3':
                view_images()
            elif choice == '4':
                analyze_synthetic()
            elif choice == '5':
                run_enhanced_gui()
            elif choice == '6':
                show_info()
            elif choice == '7':
                print("\n👋 Thank you for using Napari Multi-Channel Analysis!")
                print("="*70 + "\n")
                sys.exit(0)
            else:
                print("\n⚠️ Invalid choice. Please enter a number between 1 and 7.")
                input("Press Enter to continue...")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {e}")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()

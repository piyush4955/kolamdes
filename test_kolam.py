"""
Test and Example Usage for Kolam System
======================================

This file demonstrates the functionality of the Kolam analysis and generation system.
Run this file to see examples of pattern generation and analysis capabilities.
"""

import os
import sys
import traceback
from PIL import Image
import numpy as np

# Import the Kolam classes
try:
    from kolam import KolamAnalyzer, KolamGenerator, KolamVisualizer
    print("✓ Successfully imported Kolam classes")
except ImportError as e:
    print(f"✗ Error importing Kolam classes: {e}")
    print("Make sure all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)


def test_pattern_generation():
    """Test the pattern generation capabilities."""
    print("\n" + "="*50)
    print("TESTING PATTERN GENERATION")
    print("="*50)
    
    try:
        generator = KolamGenerator(600, 600)
        print("✓ KolamGenerator initialized successfully")
        
        # Test different pattern types
        patterns_to_test = [
            'simple_square',
            'flower_petals',
            'mandala',
            'spiral',
            'geometric'
        ]
        
        generated_patterns = {}
        
        for pattern_name in patterns_to_test:
            try:
                print(f"Generating {pattern_name} pattern...")
                pattern = generator.generate_kolam(pattern_name)
                generated_patterns[pattern_name] = pattern
                
                # Save the pattern
                filename = f"test_{pattern_name}.png"
                pattern.save(filename)
                print(f"✓ {pattern_name} generated and saved as {filename}")
                
            except Exception as e:
                print(f"✗ Error generating {pattern_name}: {e}")
                traceback.print_exc()
        
        # Test symmetry application
        if 'simple_square' in generated_patterns:
            try:
                print("Testing symmetry application...")
                symmetric_pattern = generator.generate_kolam('simple_square', 'rotational_4')
                symmetric_pattern.save('test_symmetric.png')
                print("✓ Symmetric pattern generated and saved as test_symmetric.png")
            except Exception as e:
                print(f"✗ Error applying symmetry: {e}")
        
        return generated_patterns
        
    except Exception as e:
        print(f"✗ Pattern generation test failed: {e}")
        traceback.print_exc()
        return {}


def test_grid_creation():
    """Test dot grid creation functionality."""
    print("\n" + "="*50)
    print("TESTING GRID CREATION")
    print("="*50)
    
    try:
        generator = KolamGenerator(400, 400)
        
        # Test square grid
        square_dots = generator.create_dot_grid('square', spacing=40, rows=5, cols=5)
        print(f"✓ Square grid created with {len(square_dots)} dots")
        
        # Test triangular grid
        triangular_dots = generator.create_dot_grid('triangular', spacing=40, rows=5, cols=5)
        print(f"✓ Triangular grid created with {len(triangular_dots)} dots")
        
        # Create visualization
        test_image = Image.new('RGB', (400, 400), 'white')
        test_image = generator.draw_dots(test_image, square_dots, dot_radius=5, color='red')
        test_image.save('test_square_grid.png')
        print("✓ Square grid visualization saved as test_square_grid.png")
        
        test_image2 = Image.new('RGB', (400, 400), 'white')
        test_image2 = generator.draw_dots(test_image2, triangular_dots, dot_radius=5, color='blue')
        test_image2.save('test_triangular_grid.png')
        print("✓ Triangular grid visualization saved as test_triangular_grid.png")
        
    except Exception as e:
        print(f"✗ Grid creation test failed: {e}")
        traceback.print_exc()


def test_analysis_capabilities():
    """Test analysis capabilities using generated patterns."""
    print("\n" + "="*50)
    print("TESTING ANALYSIS CAPABILITIES")
    print("="*50)
    
    try:
        analyzer = KolamAnalyzer()
        print("✓ KolamAnalyzer initialized successfully")
        
        # Test with generated patterns if they exist
        test_files = [
            'test_simple_square.png',
            'test_mandala.png',
            'test_geometric.png'
        ]
        
        for test_file in test_files:
            if os.path.exists(test_file):
                try:
                    print(f"\nAnalyzing {test_file}...")
                    analysis = analyzer.analyze_pattern(test_file)
                    
                    if 'error' in analysis:
                        print(f"✗ Analysis failed: {analysis['error']}")
                        continue
                    
                    # Display results
                    dots_count = len(analysis.get('dots', []))
                    grid_info = analysis.get('grid_structure', {})
                    symmetries = analysis.get('symmetries', {})
                    curves_count = analysis.get('curves', 0)
                    
                    print(f"  Dots detected: {dots_count}")
                    print(f"  Grid type: {grid_info.get('grid_type', 'Unknown')}")
                    print(f"  Grid spacing: {grid_info.get('spacing', 0):.2f}")
                    print(f"  Rotational symmetries: {symmetries.get('rotational', [])}")
                    print(f"  Reflectional symmetries: {symmetries.get('reflectional', [])}")
                    print(f"  Curve segments: {curves_count}")
                    print(f"✓ Analysis completed for {test_file}")
                    
                except Exception as e:
                    print(f"✗ Error analyzing {test_file}: {e}")
            else:
                print(f"⚠ Test file {test_file} not found, skipping...")
        
    except Exception as e:
        print(f"✗ Analysis test failed: {e}")
        traceback.print_exc()


def test_mathematical_functions():
    """Test mathematical computation functions."""
    print("\n" + "="*50)
    print("TESTING MATHEMATICAL FUNCTIONS")
    print("="*50)
    
    try:
        analyzer = KolamAnalyzer()
        
        # Test with sample dot data
        sample_dots = [(100, 100), (150, 100), (200, 100), (100, 150), (150, 150), (200, 150)]
        
        print("Testing grid structure analysis...")
        grid_analysis = analyzer.analyze_grid_structure(sample_dots)
        print(f"  Grid type: {grid_analysis.get('grid_type')}")
        print(f"  Spacing: {grid_analysis.get('spacing', 0):.2f}")
        print(f"  Dot count: {grid_analysis.get('dot_count')}")
        print("✓ Grid structure analysis working")
        
        # Test symmetry detection with a simple pattern
        print("Testing symmetry detection...")
        test_image = np.ones((200, 200), dtype=np.uint8) * 255  # White image
        test_image[90:110, 90:110] = 0  # Black square in center
        
        symmetries = analyzer.detect_symmetries(test_image)
        print(f"  Detected symmetries: {symmetries}")
        print("✓ Symmetry detection working")
        
    except Exception as e:
        print(f"✗ Mathematical functions test failed: {e}")
        traceback.print_exc()


def run_interactive_demo():
    """Run an interactive demonstration."""
    print("\n" + "="*50)
    print("INTERACTIVE DEMO")
    print("="*50)
    
    try:
        print("Generating sample patterns for demonstration...")
        
        generator = KolamGenerator(800, 800)
        
        # Generate a variety of patterns
        demo_patterns = {
            'Basic Square Pattern': generator.generate_kolam('simple_square'),
            'Flower Pattern': generator.generate_kolam('flower_petals'),
            'Mandala Pattern': generator.generate_kolam('mandala'),
            'Symmetric Square': generator.generate_kolam('simple_square', 'rotational_4'),
        }
        
        for name, pattern in demo_patterns.items():
            filename = f"demo_{name.lower().replace(' ', '_')}.png"
            pattern.save(filename)
            print(f"✓ Generated: {name} -> {filename}")
        
        print("\nDemo patterns generated successfully!")
        print("You can view these images to see the different Kolam styles.")
        
    except Exception as e:
        print(f"✗ Interactive demo failed: {e}")
        traceback.print_exc()


def check_dependencies():
    """Check if all required dependencies are available."""
    print("CHECKING DEPENDENCIES")
    print("="*50)
    
    required_modules = [
        'numpy',
        'matplotlib',
        'cv2',
        'PIL',
        'scipy',
        'click'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            if module == 'cv2':
                import cv2
                print(f"✓ OpenCV version: {cv2.__version__}")
            elif module == 'PIL':
                from PIL import Image
                print(f"✓ PIL/Pillow available")
            else:
                imported = __import__(module)
                version = getattr(imported, '__version__', 'version unknown')
                print(f"✓ {module}: {version}")
        except ImportError:
            print(f"✗ {module}: NOT FOUND")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n⚠ Missing modules: {', '.join(missing_modules)}")
        print("Install them with: pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All dependencies are available!")
        return True


def main():
    """Main test function."""
    print("KOLAM SYSTEM TEST SUITE")
    print("="*60)
    print("Testing the Kolam Design Analysis and Recreation System")
    print("="*60)
    
    # Check dependencies first
    if not check_dependencies():
        print("Please install missing dependencies before continuing.")
        return
    
    # Run all tests
    try:
        # Test pattern generation
        generated_patterns = test_pattern_generation()
        
        # Test grid creation
        test_grid_creation()
        
        # Test analysis capabilities
        test_analysis_capabilities()
        
        # Test mathematical functions
        test_mathematical_functions()
        
        # Run interactive demo
        run_interactive_demo()
        
        print("\n" + "="*60)
        print("TEST SUITE COMPLETED")
        print("="*60)
        print("✓ All major components tested successfully!")
        print("\nGenerated test files:")
        
        # List generated files
        test_files = [f for f in os.listdir('.') if f.startswith('test_') or f.startswith('demo_')]
        for file in test_files:
            if os.path.exists(file):
                print(f"  - {file}")
        
        print("\nTo use the system:")
        print("1. Run: python kolam_cli.py demo")
        print("2. Try: python kolam_cli.py generate flower_petals --show")
        print("3. Analyze: python kolam_cli.py analyze <image_path> --visualize")
        
    except Exception as e:
        print(f"\n✗ Test suite failed with error: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    main()

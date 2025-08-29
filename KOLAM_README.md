# Kolam Design Analysis and Recreation System

## Overview

This project implements a comprehensive system for analyzing traditional Kolam designs and recreating them based on mathematical principles. Kolams are traditional geometric patterns from South India, known by various names (Muggu, Rangoli, Rangavalli) across different regions.

The system identifies key design principles behind Kolam patterns including:
- Grid-based dot structures
- Symmetrical designs (rotational and reflectional)
- Continuous curves and loops
- Mathematical relationships and proportions
- Spatial reasoning and geometric transformations

## Features

### 🔍 Pattern Analysis
- **Dot Detection**: Automatically detect dot positions in Kolam images
- **Grid Structure Analysis**: Identify square, triangular, or irregular grid patterns
- **Symmetry Detection**: Find rotational (2, 3, 4, 6, 8-fold) and reflectional symmetries
- **Curve Extraction**: Extract and analyze curved patterns and connections
- **Mathematical Relationships**: Calculate spacing, angles, and proportions

### 🎨 Pattern Generation
- **Traditional Patterns**: Generate authentic Kolam designs based on traditional principles
- **Symmetry Application**: Apply various symmetry transformations
- **Customizable Parameters**: Adjust grid size, spacing, and complexity
- **Multiple Pattern Types**: Support for different Kolam styles and regional variations

### 🖥️ User Interface
- **Command-Line Interface**: Easy-to-use CLI for analysis and generation
- **Visual Analysis**: Display analysis results with charts and visualizations
- **Pattern Comparison**: Side-by-side comparison of original and generated patterns
- **Export Capabilities**: Save patterns in various formats (PNG, JSON)

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Setup
1. Clone or download the project files
2. Navigate to the project directory
3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Dependencies
```
numpy>=1.21.0          # Numerical computing
matplotlib>=3.5.0      # Visualization
opencv-python>=4.5.0   # Image processing
Pillow>=9.0.0         # Image manipulation
scipy>=1.7.0          # Scientific computing
scikit-image>=0.19.0  # Image analysis
sympy>=1.9            # Symbolic mathematics
networkx>=2.6         # Graph analysis
click>=8.0.0          # Command-line interface
```

## Usage

### Command Line Interface

#### Analyze a Kolam Pattern
```bash
# Basic analysis
python kolam_cli.py analyze path/to/kolam_image.jpg

# Analysis with visualization
python kolam_cli.py analyze path/to/kolam_image.jpg --visualize

# Save analysis results
python kolam_cli.py analyze path/to/kolam_image.jpg --output analysis_results.json
```

#### Generate New Patterns
```bash
# Generate basic patterns
python kolam_cli.py generate simple_square --show
python kolam_cli.py generate flower_petals --show
python kolam_cli.py generate mandala --show

# Generate with symmetry
python kolam_cli.py generate simple_square --symmetry rotational_4 --show

# Save generated pattern
python kolam_cli.py generate flower_petals --output my_kolam.png
```

#### Recreate from Analysis
```bash
# Analyze and recreate a similar pattern
python kolam_cli.py recreate original_kolam.jpg --show-comparison

# Save the recreated pattern
python kolam_cli.py recreate original_kolam.jpg --output recreated.png
```

#### Explore Available Patterns
```bash
# List all available patterns
python kolam_cli.py patterns

# Detailed pattern information
python kolam_cli.py patterns --detailed
```

#### Run Demo
```bash
# Interactive demonstration
python kolam_cli.py demo

# Save demo images
python kolam_cli.py demo --save-images
```

### Python API

#### Basic Usage
```python
from kolam import KolamAnalyzer, KolamGenerator, KolamVisualizer

# Analyze existing pattern
analyzer = KolamAnalyzer()
analysis = analyzer.analyze_pattern('kolam_image.jpg')
print(f"Found {len(analysis['dots'])} dots")
print(f"Grid type: {analysis['grid_structure']['grid_type']}")

# Generate new pattern
generator = KolamGenerator(800, 800)
pattern = generator.generate_kolam('flower_petals', 'rotational_4')
pattern.save('generated_kolam.png')

# Visualize results
KolamVisualizer.show_kolam(pattern, 'My Generated Kolam')
KolamVisualizer.display_analysis(analysis)
```

#### Advanced Analysis
```python
# Detailed symmetry analysis
analyzer = KolamAnalyzer()
image = analyzer.load_image('complex_kolam.jpg')
dots = analyzer.detect_dots(image, min_distance=30)
symmetries = analyzer.detect_symmetries(image)

print("Symmetries found:")
if symmetries['rotational']:
    print(f"  Rotational: {symmetries['rotational']}-fold")
if symmetries['reflectional']:
    print(f"  Reflectional: {', '.join(symmetries['reflectional'])}")
```

#### Custom Pattern Generation
```python
# Create custom generator
generator = KolamGenerator(width=1000, height=1000)

# Create custom dot grid
custom_dots = generator.create_dot_grid(
    grid_type='triangular',
    spacing=50,
    rows=10,
    cols=10
)

# Generate specific patterns
mandala = generator.generate_kolam('mandala')
spiral = generator.generate_kolam('spiral')
geometric = generator.generate_kolam('geometric')
```

## Pattern Types

### 1. Simple Square
- **Description**: Basic square grid with connecting curves
- **Complexity**: Beginner
- **Use Case**: Daily practice, educational purposes
- **Mathematical Properties**: 4-fold rotational symmetry, regular spacing

### 2. Flower Petals
- **Description**: Floral motifs with petal patterns around center dots
- **Complexity**: Intermediate
- **Use Case**: Festival celebrations, decorative purposes
- **Mathematical Properties**: 4 or 8-fold rotational symmetry

### 3. Mandala
- **Description**: Circular mandala with concentric patterns
- **Complexity**: Advanced
- **Use Case**: Religious ceremonies, meditation
- **Mathematical Properties**: Multiple rotational symmetries, radial structure

### 4. Spiral
- **Description**: Spiral-based designs with flowing curves
- **Complexity**: Intermediate
- **Use Case**: Artistic expression, mathematical exploration
- **Mathematical Properties**: Archimedean spiral, continuous curves

### 5. Geometric
- **Description**: Complex geometric patterns with mathematical precision
- **Complexity**: Advanced
- **Use Case**: Special occasions, artistic mastery
- **Mathematical Properties**: Triangular grid, multiple symmetry types

## Mathematical Principles

### Grid Systems
- **Square Grid**: Regular orthogonal arrangement (90° angles)
- **Triangular Grid**: Hexagonal close-packed arrangement (60° angles)
- **Irregular Grid**: Custom arrangements based on specific designs

### Symmetry Types
- **Rotational Symmetry**: n-fold rotations (typically 2, 3, 4, 6, 8)
- **Reflectional Symmetry**: Mirror symmetries (horizontal, vertical, diagonal)
- **Translational Symmetry**: Periodic repetitions in space

### Curve Mathematics
- **Bézier Curves**: Smooth interpolation between dots
- **Parametric Curves**: Mathematical curve descriptions
- **Continuity Constraints**: Ensuring unbroken curve paths

## File Structure

```
kolam-system/
├── kolam.py              # Main analysis and generation classes
├── kolam_cli.py          # Command-line interface
├── requirements.txt      # Python dependencies
├── KOLAM_README.md      # This documentation
├── examples/            # Example Kolam images and outputs
├── tests/               # Test cases and validation
└── docs/                # Additional documentation
```

## Research Applications

This system can be used for:

### Academic Research
- **Cultural Studies**: Analysis of regional Kolam variations
- **Mathematical Education**: Teaching symmetry and geometric concepts
- **Computer Vision**: Pattern recognition and image analysis techniques
- **Art History**: Digital preservation of traditional art forms

### Technical Applications
- **Algorithm Development**: Symmetry detection and pattern analysis
- **Machine Learning**: Training data for geometric pattern recognition
- **Digital Art**: Procedural generation of traditional patterns
- **Educational Software**: Interactive learning tools

## Example Usage Scenarios

### Scenario 1: Educational Tool
```bash
# Teacher demonstrating symmetry concepts
python kolam_cli.py generate simple_square --symmetry rotational_4 --show
python kolam_cli.py patterns --detailed
```

### Scenario 2: Research Analysis
```bash
# Researcher analyzing traditional patterns
python kolam_cli.py analyze traditional_kolam.jpg --visualize --output analysis.json
python kolam_cli.py recreate traditional_kolam.jpg --show-comparison
```

### Scenario 3: Digital Art Creation
```python
# Artist creating new patterns programmatically
from kolam import KolamGenerator

generator = KolamGenerator(1200, 1200)
art_piece = generator.generate_kolam('mandala')
art_piece.save('digital_art.png')
```

## Contributing

### Adding New Pattern Types
1. Extend the `create_traditional_pattern` method in `KolamGenerator`
2. Add pattern metadata to the CLI patterns list
3. Create test cases for the new pattern
4. Update documentation

### Improving Analysis
1. Enhance dot detection algorithms for better accuracy
2. Add new symmetry detection methods
3. Implement curve classification techniques
4. Optimize performance for large images

## Testing and Validation

### Test Data
Create test cases with:
- Simple patterns for basic validation
- Complex traditional designs for accuracy testing
- Edge cases (rotated images, different scales)
- Synthetic patterns with known properties

### Validation Metrics
- Dot detection accuracy
- Symmetry detection precision
- Pattern recreation similarity
- Processing speed benchmarks

## Limitations and Future Work

### Current Limitations
- Image quality dependent dot detection
- Limited to predefined pattern types
- Manual parameter tuning for some analyses
- Processing speed for very large images

### Future Enhancements
- Machine learning-based pattern classification
- Real-time pattern generation interface
- 3D Kolam visualization
- Mobile application development
- Interactive web interface
- Cultural context integration

## Performance Optimization

### For Large Images
```python
# Resize image before analysis
import cv2

def optimize_image(image_path, max_size=1000):
    image = cv2.imread(image_path)
    h, w = image.shape[:2]
    
    if max(h, w) > max_size:
        scale = max_size / max(h, w)
        new_w, new_h = int(w * scale), int(h * scale)
        image = cv2.resize(image, (new_w, new_h))
    
    return image
```

### Memory Management
- Process images in chunks for very large datasets
- Use generators for batch processing
- Clear temporary variables regularly

## Cultural Context and Respect

This system is designed to:
- **Preserve**: Digital documentation of traditional art forms
- **Educate**: Teach mathematical principles through cultural art
- **Respect**: Honor the cultural significance of Kolam traditions
- **Share**: Make traditional knowledge accessible globally

**Important**: Users should understand and respect the cultural significance of Kolam art forms, which have deep religious and social meanings in South Indian traditions.

## Technical Specifications

### Image Processing
- Supported formats: JPG, PNG, BMP, TIFF
- Minimum resolution: 100x100 pixels
- Recommended resolution: 800x800 pixels or higher
- Color spaces: RGB, Grayscale

### Algorithm Complexity
- Dot detection: O(n²) where n is image size
- Symmetry detection: O(mn) where m is pattern size
- Pattern generation: O(k) where k is number of elements

### Hardware Requirements
- Minimum RAM: 4GB
- Recommended RAM: 8GB or higher
- CPU: Multi-core recommended for batch processing
- Storage: 500MB for installation + space for generated patterns

## References

### Academic Sources
- Ascher, M. (2002). Mathematics Elsewhere: An Exploration of Ideas Across Cultures
- Gerdes, P. (1999). Geometry from Africa: Mathematical and Educational Explorations
- Nagata, S. (2013). Algorithmic Art and Aesthetics in Computer Graphics

### Cultural Context
- Traditional Kolam practices from Tamil Nadu, Andhra Pradesh, Karnataka
- Regional variations: Muggu (Andhra Pradesh), Rangoli (North India), Rangavalli (Karnataka)
- Festival and religious significance in South Indian culture

### Technical References
- OpenCV documentation for image processing
- NumPy/SciPy for mathematical computations
- PIL/Pillow for image manipulation

## License

This project is developed for educational and research purposes. Please respect the cultural significance of traditional Kolam art forms when using this system.

## Acknowledgments

- Traditional Kolam artists and practitioners
- Mathematical researchers in cultural patterns
- Open source computer vision community
- Smart India Hackathon 2024 organizers

## Contact

For questions, suggestions, or collaboration opportunities, please refer to the project documentation or create an issue in the project repository.

---

*This system is part of the Smart India Hackathon 2024 (SIH12507) project for analyzing and recreating traditional Kolam designs using computational methods.*

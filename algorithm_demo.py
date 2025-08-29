"""
Kolam Algorithm Demonstration
============================

This file demonstrates the core algorithms used in the Kolam system with 
step-by-step explanations and visual examples.
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
import cv2
from scipy.spatial.distance import pdist
from scipy import ndimage
import math

def demo_dot_detection_algorithm():
    """Demonstrate how dot detection works step by step."""
    print("="*60)
    print("DOT DETECTION ALGORITHM DEMONSTRATION")
    print("="*60)
    
    # Step 1: Create a synthetic Kolam with known dots
    print("Step 1: Creating synthetic Kolam with known dot positions...")
    
    # Create test image with dots at known positions
    known_dots = [(100, 100), (200, 100), (300, 100),
                  (100, 200), (200, 200), (300, 200),
                  (100, 300), (200, 300), (300, 300)]
    
    # Create white canvas
    test_image = Image.new('RGB', (400, 400), 'white')
    draw = ImageDraw.Draw(test_image)
    
    # Draw dots at known positions
    for x, y in known_dots:
        draw.ellipse([x-8, y-8, x+8, y+8], fill='black')
    
    # Add some connecting lines
    for i in range(3):
        for j in range(2):
            start = (100 + j*100, 100 + i*100)
            end = (100 + (j+1)*100, 100 + i*100)
            draw.line([start, end], fill='black', width=3)
    
    test_image.save('demo_synthetic_kolam.png')
    print(f"  ✓ Created synthetic Kolam with {len(known_dots)} known dots")
    
    # Step 2: Convert to OpenCV format
    print("Step 2: Converting image to OpenCV format...")
    cv_image = cv2.imread('demo_synthetic_kolam.png')
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
    print("  ✓ Converted to grayscale for processing")
    
    # Step 3: Apply preprocessing
    print("Step 3: Applying preprocessing...")
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    print("  ✓ Applied Gaussian blur to reduce noise")
    
    # Step 4: Detect circles using HoughCircles
    print("Step 4: Detecting circles using Hough Transform...")
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=20,
        param1=50,
        param2=30,
        minRadius=3,
        maxRadius=15
    )
    
    detected_dots = []
    if circles is not None:
        circles = np.round(circles[0, :]).astype("int")
        for (x, y, r) in circles:
            detected_dots.append((x, y))
    
    print(f"  ✓ Detected {len(detected_dots)} dots")
    
    # Step 5: Compare with known positions
    print("Step 5: Comparing with known positions...")
    accuracy = calculate_detection_accuracy(known_dots, detected_dots)
    print(f"  ✓ Detection accuracy: {accuracy:.1f}%")
    
    # Visualize results
    visualize_dot_detection(cv_image, known_dots, detected_dots)
    
    return detected_dots

def calculate_detection_accuracy(known_dots, detected_dots, tolerance=15):
    """Calculate accuracy of dot detection."""
    matches = 0
    for known_x, known_y in known_dots:
        for det_x, det_y in detected_dots:
            distance = np.sqrt((known_x - det_x)**2 + (known_y - det_y)**2)
            if distance <= tolerance:
                matches += 1
                break
    return (matches / len(known_dots)) * 100 if known_dots else 0

def visualize_dot_detection(image, known_dots, detected_dots):
    """Create visualization of dot detection results."""
    plt.figure(figsize=(15, 5))
    
    # Original image
    plt.subplot(1, 3, 1)
    plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    plt.title('Original Kolam')
    plt.axis('off')
    
    # Known dot positions
    plt.subplot(1, 3, 2)
    plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    for x, y in known_dots:
        plt.plot(x, y, 'go', markersize=10, label='Known' if (x, y) == known_dots[0] else "")
    plt.title('Known Dot Positions')
    plt.legend()
    plt.axis('off')
    
    # Detected dot positions
    plt.subplot(1, 3, 3)
    plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    for x, y in detected_dots:
        plt.plot(x, y, 'rx', markersize=10, label='Detected' if (x, y) == detected_dots[0] else "")
    plt.title('Detected Dot Positions')
    plt.legend()
    plt.axis('off')
    
    plt.tight_layout()
    plt.savefig('demo_dot_detection_results.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  ✓ Saved visualization as 'demo_dot_detection_results.png'")

def demo_grid_analysis_algorithm():
    """Demonstrate grid structure analysis."""
    print("\n" + "="*60)
    print("GRID ANALYSIS ALGORITHM DEMONSTRATION")
    print("="*60)
    
    # Test with different grid types
    grid_types = ['square', 'triangular']
    
    for grid_type in grid_types:
        print(f"\nAnalyzing {grid_type} grid:")
        
        # Generate test dots for this grid type
        dots = generate_test_grid(grid_type)
        print(f"  ✓ Generated {len(dots)} dots in {grid_type} pattern")
        
        # Step 1: Calculate pairwise distances
        print("  Step 1: Calculating pairwise distances...")
        dots_array = np.array(dots)
        distances = pdist(dots_array)
        print(f"    - Computed {len(distances)} pairwise distances")
        
        # Step 2: Find grid spacing
        print("  Step 2: Finding grid spacing...")
        hist, bins = np.histogram(distances, bins=50)
        most_common_distance = bins[np.argmax(hist)]
        print(f"    - Most common distance: {most_common_distance:.1f}")
        
        # Step 3: Analyze angles
        print("  Step 3: Analyzing angles between dot vectors...")
        angles = analyze_dot_angles(dots)
        print(f"    - Calculated {len(angles)} angles")
        
        # Step 4: Classify grid type
        print("  Step 4: Classifying grid type...")
        detected_type = classify_grid_from_angles(angles)
        print(f"    - Detected grid type: {detected_type}")
        print(f"    - Expected grid type: {grid_type}")
        print(f"    - Classification {'✓ CORRECT' if detected_type == grid_type else '✗ INCORRECT'}")
        
        # Visualize the analysis
        visualize_grid_analysis(dots, angles, grid_type, detected_type)

def generate_test_grid(grid_type, rows=5, cols=5, spacing=50):
    """Generate test dot patterns for different grid types."""
    dots = []
    start_x, start_y = 50, 50
    
    if grid_type == 'square':
        for i in range(rows):
            for j in range(cols):
                x = start_x + j * spacing
                y = start_y + i * spacing
                dots.append((x, y))
    
    elif grid_type == 'triangular':
        for i in range(rows):
            offset = (i % 2) * spacing // 2
            for j in range(cols):
                x = start_x + j * spacing + offset
                y = start_y + i * spacing * 0.866  # sqrt(3)/2
                dots.append((x, y))
    
    return dots

def analyze_dot_angles(dots):
    """Calculate angles between dot vectors for classification."""
    angles = []
    for i, dot1 in enumerate(dots):
        for j, dot2 in enumerate(dots[i+1:], i+1):
            for k, dot3 in enumerate(dots[j+1:], j+1):
                # Calculate angle between vectors from dot1
                v1 = np.array(dot2) - np.array(dot1)
                v2 = np.array(dot3) - np.array(dot1)
                
                # Skip if vectors are too small (same points)
                if np.linalg.norm(v1) < 1e-10 or np.linalg.norm(v2) < 1e-10:
                    continue
                
                # Calculate angle
                cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                cos_angle = np.clip(cos_angle, -1, 1)
                angle = np.degrees(np.arccos(cos_angle))
                angles.append(angle)
    
    return angles

def classify_grid_from_angles(angles):
    """Classify grid type based on angle distribution."""
    if not angles:
        return "insufficient_data"
    
    # Create histogram of angles
    hist, bins = np.histogram(angles, bins=36)  # 5-degree bins
    
    # Find peaks in angle distribution
    peak_indices = []
    for i in range(1, len(hist)-1):
        if hist[i] > hist[i-1] and hist[i] > hist[i+1] and hist[i] > np.max(hist) * 0.1:
            peak_indices.append(i)
    
    # Convert peak indices to angles
    peak_angles = [bins[i] for i in peak_indices]
    
    # Classify based on dominant angles
    has_90_degree = any(abs(angle - 90) < 10 for angle in peak_angles)
    has_60_degree = any(abs(angle - 60) < 10 for angle in peak_angles)
    has_120_degree = any(abs(angle - 120) < 10 for angle in peak_angles)
    
    if has_90_degree:
        return "square"
    elif has_60_degree or has_120_degree:
        return "triangular"
    else:
        return "irregular"

def visualize_grid_analysis(dots, angles, expected_type, detected_type):
    """Visualize grid analysis results."""
    plt.figure(figsize=(15, 5))
    
    # Plot dots
    plt.subplot(1, 3, 1)
    dots_array = np.array(dots)
    plt.scatter(dots_array[:, 0], dots_array[:, 1], c='blue', s=50)
    plt.title(f'Dot Pattern: {expected_type}')
    plt.axis('equal')
    plt.grid(True, alpha=0.3)
    
    # Plot angle histogram
    plt.subplot(1, 3, 2)
    plt.hist(angles, bins=36, alpha=0.7, color='green')
    plt.xlabel('Angle (degrees)')
    plt.ylabel('Frequency')
    plt.title('Angle Distribution')
    plt.axvline(x=60, color='red', linestyle='--', alpha=0.7, label='60°')
    plt.axvline(x=90, color='blue', linestyle='--', alpha=0.7, label='90°')
    plt.axvline(x=120, color='orange', linestyle='--', alpha=0.7, label='120°')
    plt.legend()
    
    # Summary
    plt.subplot(1, 3, 3)
    plt.text(0.1, 0.8, f'Expected: {expected_type}', fontsize=14, transform=plt.gca().transAxes)
    plt.text(0.1, 0.6, f'Detected: {detected_type}', fontsize=14, transform=plt.gca().transAxes)
    
    color = 'green' if detected_type == expected_type else 'red'
    result = 'CORRECT' if detected_type == expected_type else 'INCORRECT'
    plt.text(0.1, 0.4, f'Result: {result}', fontsize=14, color=color, 
             weight='bold', transform=plt.gca().transAxes)
    
    plt.text(0.1, 0.2, f'Angles analyzed: {len(angles)}', fontsize=12, transform=plt.gca().transAxes)
    plt.axis('off')
    plt.title('Classification Result')
    
    plt.tight_layout()
    filename = f'demo_grid_analysis_{expected_type}.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.show()
    print(f"  ✓ Saved visualization as '{filename}'")

def demo_symmetry_detection_algorithm():
    """Demonstrate symmetry detection algorithm."""
    print("\n" + "="*60)
    print("SYMMETRY DETECTION ALGORITHM DEMONSTRATION")
    print("="*60)
    
    # Create test patterns with known symmetries
    symmetry_tests = [
        ("2-fold rotational", create_2fold_pattern()),
        ("4-fold rotational", create_4fold_pattern()),
        ("horizontal reflection", create_horizontal_mirror_pattern()),
        ("no symmetry", create_asymmetric_pattern())
    ]
    
    for symmetry_name, test_image in symmetry_tests:
        print(f"\nTesting: {symmetry_name}")
        
        # Convert PIL to numpy array for processing
        image_array = np.array(test_image.convert('L'))
        
        # Test rotational symmetries
        print("  Testing rotational symmetries...")
        rotational_symmetries = []
        for order in [2, 3, 4, 6, 8]:
            if test_rotational_symmetry(image_array, order):
                rotational_symmetries.append(order)
        
        print(f"    - Detected rotational symmetries: {rotational_symmetries}")
        
        # Test reflectional symmetries
        print("  Testing reflectional symmetries...")
        reflectional_symmetries = []
        
        # Horizontal reflection
        if test_horizontal_symmetry(image_array):
            reflectional_symmetries.append("horizontal")
        
        # Vertical reflection
        if test_vertical_symmetry(image_array):
            reflectional_symmetries.append("vertical")
        
        print(f"    - Detected reflectional symmetries: {reflectional_symmetries}")
        
        # Save test pattern
        filename = f'demo_symmetry_{symmetry_name.replace(" ", "_").replace("-", "")}.png'
        test_image.save(filename)
        print(f"    - Saved test pattern as '{filename}'")

def create_2fold_pattern():
    """Create a pattern with 2-fold rotational symmetry."""
    image = Image.new('RGB', (200, 200), 'white')
    draw = ImageDraw.Draw(image)
    
    # Draw shape in top-left
    draw.rectangle([50, 50, 80, 80], fill='black')
    # Rotate 180° for bottom-right
    draw.rectangle([120, 120, 150, 150], fill='black')
    
    return image

def create_4fold_pattern():
    """Create a pattern with 4-fold rotational symmetry."""
    image = Image.new('RGB', (200, 200), 'white')
    draw = ImageDraw.Draw(image)
    
    # Center point
    center = (100, 100)
    
    # Draw 4 identical shapes rotated by 90°
    positions = [(80, 80), (120, 80), (120, 120), (80, 120)]
    for pos in positions:
        draw.rectangle([pos[0]-10, pos[1]-10, pos[0]+10, pos[1]+10], fill='black')
    
    return image

def create_horizontal_mirror_pattern():
    """Create a pattern with horizontal mirror symmetry."""
    image = Image.new('RGB', (200, 200), 'white')
    draw = ImageDraw.Draw(image)
    
    # Top half
    draw.ellipse([70, 50, 130, 90], fill='black')
    # Bottom half (mirror of top)
    draw.ellipse([70, 110, 130, 150], fill='black')
    
    return image

def create_asymmetric_pattern():
    """Create a pattern with no symmetry."""
    image = Image.new('RGB', (200, 200), 'white')
    draw = ImageDraw.Draw(image)
    
    # Random asymmetric shapes
    draw.ellipse([30, 40, 70, 80], fill='black')
    draw.rectangle([120, 100, 160, 140], fill='black')
    draw.polygon([(90, 50), (110, 70), (80, 90)], fill='black')
    
    return image

def test_rotational_symmetry(image, order, tolerance=0.8):
    """Test if image has rotational symmetry of given order."""
    angle = 360.0 / order
    
    # Rotate image by the test angle
    rotated = ndimage.rotate(image, angle, reshape=False, order=1, mode='constant', cval=255)
    
    # Compare original with rotated
    diff = np.abs(image.astype(float) - rotated.astype(float))
    similarity = 1.0 - (np.mean(diff) / 255.0)
    
    return similarity > tolerance

def test_horizontal_symmetry(image, tolerance=0.8):
    """Test if image has horizontal mirror symmetry."""
    flipped = np.flipud(image)  # Flip upside down
    diff = np.abs(image.astype(float) - flipped.astype(float))
    similarity = 1.0 - (np.mean(diff) / 255.0)
    return similarity > tolerance

def test_vertical_symmetry(image, tolerance=0.8):
    """Test if image has vertical mirror symmetry."""
    flipped = np.fliplr(image)  # Flip left-right
    diff = np.abs(image.astype(float) - flipped.astype(float))
    similarity = 1.0 - (np.mean(diff) / 255.0)
    return similarity > tolerance

def demo_curve_generation_algorithm():
    """Demonstrate curve generation using Bézier curves."""
    print("\n" + "="*60)
    print("CURVE GENERATION ALGORITHM DEMONSTRATION")
    print("="*60)
    
    # Define control points for different curve types
    curve_examples = [
        ("Quadratic Bézier", [(50, 150), (100, 50), (150, 150)]),
        ("S-Curve", [(50, 100), (75, 50), (125, 150), (150, 100)]),
        ("Loop", [(100, 50), (150, 75), (150, 125), (100, 150), (50, 125), (50, 75)])
    ]
    
    plt.figure(figsize=(15, 5))
    
    for idx, (curve_name, control_points) in enumerate(curve_examples):
        plt.subplot(1, 3, idx + 1)
        
        print(f"Generating {curve_name}...")
        
        if curve_name == "Quadratic Bézier":
            curve_points = quadratic_bezier_curve(control_points[0], control_points[1], control_points[2])
        elif curve_name == "S-Curve":
            curve_points = cubic_bezier_curve(control_points[0], control_points[1], 
                                            control_points[2], control_points[3])
        else:  # Loop
            curve_points = generate_smooth_loop(control_points)
        
        # Plot control points
        control_array = np.array(control_points)
        plt.plot(control_array[:, 0], control_array[:, 1], 'ro-', alpha=0.5, label='Control Points')
        
        # Plot generated curve
        curve_array = np.array(curve_points)
        plt.plot(curve_array[:, 0], curve_array[:, 1], 'b-', linewidth=2, label='Generated Curve')
        
        plt.title(curve_name)
        plt.legend()
        plt.axis('equal')
        plt.grid(True, alpha=0.3)
        
        print(f"  ✓ Generated curve with {len(curve_points)} points")
    
    plt.tight_layout()
    plt.savefig('demo_curve_generation.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  ✓ Saved visualization as 'demo_curve_generation.png'")

def quadratic_bezier_curve(p0, p1, p2, num_points=100):
    """Generate quadratic Bézier curve."""
    points = []
    for i in range(num_points):
        t = i / (num_points - 1)
        # B(t) = (1-t)²P0 + 2(1-t)tP1 + t²P2
        x = (1-t)**2 * p0[0] + 2*(1-t)*t * p1[0] + t**2 * p2[0]
        y = (1-t)**2 * p0[1] + 2*(1-t)*t * p1[1] + t**2 * p2[1]
        points.append((x, y))
    return points

def cubic_bezier_curve(p0, p1, p2, p3, num_points=100):
    """Generate cubic Bézier curve."""
    points = []
    for i in range(num_points):
        t = i / (num_points - 1)
        # B(t) = (1-t)³P0 + 3(1-t)²tP1 + 3(1-t)t²P2 + t³P3
        x = (1-t)**3 * p0[0] + 3*(1-t)**2*t * p1[0] + 3*(1-t)*t**2 * p2[0] + t**3 * p3[0]
        y = (1-t)**3 * p0[1] + 3*(1-t)**2*t * p1[1] + 3*(1-t)*t**2 * p2[1] + t**3 * p3[1]
        points.append((x, y))
    return points

def generate_smooth_loop(control_points, num_points=100):
    """Generate smooth closed loop through control points."""
    points = []
    n = len(control_points)
    
    for i in range(num_points):
        t = (i / num_points) * n  # Parameter from 0 to n
        segment = int(t) % n
        local_t = t - int(t)
        
        # Get control points for this segment
        p0 = control_points[segment]
        p1 = control_points[(segment + 1) % n]
        
        # Linear interpolation for simplicity (could use spline)
        x = (1 - local_t) * p0[0] + local_t * p1[0]
        y = (1 - local_t) * p0[1] + local_t * p1[1]
        points.append((x, y))
    
    return points

def main():
    """Run all algorithm demonstrations."""
    print("KOLAM ALGORITHM DEMONSTRATION SUITE")
    print("="*60)
    print("This demonstration shows how each core algorithm works")
    print("with step-by-step explanations and visual examples.")
    print("="*60)
    
    try:
        # Run all demonstrations
        demo_dot_detection_algorithm()
        demo_grid_analysis_algorithm()
        demo_symmetry_detection_algorithm()
        demo_curve_generation_algorithm()
        
        print("\n" + "="*60)
        print("ALGORITHM DEMONSTRATION COMPLETED")
        print("="*60)
        print("✓ All algorithms demonstrated successfully!")
        print("\nGenerated visualization files:")
        
        # List generated files
        demo_files = [
            'demo_synthetic_kolam.png',
            'demo_dot_detection_results.png',
            'demo_grid_analysis_square.png',
            'demo_grid_analysis_triangular.png',
            'demo_symmetry_2fold_rotational.png',
            'demo_symmetry_4fold_rotational.png',
            'demo_symmetry_horizontal_reflection.png',
            'demo_symmetry_no_symmetry.png',
            'demo_curve_generation.png'
        ]
        
        for file in demo_files:
            print(f"  - {file}")
        
        print("\nThese visualizations show:")
        print("1. How dot detection finds circular patterns")
        print("2. How grid analysis classifies square vs triangular arrangements")
        print("3. How symmetry detection identifies rotational and reflectional symmetries")
        print("4. How smooth curves are generated using mathematical equations")
        
    except Exception as e:
        print(f"✗ Demonstration failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

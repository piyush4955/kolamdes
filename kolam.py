"""
Kolam Design Analysis and Recreation System
==========================================

This module provides tools to analyze traditional Kolam designs and recreate them
based on identified mathematical principles.

Kolams are geometric patterns from South Indian tradition that follow specific
design principles:
- Grid-based dot patterns
- Symmetrical designs (rotational, reflectional)
- Continuous curves that don't break
- Mathematical relationships and proportions
"""

import numpy as np
import matplotlib.pyplot as plt
import cv2
from PIL import Image, ImageDraw
import scipy.ndimage as ndimage
from scipy.spatial.distance import pdist, squareform
from scipy.optimize import minimize
import networkx as nx
from typing import List, Tuple, Dict, Optional
import json
import math


class KolamAnalyzer:
    """Analyzes existing Kolam patterns to extract design principles."""
    
    def __init__(self):
        self.dots = []
        self.curves = []
        self.symmetries = []
        self.patterns = {}
        
    def load_image(self, image_path: str) -> np.ndarray:
        """Load and preprocess a Kolam image."""
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image from {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            return gray
        except Exception as e:
            print(f"Error loading image: {e}")
            return None
    
    def detect_dots(self, image: np.ndarray, min_distance: int = 20) -> List[Tuple[int, int]]:
        """Detect dot positions in a Kolam image using blob detection."""
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(image, (5, 5), 0)
        
        # Use HoughCircles to detect circular dots
        circles = cv2.HoughCircles(
            blurred,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=min_distance,
            param1=50,
            param2=30,
            minRadius=3,
            maxRadius=15
        )
        
        dots = []
        if circles is not None:
            circles = np.round(circles[0, :]).astype("int")
            for (x, y, r) in circles:
                dots.append((x, y))
        
        self.dots = dots
        return dots
    
    def analyze_grid_structure(self, dots: List[Tuple[int, int]]) -> Dict:
        """Analyze the grid structure formed by dots."""
        if len(dots) < 4:
            return {"grid_type": "insufficient_dots", "spacing": 0}
        
        dots_array = np.array(dots)
        
        # Calculate pairwise distances
        distances = pdist(dots_array)
        
        # Find the most common distance (grid spacing)
        hist, bins = np.histogram(distances, bins=50)
        most_common_distance = bins[np.argmax(hist)]
        
        # Determine grid type by analyzing angles
        angles = []
        for i, dot1 in enumerate(dots):
            for j, dot2 in enumerate(dots[i+1:], i+1):
                for k, dot3 in enumerate(dots[j+1:], j+1):
                    # Calculate angle between vectors
                    v1 = np.array(dot2) - np.array(dot1)
                    v2 = np.array(dot3) - np.array(dot1)
                    
                    if np.linalg.norm(v1) > 0 and np.linalg.norm(v2) > 0:
                        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                        cos_angle = np.clip(cos_angle, -1, 1)
                        angle = np.degrees(np.arccos(cos_angle))
                        angles.append(angle)
        
        # Determine grid type based on common angles
        angle_hist, angle_bins = np.histogram(angles, bins=36)
        dominant_angles = angle_bins[np.argsort(angle_hist)[-3:]]
        
        if any(abs(angle - 90) < 5 for angle in dominant_angles):
            grid_type = "square"
        elif any(abs(angle - 60) < 5 for angle in dominant_angles):
            grid_type = "triangular"
        else:
            grid_type = "irregular"
        
        return {
            "grid_type": grid_type,
            "spacing": most_common_distance,
            "dot_count": len(dots),
            "dominant_angles": dominant_angles.tolist()
        }
    
    def detect_symmetries(self, image: np.ndarray) -> Dict:
        """Detect various types of symmetries in the Kolam pattern."""
        height, width = image.shape
        center = (width // 2, height // 2)
        
        symmetries = {
            "rotational": [],
            "reflectional": [],
            "translational": False
        }
        
        # Test rotational symmetries (2, 3, 4, 6, 8-fold)
        for n in [2, 3, 4, 6, 8]:
            angle = 360 / n
            rotated = ndimage.rotate(image, angle, reshape=False, order=1, mode='constant', cval=255)
            
            # Compare with original (allowing some tolerance for rotation artifacts)
            diff = np.abs(image.astype(float) - rotated.astype(float))
            similarity = 1 - (np.mean(diff) / 255)
            
            if similarity > 0.8:  # 80% similarity threshold
                symmetries["rotational"].append(n)
        
        # Test reflectional symmetries (horizontal, vertical, diagonal)
        # Horizontal reflection
        h_flipped = np.flipud(image)
        h_diff = np.abs(image.astype(float) - h_flipped.astype(float))
        h_similarity = 1 - (np.mean(h_diff) / 255)
        
        # Vertical reflection
        v_flipped = np.fliplr(image)
        v_diff = np.abs(image.astype(float) - v_flipped.astype(float))
        v_similarity = 1 - (np.mean(v_diff) / 255)
        
        if h_similarity > 0.8:
            symmetries["reflectional"].append("horizontal")
        if v_similarity > 0.8:
            symmetries["reflectional"].append("vertical")
        
        # Diagonal reflections
        diag1 = np.transpose(image)
        if diag1.shape == image.shape:
            diag1_diff = np.abs(image.astype(float) - diag1.astype(float))
            diag1_similarity = 1 - (np.mean(diag1_diff) / 255)
            if diag1_similarity > 0.8:
                symmetries["reflectional"].append("diagonal_main")
        
        return symmetries
    
    def extract_curves(self, image: np.ndarray) -> List[np.ndarray]:
        """Extract curved lines from the Kolam pattern."""
        # Edge detection
        edges = cv2.Canny(image, 50, 150, apertureSize=3)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        curves = []
        for contour in contours:
            if len(contour) > 10:  # Filter out very small contours
                # Simplify contour
                epsilon = 0.02 * cv2.arcLength(contour, True)
                simplified = cv2.approxPolyDP(contour, epsilon, True)
                curves.append(simplified.reshape(-1, 2))
        
        self.curves = curves
        return curves
    
    def analyze_pattern(self, image_path: str) -> Dict:
        """Complete analysis of a Kolam pattern."""
        image = self.load_image(image_path)
        if image is None:
            return {"error": "Could not load image"}
        
        # Detect dots
        dots = self.detect_dots(image)
        
        # Analyze grid structure
        grid_info = self.analyze_grid_structure(dots)
        
        # Detect symmetries
        symmetries = self.detect_symmetries(image)
        
        # Extract curves
        curves = self.extract_curves(image)
        
        analysis = {
            "dots": dots,
            "grid_structure": grid_info,
            "symmetries": symmetries,
            "curves": len(curves),
            "image_dimensions": image.shape
        }
        
        self.patterns = analysis
        return analysis


class KolamGenerator:
    """Generates Kolam patterns based on design principles."""
    
    def __init__(self, width: int = 800, height: int = 800):
        self.width = width
        self.height = height
        self.canvas = None
        self.dots = []
        
    def create_dot_grid(self, grid_type: str = "square", spacing: int = 40, 
                       rows: int = 15, cols: int = 15) -> List[Tuple[int, int]]:
        """Create a grid of dots based on specified parameters."""
        dots = []
        
        start_x = (self.width - (cols - 1) * spacing) // 2
        start_y = (self.height - (rows - 1) * spacing) // 2
        
        if grid_type == "square":
            for i in range(rows):
                for j in range(cols):
                    x = start_x + j * spacing
                    y = start_y + i * spacing
                    dots.append((x, y))
        
        elif grid_type == "triangular":
            for i in range(rows):
                offset = (i % 2) * spacing // 2
                for j in range(cols):
                    x = start_x + j * spacing + offset
                    y = start_y + i * spacing * 0.866  # sqrt(3)/2
                    dots.append((x, y))
        
        self.dots = dots
        return dots
    
    def draw_dots(self, image: Image.Image, dots: List[Tuple[int, int]], 
                  dot_radius: int = 3, color: str = "black") -> Image.Image:
        """Draw dots on the image."""
        draw = ImageDraw.Draw(image)
        for x, y in dots:
            draw.ellipse([x-dot_radius, y-dot_radius, x+dot_radius, y+dot_radius], 
                        fill=color)
        return image
    
    def draw_curve_between_dots(self, image: Image.Image, start_dot: Tuple[int, int], 
                              end_dot: Tuple[int, int], curve_type: str = "smooth") -> Image.Image:
        """Draw a curve between two dots."""
        draw = ImageDraw.Draw(image)
        
        if curve_type == "straight":
            draw.line([start_dot, end_dot], fill="black", width=2)
        
        elif curve_type == "smooth":
            # Create a smooth curve using intermediate points
            x1, y1 = start_dot
            x2, y2 = end_dot
            
            # Calculate control points for a Bezier curve
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            
            # Add some curvature
            offset = 20
            ctrl_x = mid_x + offset * (y2 - y1) / np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            ctrl_y = mid_y - offset * (x2 - x1) / np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            
            # Draw quadratic Bezier curve using line segments
            points = []
            for t in np.linspace(0, 1, 50):
                x = (1-t)**2 * x1 + 2*(1-t)*t * ctrl_x + t**2 * x2
                y = (1-t)**2 * y1 + 2*(1-t)*t * ctrl_y + t**2 * y2
                points.append((x, y))
            
            for i in range(len(points)-1):
                draw.line([points[i], points[i+1]], fill="black", width=2)
        
        return image
    
    def create_traditional_pattern(self, pattern_name: str) -> Image.Image:
        """Create a specific traditional Kolam pattern."""
        image = Image.new('RGB', (self.width, self.height), 'white')
        
        if pattern_name == "simple_square":
            # Create a simple square pattern
            dots = self.create_dot_grid("square", spacing=60, rows=7, cols=7)
            image = self.draw_dots(image, dots, dot_radius=4)
            
            # Connect dots in a square pattern
            for i in range(len(dots)):
                row = i // 7
                col = i % 7
                
                # Connect to right neighbor
                if col < 6:
                    right_neighbor = dots[i + 1]
                    image = self.draw_curve_between_dots(image, dots[i], right_neighbor, "smooth")
                
                # Connect to bottom neighbor
                if row < 6:
                    bottom_neighbor = dots[i + 7]
                    image = self.draw_curve_between_dots(image, dots[i], bottom_neighbor, "smooth")
        
        elif pattern_name == "flower_petals":
            # Create a flower-like pattern
            center_dots = self.create_dot_grid("square", spacing=80, rows=5, cols=5)
            image = self.draw_dots(image, center_dots, dot_radius=5)
            
            # Create petal patterns around each dot
            for dot in center_dots:
                x, y = dot
                # Create 4 petals around each dot
                for angle in [0, 90, 180, 270]:
                    petal_x = x + 30 * np.cos(np.radians(angle))
                    petal_y = y + 30 * np.sin(np.radians(angle))
                    image = self.draw_curve_between_dots(image, (x, y), (petal_x, petal_y), "smooth")
        
        elif pattern_name == "mandala":
            # Create a circular mandala pattern
            center_x, center_y = self.width // 2, self.height // 2
            
            # Create concentric circles of dots
            all_dots = [(center_x, center_y)]  # Center dot
            
            for radius in [60, 120, 180]:
                circle_dots = []
                num_dots = max(8, int(2 * np.pi * radius / 40))  # Adjust density
                
                for i in range(num_dots):
                    angle = 2 * np.pi * i / num_dots
                    x = center_x + radius * np.cos(angle)
                    y = center_y + radius * np.sin(angle)
                    circle_dots.append((x, y))
                
                all_dots.extend(circle_dots)
            
            image = self.draw_dots(image, all_dots, dot_radius=4)
            
            # Connect dots in mandala pattern
            for i, dot in enumerate(all_dots[1:], 1):  # Skip center
                # Connect each dot to center
                image = self.draw_curve_between_dots(image, all_dots[0], dot, "smooth")
                
                # Connect adjacent dots in same circle
                if i > 1 and i <= 8:  # First circle
                    next_idx = 2 if i == 8 else i + 1
                    image = self.draw_curve_between_dots(image, dot, all_dots[next_idx], "smooth")
        
        elif pattern_name == "spiral":
            # Create a spiral pattern
            center_x, center_y = self.width // 2, self.height // 2
            spiral_dots = []
            
            # Generate spiral points
            for t in np.linspace(0, 6 * np.pi, 100):
                radius = 5 * t  # Increasing radius
                x = center_x + radius * np.cos(t)
                y = center_y + radius * np.sin(t)
                
                if 0 <= x < self.width and 0 <= y < self.height:
                    spiral_dots.append((x, y))
            
            # Sample dots for grid
            sampled_dots = spiral_dots[::8]  # Every 8th point
            image = self.draw_dots(image, sampled_dots, dot_radius=3)
            
            # Connect spiral
            for i in range(len(spiral_dots) - 1):
                image = self.draw_curve_between_dots(image, spiral_dots[i], spiral_dots[i + 1], "straight")
        
        elif pattern_name == "geometric":
            # Create complex geometric pattern
            dots = self.create_dot_grid("triangular", spacing=50, rows=9, cols=9)
            image = self.draw_dots(image, dots, dot_radius=3)
            
            # Create geometric connections
            for i, dot1 in enumerate(dots):
                for j, dot2 in enumerate(dots[i+1:], i+1):
                    distance = np.sqrt((dot1[0] - dot2[0])**2 + (dot1[1] - dot2[1])**2)
                    
                    # Connect dots at specific distances for geometric patterns
                    if 45 <= distance <= 55 or 85 <= distance <= 95:
                        image = self.draw_curve_between_dots(image, dot1, dot2, "straight")
        
        return image
    
    def apply_symmetry(self, image: Image.Image, symmetry_type: str) -> Image.Image:
        """Apply symmetry transformations to enhance the pattern."""
        if symmetry_type == "rotational_4":
            # Create 4-fold rotational symmetry
            quarter_width = self.width // 2
            quarter_height = self.height // 2
            
            # Get the top-left quarter
            quarter = image.crop((0, 0, quarter_width, quarter_height))
            
            # Create full image with 4-fold symmetry
            result = Image.new('RGB', (self.width, self.height), 'white')
            
            # Top-left (original)
            result.paste(quarter, (0, 0))
            
            # Top-right (horizontal flip)
            result.paste(quarter.transpose(Image.FLIP_LEFT_RIGHT), (quarter_width, 0))
            
            # Bottom-left (vertical flip)
            result.paste(quarter.transpose(Image.FLIP_TOP_BOTTOM), (0, quarter_height))
            
            # Bottom-right (both flips)
            result.paste(quarter.transpose(Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_TOP_BOTTOM), 
                        (quarter_width, quarter_height))
            
            return result
        
        return image
    
    def generate_kolam(self, pattern_type: str = "simple_square", 
                      symmetry: str = None) -> Image.Image:
        """Generate a complete Kolam pattern."""
        image = self.create_traditional_pattern(pattern_type)
        
        if symmetry:
            image = self.apply_symmetry(image, symmetry)
        
        return image


class KolamVisualizer:
    """Visualization tools for Kolam patterns."""
    
    @staticmethod
    def display_analysis(analysis: Dict):
        """Display the analysis results with visualizations."""
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # Plot dots
        if analysis.get("dots"):
            dots = np.array(analysis["dots"])
            axes[0, 0].scatter(dots[:, 0], dots[:, 1], c='red', s=50)
            axes[0, 0].set_title(f'Detected Dots ({len(dots)} dots)')
            axes[0, 0].set_aspect('equal')
        
        # Grid structure info
        grid_info = analysis.get("grid_structure", {})
        axes[0, 1].text(0.1, 0.8, f"Grid Type: {grid_info.get('grid_type', 'Unknown')}", 
                       transform=axes[0, 1].transAxes, fontsize=12)
        axes[0, 1].text(0.1, 0.6, f"Spacing: {grid_info.get('spacing', 0):.1f}", 
                       transform=axes[0, 1].transAxes, fontsize=12)
        axes[0, 1].text(0.1, 0.4, f"Dots: {grid_info.get('dot_count', 0)}", 
                       transform=axes[0, 1].transAxes, fontsize=12)
        axes[0, 1].set_title('Grid Structure')
        axes[0, 1].axis('off')
        
        # Symmetries
        symmetries = analysis.get("symmetries", {})
        y_pos = 0.8
        axes[1, 0].text(0.1, y_pos, "Symmetries Found:", transform=axes[1, 0].transAxes, 
                       fontsize=12, fontweight='bold')
        y_pos -= 0.15
        
        if symmetries.get("rotational"):
            axes[1, 0].text(0.1, y_pos, f"Rotational: {symmetries['rotational']}", 
                           transform=axes[1, 0].transAxes, fontsize=10)
            y_pos -= 0.1
        
        if symmetries.get("reflectional"):
            axes[1, 0].text(0.1, y_pos, f"Reflectional: {symmetries['reflectional']}", 
                           transform=axes[1, 0].transAxes, fontsize=10)
            y_pos -= 0.1
        
        axes[1, 0].set_title('Symmetry Analysis')
        axes[1, 0].axis('off')
        
        # Pattern summary
        axes[1, 1].text(0.1, 0.8, f"Curves: {analysis.get('curves', 0)}", 
                       transform=axes[1, 1].transAxes, fontsize=12)
        if analysis.get("image_dimensions"):
            dims = analysis["image_dimensions"]
            axes[1, 1].text(0.1, 0.6, f"Image: {dims[1]}x{dims[0]}", 
                           transform=axes[1, 1].transAxes, fontsize=12)
        axes[1, 1].set_title('Pattern Summary')
        axes[1, 1].axis('off')
        
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def show_kolam(image: Image.Image, title: str = "Generated Kolam"):
        """Display a generated Kolam pattern."""
        plt.figure(figsize=(10, 10))
        plt.imshow(image)
        plt.title(title, fontsize=16)
        plt.axis('off')
        plt.show()
    
    @staticmethod
    def compare_patterns(original: Image.Image, generated: Image.Image):
        """Compare original and generated patterns side by side."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7))
        
        ax1.imshow(original)
        ax1.set_title('Original Pattern', fontsize=14)
        ax1.axis('off')
        
        ax2.imshow(generated)
        ax2.set_title('Generated Pattern', fontsize=14)
        ax2.axis('off')
        
        plt.tight_layout()
        plt.show()


def main():
    """Example usage of the Kolam system."""
    print("Kolam Design Analysis and Recreation System")
    print("=" * 50)
    
    # Create a generator and generate some patterns
    generator = KolamGenerator(800, 800)
    
    # Generate different patterns
    simple_pattern = generator.generate_kolam("simple_square")
    flower_pattern = generator.generate_kolam("flower_petals")
    symmetric_pattern = generator.generate_kolam("simple_square", "rotational_4")
    
    # Display the patterns
    KolamVisualizer.show_kolam(simple_pattern, "Simple Square Kolam")
    KolamVisualizer.show_kolam(flower_pattern, "Flower Petals Kolam")
    KolamVisualizer.show_kolam(symmetric_pattern, "4-Fold Symmetric Kolam")
    
    print("\nKolam patterns generated successfully!")
    print("To analyze existing patterns, use KolamAnalyzer.analyze_pattern('image_path')")


if __name__ == "__main__":
    main()

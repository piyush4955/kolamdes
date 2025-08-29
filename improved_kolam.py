"""
Improved Kolam System - No ML Required!
======================================

Enhanced system that can:
1. Analyze uploaded Kolam images to identify pattern type
2. Take user input for custom pattern generation
3. Generate improved Kolam patterns with more options
4. Provide detailed pattern information

Uses only computer vision and geometric analysis - no machine learning needed!
"""

import numpy as np
import matplotlib.pyplot as plt
import cv2
from PIL import Image, ImageDraw, ImageFont
import scipy.ndimage as ndimage
from scipy.spatial.distance import pdist
from typing import List, Tuple, Dict, Optional
import json
import math
import os


class ImprovedKolamAnalyzer:
    """Enhanced analyzer that identifies Kolam types using geometric rules."""
    
    def __init__(self):
        self.pattern_rules = self._load_pattern_rules()
    
    def _load_pattern_rules(self) -> Dict:
        """Define rules for identifying different Kolam patterns."""
        return {
            'simple_square': {
                'grid_angles': [85, 95],  # Around 90 degrees
                'dot_density': [0.1, 0.5],  # Low to medium density
                'symmetry_types': ['horizontal', 'vertical'],
                'curve_complexity': 'low'
            },
            'flower_petals': {
                'grid_angles': [85, 95],
                'dot_density': [0.3, 0.7],
                'symmetry_types': ['rotational'],
                'curve_complexity': 'medium',
                'radial_patterns': True
            },
            'mandala': {
                'grid_angles': [0, 180],  # All angles (circular)
                'dot_density': [0.5, 1.0],  # High density
                'symmetry_types': ['rotational'],
                'curve_complexity': 'high',
                'concentric_circles': True
            },
            'geometric': {
                'grid_angles': [55, 65, 115, 125],  # 60° and 120° (triangular)
                'dot_density': [0.4, 0.8],
                'symmetry_types': ['rotational', 'reflectional'],
                'curve_complexity': 'high'
            },
            'spiral': {
                'grid_angles': [0, 180],
                'dot_density': [0.2, 0.6],
                'curve_complexity': 'medium',
                'spiral_detected': True
            }
        }
    
    def analyze_image(self, image_path: str) -> Dict:
        """Analyze uploaded Kolam image to identify pattern type."""
        print(f"🔍 Analyzing Kolam image: {image_path}")
        
        # Load image
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if image is None:
            return {"error": "Could not load image", "pattern_type": "unknown"}
        
        # Extract features
        features = self._extract_image_features(image)
        
        # Identify pattern type
        pattern_type = self._identify_pattern_type(features)
        
        # Get detailed analysis
        analysis = {
            "pattern_type": pattern_type,
            "confidence": features['confidence'],
            "dots_detected": len(features['dots']),
            "grid_spacing": features['grid_spacing'],
            "symmetries": features['symmetries'],
            "recommendations": self._get_recommendations(pattern_type, features),
            "cultural_info": self._get_cultural_info(pattern_type)
        }
        
        print(f"✅ Identified as: {pattern_type} (confidence: {features['confidence']:.2f})")
        return analysis
    
    def _extract_image_features(self, image: np.ndarray) -> Dict:
        """Extract geometric features from image."""
        features = {}
        
        # 1. Detect dots
        dots = self._detect_dots_improved(image)
        features['dots'] = dots
        features['dot_count'] = len(dots)
        
        # 2. Calculate dot density
        image_area = image.shape[0] * image.shape[1]
        features['dot_density'] = len(dots) / (image_area / 10000)  # Normalize per 100x100 area
        
        # 3. Analyze grid structure
        if len(dots) >= 3:
            angles = self._calculate_grid_angles(dots)
            features['dominant_angles'] = angles
            features['grid_spacing'] = self._calculate_grid_spacing(dots)
        else:
            features['dominant_angles'] = []
            features['grid_spacing'] = 0
        
        # 4. Detect symmetries
        features['symmetries'] = self._detect_symmetries_simple(image)
        
        # 5. Analyze curve complexity
        features['curve_complexity'] = self._analyze_curve_complexity(image)
        
        # 6. Check for special patterns
        features['has_concentric_circles'] = self._detect_concentric_circles(image)
        features['has_spiral'] = self._detect_spiral_pattern(image)
        features['has_radial_pattern'] = self._detect_radial_pattern(dots)
        
        # 7. Overall confidence
        features['confidence'] = self._calculate_confidence(features)
        
        return features
    
    def _detect_dots_improved(self, image: np.ndarray) -> List[Tuple[int, int]]:
        """Improved dot detection using multiple methods."""
        dots = []
        
        # Method 1: HoughCircles
        blurred = cv2.GaussianBlur(image, (5, 5), 0)
        circles = cv2.HoughCircles(
            blurred, cv2.HOUGH_GRADIENT, dp=1, minDist=15,
            param1=50, param2=25, minRadius=2, maxRadius=25
        )
        
        if circles is not None:
            circles = np.round(circles[0, :]).astype("int")
            for (x, y, r) in circles:
                dots.append((x, y))
        
        # Method 2: Contour detection for backup
        if len(dots) < 3:
            _, binary = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 5 < area < 200:  # Reasonable dot size
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        dots.append((cx, cy))
        
        return dots
    
    def _calculate_grid_angles(self, dots: List[Tuple[int, int]]) -> List[float]:
        """Calculate dominant angles in the dot arrangement."""
        if len(dots) < 3:
            return []
        
        angles = []
        for i, dot1 in enumerate(dots):
            for j, dot2 in enumerate(dots[i+1:], i+1):
                for k, dot3 in enumerate(dots[j+1:], j+1):
                    v1 = np.array(dot2) - np.array(dot1)
                    v2 = np.array(dot3) - np.array(dot1)
                    
                    if np.linalg.norm(v1) > 5 and np.linalg.norm(v2) > 5:
                        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                        cos_angle = np.clip(cos_angle, -1, 1)
                        angle = np.degrees(np.arccos(cos_angle))
                        angles.append(angle)
        
        # Find dominant angles
        if angles:
            hist, bins = np.histogram(angles, bins=18)  # 10-degree bins
            peak_indices = []
            for i in range(1, len(hist)-1):
                if hist[i] > hist[i-1] and hist[i] > hist[i+1] and hist[i] > np.max(hist) * 0.3:
                    peak_indices.append(i)
            
            dominant_angles = [bins[i] for i in peak_indices]
            return dominant_angles
        
        return []
    
    def _calculate_grid_spacing(self, dots: List[Tuple[int, int]]) -> float:
        """Calculate average spacing between dots."""
        if len(dots) < 2:
            return 0
        
        distances = pdist(np.array(dots))
        # Return most common distance (grid spacing)
        hist, bins = np.histogram(distances, bins=20)
        return bins[np.argmax(hist)]
    
    def _detect_symmetries_simple(self, image: np.ndarray) -> Dict:
        """Simple symmetry detection using image comparison."""
        symmetries = []
        
        # Test horizontal symmetry
        h_flipped = np.flipud(image)
        h_diff = np.mean(np.abs(image.astype(float) - h_flipped.astype(float)))
        if h_diff < 50:  # Threshold for similarity
            symmetries.append('horizontal')
        
        # Test vertical symmetry
        v_flipped = np.fliplr(image)
        v_diff = np.mean(np.abs(image.astype(float) - v_flipped.astype(float)))
        if v_diff < 50:
            symmetries.append('vertical')
        
        # Test rotational symmetries
        for order in [2, 4, 8]:
            angle = 360 / order
            rotated = ndimage.rotate(image, angle, reshape=False, mode='constant', cval=255)
            rot_diff = np.mean(np.abs(image.astype(float) - rotated.astype(float)))
            if rot_diff < 60:
                symmetries.append(f'rotational_{order}')
        
        return symmetries
    
    def _analyze_curve_complexity(self, image: np.ndarray) -> str:
        """Analyze curve complexity based on edge detection."""
        edges = cv2.Canny(image, 50, 150)
        edge_count = np.sum(edges > 0)
        
        # Classify complexity based on edge density
        total_pixels = image.shape[0] * image.shape[1]
        edge_density = edge_count / total_pixels
        
        if edge_density < 0.05:
            return 'low'
        elif edge_density < 0.15:
            return 'medium'
        else:
            return 'high'
    
    def _detect_concentric_circles(self, image: np.ndarray) -> bool:
        """Check if image has concentric circular patterns."""
        circles = cv2.HoughCircles(
            image, cv2.HOUGH_GRADIENT, dp=1, minDist=30,
            param1=50, param2=50, minRadius=20, maxRadius=200
        )
        
        return circles is not None and len(circles[0]) >= 2
    
    def _detect_spiral_pattern(self, image: np.ndarray) -> bool:
        """Detect spiral patterns using contour analysis."""
        edges = cv2.Canny(image, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            # Check if contour forms a spiral-like shape
            if len(contour) > 50:  # Long contour
                # Calculate if it curves in a spiral manner
                # Simplified check: long, curved contour
                arc_length = cv2.arcLength(contour, False)
                area = cv2.contourArea(contour)
                if area > 0 and arc_length / area > 0.5:  # High perimeter to area ratio
                    return True
        
        return False
    
    def _detect_radial_pattern(self, dots: List[Tuple[int, int]]) -> bool:
        """Check if dots are arranged in radial pattern."""
        if len(dots) < 5:
            return False
        
        # Find center point (median of all dots)
        dots_array = np.array(dots)
        center_x = np.median(dots_array[:, 0])
        center_y = np.median(dots_array[:, 1])
        
        # Calculate distances from center
        distances = [np.sqrt((x - center_x)**2 + (y - center_y)**2) for x, y in dots]
        
        # Check if dots form concentric circles
        distance_hist, bins = np.histogram(distances, bins=min(10, len(distances)))
        peaks = np.where(distance_hist > len(distances) * 0.2)[0]  # Significant peaks
        
        return len(peaks) >= 2  # At least 2 concentric levels
    
    def _identify_pattern_type(self, features: Dict) -> str:
        """Identify pattern type based on extracted features."""
        scores = {}
        
        for pattern_name, rules in self.pattern_rules.items():
            score = 0
            max_score = 0
            
            # Check dot density
            density = features['dot_density']
            if rules['dot_density'][0] <= density <= rules['dot_density'][1]:
                score += 20
            max_score += 20
            
            # Check dominant angles
            dominant_angles = features['dominant_angles']
            angle_match = False
            for angle in dominant_angles:
                for rule_angle in rules['grid_angles']:
                    if abs(angle - rule_angle) < 15:  # 15-degree tolerance
                        angle_match = True
                        break
                if angle_match:
                    break
            
            if angle_match or not rules['grid_angles']:  # Some patterns accept any angle
                score += 25
            max_score += 25
            
            # Check symmetries
            symmetries = features['symmetries']
            for sym_type in rules['symmetry_types']:
                if sym_type in symmetries or any(sym_type in s for s in symmetries):
                    score += 15
            max_score += 15 * len(rules['symmetry_types'])
            
            # Check curve complexity
            complexity = features['curve_complexity']
            if complexity == rules['curve_complexity']:
                score += 20
            elif (complexity == 'medium' and rules['curve_complexity'] in ['low', 'high']):
                score += 10  # Partial match
            max_score += 20
            
            # Check special features
            if rules.get('concentric_circles') and features['has_concentric_circles']:
                score += 15
            if rules.get('spiral_detected') and features['has_spiral']:
                score += 15
            if rules.get('radial_patterns') and features['has_radial_pattern']:
                score += 15
            
            max_score += 15  # For special features
            
            # Calculate normalized score
            normalized_score = score / max_score if max_score > 0 else 0
            scores[pattern_name] = normalized_score
        
        # Return pattern type with highest score
        best_pattern = max(scores.keys(), key=lambda k: scores[k])
        return best_pattern
    
    def _calculate_confidence(self, features: Dict) -> float:
        """Calculate overall confidence in the analysis."""
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on detected features
        if len(features['dots']) >= 5:
            confidence += 0.2
        
        if features['dominant_angles']:
            confidence += 0.1
        
        if features['symmetries']:
            confidence += 0.1
        
        if features['grid_spacing'] > 10:
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _get_recommendations(self, pattern_type: str, features: Dict) -> List[str]:
        """Get recommendations for improving the pattern."""
        recommendations = []
        
        if features['confidence'] < 0.7:
            recommendations.append("💡 Try using a higher resolution image for better analysis")
        
        if len(features['dots']) < 5:
            recommendations.append("📍 Consider patterns with more visible dots")
        
        if not features['symmetries']:
            recommendations.append("🔄 Traditional Kolams often have symmetrical elements")
        
        if pattern_type == 'simple_square':
            recommendations.append("➕ Try adding curved connections between dots")
        elif pattern_type == 'mandala':
            recommendations.append("🌸 Consider adding more concentric circles for complexity")
        elif pattern_type == 'flower_petals':
            recommendations.append("🌺 Add more petal variations around center points")
        
        return recommendations
    
    def _get_cultural_info(self, pattern_type: str) -> Dict:
        """Get cultural information for the pattern type."""
        cultural_info = {
            'simple_square': {
                'traditional_name': 'Chaturasra Kolam',
                'region': 'Tamil Nadu',
                'meaning': 'Represents stability and balance',
                'occasions': 'Daily morning practice',
                'difficulty': 'Beginner'
            },
            'flower_petals': {
                'traditional_name': 'Pushpa Kolam',
                'region': 'South India',
                'meaning': 'Celebrates nature and beauty',
                'occasions': 'Festivals and celebrations',
                'difficulty': 'Intermediate'
            },
            'mandala': {
                'traditional_name': 'Mandala Kolam',
                'region': 'Pan-Indian',
                'meaning': 'Cosmic unity and spiritual journey',
                'occasions': 'Religious ceremonies',
                'difficulty': 'Advanced'
            },
            'geometric': {
                'traditional_name': 'Yantra Kolam',
                'region': 'Karnataka, Andhra Pradesh',
                'meaning': 'Mathematical harmony',
                'occasions': 'Special ceremonies',
                'difficulty': 'Advanced'
            },
            'spiral': {
                'traditional_name': 'Chakra Kolam',
                'region': 'Tamil Nadu',
                'meaning': 'Cycle of life and energy',
                'occasions': 'Spiritual practices',
                'difficulty': 'Intermediate'
            }
        }
        
        return cultural_info.get(pattern_type, {
            'traditional_name': 'Traditional Kolam',
            'region': 'South India',
            'meaning': 'Sacred geometric pattern',
            'occasions': 'Various',
            'difficulty': 'Unknown'
        })


class ImprovedKolamGenerator:
    """Enhanced generator with user customization options."""
    
    def __init__(self, width: int = 800, height: int = 800):
        self.width = width
        self.height = height
        self.center_x = width // 2
        self.center_y = height // 2
    
    def generate_custom_kolam(self, user_input: Dict) -> Image.Image:
        """Generate Kolam based on user specifications."""
        print(f"🎨 Generating custom Kolam with user specifications...")
        
        pattern_type = user_input.get('pattern_type', 'simple_square')
        grid_size = user_input.get('grid_size', 7)
        spacing = user_input.get('spacing', 60)
        symmetry = user_input.get('symmetry', None)
        colors = user_input.get('colors', {'dots': 'black', 'lines': 'blue'})
        line_width = user_input.get('line_width', 2)
        dot_size = user_input.get('dot_size', 4)
        
        # Create canvas
        image = Image.new('RGB', (self.width, self.height), 'white')
        draw = ImageDraw.Draw(image)
        
        # Generate pattern based on type
        if pattern_type == 'simple_square':
            image = self._create_custom_square(image, draw, grid_size, spacing, colors, dot_size, line_width)
        elif pattern_type == 'flower_petals':
            image = self._create_custom_flower(image, draw, grid_size, spacing, colors, dot_size, line_width)
        elif pattern_type == 'mandala':
            image = self._create_custom_mandala(image, draw, user_input)
        elif pattern_type == 'geometric':
            image = self._create_custom_geometric(image, draw, grid_size, spacing, colors, dot_size, line_width)
        elif pattern_type == 'spiral':
            image = self._create_custom_spiral(image, draw, user_input)
        
        # Apply symmetry if requested
        if symmetry:
            image = self._apply_symmetry(image, symmetry)
        
        print(f"✅ Generated {pattern_type} Kolam successfully!")
        return image
    
    def _create_custom_square(self, image, draw, grid_size, spacing, colors, dot_size, line_width):
        """Create customizable square pattern."""
        # Calculate starting position to center the grid
        total_width = (grid_size - 1) * spacing
        total_height = (grid_size - 1) * spacing
        start_x = (self.width - total_width) // 2
        start_y = (self.height - total_height) // 2
        
        # Create dot grid
        dots = []
        for i in range(grid_size):
            for j in range(grid_size):
                x = start_x + j * spacing
                y = start_y + i * spacing
                dots.append((x, y))
                # Draw dot
                draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                           fill=colors['dots'])
        
        # Connect dots with curves
        for i in range(len(dots)):
            row = i // grid_size
            col = i % grid_size
            
            # Connect to right neighbor
            if col < grid_size - 1:
                start = dots[i]
                end = dots[i + 1]
                self._draw_curved_line(draw, start, end, colors['lines'], line_width)
            
            # Connect to bottom neighbor
            if row < grid_size - 1:
                start = dots[i]
                end = dots[i + grid_size]
                self._draw_curved_line(draw, start, end, colors['lines'], line_width)
        
        return image
    
    def _create_custom_flower(self, image, draw, grid_size, spacing, colors, dot_size, line_width):
        """Create customizable flower pattern."""
        # Center grid of dots
        center_dots = []
        grid_start_x = self.center_x - (grid_size // 2) * spacing
        grid_start_y = self.center_y - (grid_size // 2) * spacing
        
        for i in range(grid_size):
            for j in range(grid_size):
                x = grid_start_x + j * spacing
                y = grid_start_y + i * spacing
                center_dots.append((x, y))
                draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                           fill=colors['dots'])
        
        # Create petals around each center dot
        petal_length = spacing // 2
        for center in center_dots:
            cx, cy = center
            # Create 4 or 8 petals based on spacing
            num_petals = 8 if spacing > 70 else 4
            
            for i in range(num_petals):
                angle = 2 * np.pi * i / num_petals
                petal_end_x = cx + petal_length * np.cos(angle)
                petal_end_y = cy + petal_length * np.sin(angle)
                
                # Draw petal curve
                self._draw_curved_line(draw, center, (petal_end_x, petal_end_y), 
                                     colors['lines'], line_width)
        
        return image
    
    def _create_custom_mandala(self, image, draw, user_input):
        """Create customizable mandala pattern."""
        num_circles = user_input.get('num_circles', 3)
        max_radius = min(self.width, self.height) // 3
        colors = user_input.get('colors', {'dots': 'black', 'lines': 'blue'})
        dot_size = user_input.get('dot_size', 4)
        
        # Center dot
        draw.ellipse([self.center_x-dot_size, self.center_y-dot_size, 
                     self.center_x+dot_size, self.center_y+dot_size], 
                    fill=colors['dots'])
        
        # Concentric circles
        for circle_num in range(1, num_circles + 1):
            radius = (max_radius * circle_num) // num_circles
            num_dots = max(6, circle_num * 6)  # More dots for larger circles
            
            circle_dots = []
            for i in range(num_dots):
                angle = 2 * np.pi * i / num_dots
                x = self.center_x + radius * np.cos(angle)
                y = self.center_y + radius * np.sin(angle)
                circle_dots.append((x, y))
                
                # Draw dot
                draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                           fill=colors['dots'])
            
            # Connect to center
            for dot in circle_dots:
                self._draw_curved_line(draw, (self.center_x, self.center_y), dot, 
                                     colors['lines'], 2)
            
            # Connect adjacent dots in circle
            for i in range(len(circle_dots)):
                start = circle_dots[i]
                end = circle_dots[(i + 1) % len(circle_dots)]
                self._draw_curved_line(draw, start, end, colors['lines'], 1)
        
        return image
    
    def _create_custom_spiral(self, image, draw, user_input):
        """Create customizable spiral pattern."""
        turns = user_input.get('turns', 3)
        colors = user_input.get('colors', {'dots': 'black', 'lines': 'blue'})
        dot_spacing = user_input.get('dot_spacing', 20)
        
        # Generate spiral points
        spiral_points = []
        max_radius = min(self.width, self.height) // 3
        
        for t in np.linspace(0, turns * 2 * np.pi, turns * 50):
            radius = (t / (turns * 2 * np.pi)) * max_radius
            x = self.center_x + radius * np.cos(t)
            y = self.center_y + radius * np.sin(t)
            
            if 0 <= x < self.width and 0 <= y < self.height:
                spiral_points.append((x, y))
        
        # Place dots along spiral
        for i in range(0, len(spiral_points), dot_spacing):
            x, y = spiral_points[i]
            draw.ellipse([x-3, y-3, x+3, y+3], fill=colors['dots'])
        
        # Draw spiral curve
        for i in range(len(spiral_points) - 1):
            draw.line([spiral_points[i], spiral_points[i + 1]], 
                     fill=colors['lines'], width=2)
        
        return image
    
    def _create_custom_geometric(self, image, draw, grid_size, spacing, colors, dot_size, line_width):
        """Create customizable geometric pattern."""
        # Triangular grid
        dots = []
        start_x = self.center_x - (grid_size * spacing) // 2
        start_y = self.center_y - (grid_size * spacing) // 2
        
        for i in range(grid_size):
            offset = (i % 2) * spacing // 2
            for j in range(grid_size):
                x = start_x + j * spacing + offset
                y = start_y + i * spacing * 0.866  # sqrt(3)/2 for triangular
                dots.append((x, y))
                draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                           fill=colors['dots'])
        
        # Create geometric connections
        for i, dot1 in enumerate(dots):
            for j, dot2 in enumerate(dots[i+1:], i+1):
                distance = np.sqrt((dot1[0] - dot2[0])**2 + (dot1[1] - dot2[1])**2)
                
                # Connect dots at specific distances for geometric patterns
                if spacing * 0.9 <= distance <= spacing * 1.1:  # Immediate neighbors
                    self._draw_curved_line(draw, dot1, dot2, colors['lines'], line_width)
                elif spacing * 1.6 <= distance <= spacing * 1.9:  # Secondary connections
                    self._draw_curved_line(draw, dot1, dot2, colors['lines'], max(1, line_width-1))
        
        return image
    
    def _draw_curved_line(self, draw, start, end, color, width):
        """Draw a smooth curved line between two points."""
        x1, y1 = start
        x2, y2 = end
        
        # Calculate control point for curve
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        
        # Add curvature offset
        length = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        if length > 0:
            offset = min(20, length * 0.2)
            # Perpendicular direction for curve
            perpendicular_x = -(y2 - y1) / length
            perpendicular_y = (x2 - x1) / length
            
            ctrl_x = mid_x + offset * perpendicular_x
            ctrl_y = mid_y + offset * perpendicular_y
            
            # Draw quadratic Bézier curve
            points = []
            for t in np.linspace(0, 1, 30):
                bx = (1-t)**2 * x1 + 2*(1-t)*t * ctrl_x + t**2 * x2
                by = (1-t)**2 * y1 + 2*(1-t)*t * ctrl_y + t**2 * y2
                points.append((bx, by))
            
            # Draw curve as connected line segments
            for i in range(len(points) - 1):
                draw.line([points[i], points[i+1]], fill=color, width=width)
        else:
            # Fallback to straight line
            draw.line([start, end], fill=color, width=width)
    
    def _apply_symmetry(self, image: Image.Image, symmetry_type: str) -> Image.Image:
        """Apply symmetry transformations."""
        if symmetry_type == 'horizontal':
            # Mirror horizontally
            left_half = image.crop((0, 0, self.width // 2, self.height))
            right_half = left_half.transpose(Image.FLIP_LEFT_RIGHT)
            
            result = Image.new('RGB', (self.width, self.height), 'white')
            result.paste(left_half, (0, 0))
            result.paste(right_half, (self.width // 2, 0))
            return result
            
        elif symmetry_type == 'vertical':
            # Mirror vertically
            top_half = image.crop((0, 0, self.width, self.height // 2))
            bottom_half = top_half.transpose(Image.FLIP_TOP_BOTTOM)
            
            result = Image.new('RGB', (self.width, self.height), 'white')
            result.paste(top_half, (0, 0))
            result.paste(bottom_half, (0, self.height // 2))
            return result
            
        elif symmetry_type == 'rotational_4':
            # 4-fold rotational symmetry
            quarter = image.crop((0, 0, self.width // 2, self.height // 2))
            
            result = Image.new('RGB', (self.width, self.height), 'white')
            
            # Place 4 rotated copies
            result.paste(quarter, (0, 0))
            result.paste(quarter.transpose(Image.FLIP_LEFT_RIGHT), (self.width // 2, 0))
            result.paste(quarter.transpose(Image.FLIP_TOP_BOTTOM), (0, self.height // 2))
            result.paste(quarter.transpose(Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_TOP_BOTTOM), 
                        (self.width // 2, self.height // 2))
            return result
        
        return image


class InteractiveKolamInterface:
    """Interactive interface for user input and pattern management."""
    
    def __init__(self):
        self.analyzer = ImprovedKolamAnalyzer()
        self.generator = ImprovedKolamGenerator()
    
    def get_user_preferences(self) -> Dict:
        """Get user input for custom Kolam generation."""
        print("\n" + "="*50)
        print("🎨 KOLAM PATTERN CUSTOMIZATION")
        print("="*50)
        
        # Pattern type selection
        pattern_types = ['simple_square', 'flower_petals', 'mandala', 'geometric', 'spiral']
        print("Available pattern types:")
        for i, pattern in enumerate(pattern_types):
            print(f"  {i+1}. {pattern.replace('_', ' ').title()}")
        
        while True:
            try:
                choice = int(input("\nSelect pattern type (1-5): ")) - 1
                if 0 <= choice < len(pattern_types):
                    pattern_type = pattern_types[choice]
                    break
                else:
                    print("Please enter a number between 1 and 5")
            except ValueError:
                print("Please enter a valid number")
        
        # Get customization options
        preferences = {'pattern_type': pattern_type}
        
        # Grid size
        try:
            grid_size = int(input("Grid size (3-15, default 7): ") or "7")
            preferences['grid_size'] = max(3, min(15, grid_size))
        except ValueError:
            preferences['grid_size'] = 7
        
        # Spacing
        try:
            spacing = int(input("Dot spacing in pixels (30-100, default 60): ") or "60")
            preferences['spacing'] = max(30, min(100, spacing))
        except ValueError:
            preferences['spacing'] = 60
        
        # Colors
        dot_color = input("Dot color (black/red/blue, default black): ").lower() or "black"
        line_color = input("Line color (black/red/blue, default blue): ").lower() or "blue"
        
        preferences['colors'] = {
            'dots': dot_color if dot_color in ['black', 'red', 'blue'] else 'black',
            'lines': line_color if line_color in ['black', 'red', 'blue'] else 'blue'
        }
        
        # Line width
        try:
            line_width = int(input("Line width (1-5, default 2): ") or "2")
            preferences['line_width'] = max(1, min(5, line_width))
        except ValueError:
            preferences['line_width'] = 2
        
        # Symmetry
        symmetry_options = ['none', 'horizontal', 'vertical', 'rotational_4']
        print("\nSymmetry options:")
        for i, sym in enumerate(symmetry_options):
            print(f"  {i+1}. {sym.replace('_', ' ').title()}")
        
        try:
            sym_choice = int(input("Select symmetry (1-4, default 1): ") or "1") - 1
            if 0 <= sym_choice < len(symmetry_options):
                preferences['symmetry'] = None if symmetry_options[sym_choice] == 'none' else symmetry_options[sym_choice]
            else:
                preferences['symmetry'] = None
        except ValueError:
            preferences['symmetry'] = None
        
        return preferences
    
    def interactive_session(self):
        """Run interactive Kolam creation and analysis session."""
        print("🕉️  WELCOME TO INTERACTIVE KOLAM CREATOR & ANALYZER")
        print("="*60)
        
        while True:
            print("\nWhat would you like to do?")
            print("1. 📊 Analyze an existing Kolam image")
            print("2. 🎨 Generate a custom Kolam pattern") 
            print("3. 📁 View generated patterns")
            print("4. 🚪 Exit")
            
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == '1':
                self._handle_analysis()
            elif choice == '2':
                self._handle_generation()
            elif choice == '3':
                self._show_generated_patterns()
            elif choice == '4':
                print("👋 Thank you for using Kolam Creator!")
                break
            else:
                print("❌ Invalid choice. Please try again.")
    
    def _handle_analysis(self):
        """Handle image analysis workflow."""
        image_path = input("📁 Enter path to Kolam image: ").strip()
        
        if not os.path.exists(image_path):
            print(f"❌ File not found: {image_path}")
            return
        
        try:
            # Analyze the image
            analysis = self.analyzer.analyze_image(image_path)
            
            if 'error' in analysis:
                print(f"❌ Analysis failed: {analysis['error']}")
                return
            
            # Display results
            print(f"\n🔍 ANALYSIS RESULTS for {os.path.basename(image_path)}")
            print("-" * 50)
            print(f"🏷️  Pattern Type: {analysis['pattern_type'].replace('_', ' ').title()}")
            print(f"🎯 Confidence: {analysis['confidence']:.2f}")
            print(f"📍 Dots Detected: {analysis['dots_detected']}")
            print(f"📏 Grid Spacing: {analysis['grid_spacing']:.1f} pixels")
            print(f"🔄 Symmetries: {', '.join(analysis['symmetries'])}")
            
            # Cultural information
            cultural = analysis['cultural_info']
            print(f"\n🏛️  CULTURAL CONTEXT:")
            print(f"   Traditional Name: {cultural['traditional_name']}")
            print(f"   Region: {cultural['region']}")
            print(f"   Meaning: {cultural['meaning']}")
            print(f"   Difficulty: {cultural['difficulty']}")
            
            # Recommendations
            if analysis['recommendations']:
                print(f"\n💡 RECOMMENDATIONS:")
                for rec in analysis['recommendations']:
                    print(f"   {rec}")
            
            # Ask if user wants to generate similar pattern
            generate_similar = input("\n🎨 Generate similar pattern? (y/n): ").lower()
            if generate_similar == 'y':
                self._generate_similar_pattern(analysis)
                
        except Exception as e:
            print(f"❌ Error during analysis: {str(e)}")
    
    def _handle_generation(self):
        """Handle pattern generation workflow."""
        preferences = self.get_user_preferences()
        
        try:
            # Generate pattern
            kolam_image = self.generator.generate_custom_kolam(preferences)
            
            # Save with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"custom_kolam_{timestamp}.png"
            kolam_image.save(filename)
            
            print(f"\n✅ Custom Kolam generated and saved as: {filename}")
            
            # Display pattern info
            print(f"\n📋 PATTERN DETAILS:")
            print(f"   Type: {preferences['pattern_type'].replace('_', ' ').title()}")
            print(f"   Grid Size: {preferences['grid_size']}x{preferences['grid_size']}")
            print(f"   Spacing: {preferences['spacing']} pixels")
            print(f"   Colors: Dots={preferences['colors']['dots']}, Lines={preferences['colors']['lines']}")
            if preferences['symmetry']:
                print(f"   Symmetry: {preferences['symmetry'].replace('_', ' ').title()}")
            
            # Ask if user wants to view it
            view_pattern = input("\n👁️  View the generated pattern? (y/n): ").lower()
            if view_pattern == 'y':
                self._display_pattern(kolam_image, filename)
                
        except Exception as e:
            print(f"❌ Error during generation: {str(e)}")
    
    def _generate_similar_pattern(self, analysis):
        """Generate a pattern similar to analyzed one."""
        # Extract parameters from analysis
        pattern_type = analysis['pattern_type']
        grid_size = max(5, min(10, analysis['dots_detected'] // 5))
        spacing = max(40, min(80, int(analysis['grid_spacing'])))
        
        # Create preferences based on analysis
        preferences = {
            'pattern_type': pattern_type,
            'grid_size': grid_size,
            'spacing': spacing,
            'colors': {'dots': 'black', 'lines': 'blue'},
            'line_width': 2,
            'dot_size': 4,
            'symmetry': 'rotational_4' if 'rotational' in analysis['symmetries'] else None
        }
        
        # Generate similar pattern
        try:
            similar_kolam = self.generator.generate_custom_kolam(preferences)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"similar_kolam_{timestamp}.png"
            similar_kolam.save(filename)
            
            print(f"✅ Similar pattern generated: {filename}")
            
            view_pattern = input("👁️  View the generated pattern? (y/n): ").lower()
            if view_pattern == 'y':
                self._display_pattern(similar_kolam, filename)
                
        except Exception as e:
            print(f"❌ Error generating similar pattern: {str(e)}")
    
    def _display_pattern(self, image, filename):
        """Display generated pattern using matplotlib."""
        try:
            plt.figure(figsize=(10, 10))
            plt.imshow(image)
            plt.title(f"Generated Kolam: {filename}", fontsize=16)
            plt.axis('off')
            plt.tight_layout()
            plt.show()
        except Exception as e:
            print(f"❌ Could not display image: {str(e)}")
    
    def _show_generated_patterns(self):
        """Show list of previously generated patterns."""
        pattern_files = [f for f in os.listdir('.') if f.startswith('custom_kolam_') or f.startswith('similar_kolam_')]
        
        if not pattern_files:
            print("📭 No generated patterns found.")
            return
        
        print(f"\n📂 GENERATED PATTERNS ({len(pattern_files)} found):")
        print("-" * 50)
        
        for i, filename in enumerate(pattern_files, 1):
            file_size = os.path.getsize(filename)
            print(f"  {i}. {filename} ({file_size//1024}KB)")
        
        try:
            view_choice = input("\n👁️  Enter number to view pattern (or press Enter to skip): ").strip()
            if view_choice:
                idx = int(view_choice) - 1
                if 0 <= idx < len(pattern_files):
                    selected_file = pattern_files[idx]
                    image = Image.open(selected_file)
                    self._display_pattern(image, selected_file)
        except (ValueError, IndexError):
            print("❌ Invalid selection")
        except Exception as e:
            print(f"❌ Error loading image: {str(e)}")


def run_quick_demo():
    """Quick demonstration of capabilities."""
    print("🚀 QUICK DEMO: Improved Kolam System")
    print("="*50)
    
    generator = ImprovedKolamGenerator(600, 600)
    
    # Demo 1: Generate different patterns with user-like customization
    demo_configs = [
        {
            'pattern_type': 'simple_square',
            'grid_size': 5,
            'spacing': 80,
            'colors': {'dots': 'black', 'lines': 'red'},
            'line_width': 3,
            'symmetry': 'rotational_4'
        },
        {
            'pattern_type': 'flower_petals', 
            'grid_size': 4,
            'spacing': 100,
            'colors': {'dots': 'red', 'lines': 'blue'},
            'line_width': 2,
            'dot_size': 6
        },
        {
            'pattern_type': 'mandala',
            'num_circles': 4,
            'colors': {'dots': 'blue', 'lines': 'black'},
            'dot_size': 5
        }
    ]
    
    print("Generating demo patterns...")
    for i, config in enumerate(demo_configs, 1):
        try:
            pattern = generator.generate_custom_kolam(config)
            filename = f"demo_improved_{config['pattern_type']}.png"
            pattern.save(filename)
            print(f"✅ Demo {i}: {filename}")
        except Exception as e:
            print(f"❌ Demo {i} failed: {e}")
    
    # Demo 2: Analysis of generated patterns
    analyzer = ImprovedKolamAnalyzer()
    
    print("\nAnalyzing generated patterns...")
    for i, config in enumerate(demo_configs, 1):
        filename = f"demo_improved_{config['pattern_type']}.png"
        if os.path.exists(filename):
            try:
                analysis = analyzer.analyze_image(filename)
                if 'error' not in analysis:
                    print(f"📊 {filename}: {analysis['pattern_type']} (confidence: {analysis['confidence']:.2f})")
                else:
                    print(f"❌ {filename}: {analysis['error']}")
            except Exception as e:
                print(f"❌ Analysis failed for {filename}: {e}")
    
    print("\n🎉 Demo completed! Check the generated images.")


def main():
    """Main function - choose between interactive mode and demo."""
    print("🕉️  IMPROVED KOLAM SYSTEM")
    print("="*40)
    print("Enhanced with:")
    print("✅ Better pattern recognition (no ML needed)")
    print("✅ User-customizable generation")
    print("✅ Cultural context information")
    print("✅ Interactive interface")
    print("="*40)
    
    mode = input("\nChoose mode:\n1. 🎮 Interactive Mode\n2. 🚀 Quick Demo\n\nEnter choice (1 or 2): ").strip()
    
    if mode == '1':
        interface = InteractiveKolamInterface()
        interface.interactive_session()
    else:
        run_quick_demo()


if __name__ == "__main__":
    main()

"""
Authentic Kolam System - Traditional Pattern Recognition & Generation
====================================================================

This system creates realistic Kolam patterns based on traditional Tamil designs
and provides accurate recognition of uploaded Kolam images.

Key improvements:
1. Authentic pattern generation following traditional rules
2. Better image recognition with enhanced dot detection
3. Traditional Kolam types: Sikku, Pulli, Neli, Kambi, etc.
4. Proper curve connection algorithms
5. Cultural accuracy and educational content

Based on traditional Kolam design principles from Tamil Nadu.
"""

import numpy as np
import matplotlib.pyplot as plt
import cv2
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import math
import os
from typing import List, Tuple, Dict, Optional
from datetime import datetime
import json


class TraditionalKolamDatabase:
    """Database of traditional Kolam patterns and their rules."""
    
    def __init__(self):
        self.patterns = self._load_traditional_patterns()
        self.connection_rules = self._load_connection_rules()
        self.dot_arrangements = self._load_dot_arrangements()
    
    def _load_traditional_patterns(self) -> Dict:
        """Load traditional Kolam pattern definitions."""
        return {
            'pulli_kolam': {
                'name': 'Pulli Kolam (Dot Kolam)',
                'description': 'Basic dot patterns with simple connections',
                'grid_types': ['square', 'rectangular'],
                'dot_spacing': [40, 80],
                'curve_style': 'simple_loops',
                'symmetry': ['4-fold', '2-fold'],
                'difficulty': 'beginner',
                'occasions': 'daily_practice'
            },
            'sikku_kolam': {
                'name': 'Sikku Kolam (Intricate)',
                'description': 'Complex interwoven patterns',
                'grid_types': ['square', 'triangular'],
                'dot_spacing': [30, 60],
                'curve_style': 'interlaced_loops',
                'symmetry': ['8-fold', '4-fold'],
                'difficulty': 'advanced',
                'occasions': 'festivals'
            },
            'neli_kolam': {
                'name': 'Neli Kolam (Free-form)',
                'description': 'Patterns without dots, flowing lines',
                'grid_types': ['free_form'],
                'dot_spacing': [0, 0],  # No dots
                'curve_style': 'flowing_curves',
                'symmetry': ['radial', '4-fold'],
                'difficulty': 'intermediate',
                'occasions': 'special_events'
            },
            'kambi_kolam': {
                'name': 'Kambi Kolam (Line Kolam)',
                'description': 'Geometric line patterns',
                'grid_types': ['triangular', 'hexagonal'],
                'dot_spacing': [35, 70],
                'curve_style': 'geometric_lines',
                'symmetry': ['6-fold', '3-fold'],
                'difficulty': 'intermediate',
                'occasions': 'temple_festivals'
            },
            'mandala_kolam': {
                'name': 'Mandala Kolam',
                'description': 'Circular concentric patterns',
                'grid_types': ['circular'],
                'dot_spacing': [25, 50],
                'curve_style': 'concentric_circles',
                'symmetry': ['radial_infinite'],
                'difficulty': 'advanced',
                'occasions': 'spiritual_ceremonies'
            }
        }
    
    def _load_connection_rules(self) -> Dict:
        """Rules for connecting dots in traditional patterns."""
        return {
            'simple_loops': {
                'rule': 'Connect adjacent dots with curved loops',
                'curve_function': self._simple_loop_curve,
                'avoid_crossing': True,
                'loop_direction': 'clockwise'
            },
            'interlaced_loops': {
                'rule': 'Create interwoven patterns that cross over/under',
                'curve_function': self._interlaced_curve,
                'avoid_crossing': False,
                'loop_direction': 'alternating'
            },
            'flowing_curves': {
                'rule': 'Smooth flowing curves without dots',
                'curve_function': self._flowing_curve,
                'avoid_crossing': True,
                'loop_direction': 'natural_flow'
            },
            'geometric_lines': {
                'rule': 'Straight lines forming geometric shapes',
                'curve_function': self._geometric_line,
                'avoid_crossing': True,
                'loop_direction': 'angular'
            },
            'concentric_circles': {
                'rule': 'Circular patterns radiating from center',
                'curve_function': self._concentric_curve,
                'avoid_crossing': True,
                'loop_direction': 'radial'
            }
        }
    
    def _load_dot_arrangements(self) -> Dict:
        """Standard dot grid arrangements."""
        return {
            'square': lambda size, spacing: self._square_grid(size, spacing),
            'rectangular': lambda size, spacing: self._rectangular_grid(size, spacing),
            'triangular': lambda size, spacing: self._triangular_grid(size, spacing),
            'hexagonal': lambda size, spacing: self._hexagonal_grid(size, spacing),
            'circular': lambda size, spacing: self._circular_grid(size, spacing),
            'free_form': lambda size, spacing: []  # No dots for free-form
        }
    
    def _square_grid(self, size: int, spacing: int) -> List[Tuple[int, int]]:
        """Generate square dot grid."""
        dots = []
        center_x, center_y = 400, 400  # Canvas center
        start_x = center_x - (size - 1) * spacing // 2
        start_y = center_y - (size - 1) * spacing // 2
        
        for i in range(size):
            for j in range(size):
                x = start_x + j * spacing
                y = start_y + i * spacing
                dots.append((x, y))
        return dots
    
    def _triangular_grid(self, size: int, spacing: int) -> List[Tuple[int, int]]:
        """Generate triangular dot grid."""
        dots = []
        center_x, center_y = 400, 400
        height = spacing * 0.866  # sqrt(3)/2 for equilateral triangles
        
        start_x = center_x - (size - 1) * spacing // 2
        start_y = center_y - (size - 1) * height // 2
        
        for i in range(size):
            offset = (i % 2) * spacing // 2
            for j in range(size - i // 2):  # Triangular shape
                x = start_x + j * spacing + offset
                y = start_y + i * height
                dots.append((int(x), int(y)))
        return dots
    
    def _circular_grid(self, size: int, spacing: int) -> List[Tuple[int, int]]:
        """Generate circular dot arrangement."""
        dots = []
        center_x, center_y = 400, 400
        
        # Center dot
        dots.append((center_x, center_y))
        
        # Concentric circles
        for ring in range(1, size):
            radius = ring * spacing
            num_dots = max(6, ring * 6)  # More dots for larger rings
            
            for i in range(num_dots):
                angle = 2 * math.pi * i / num_dots
                x = center_x + radius * math.cos(angle)
                y = center_y + radius * math.sin(angle)
                dots.append((int(x), int(y)))
        
        return dots
    
    def _rectangular_grid(self, size: int, spacing: int) -> List[Tuple[int, int]]:
        """Generate rectangular dot grid."""
        return self._square_grid(size, spacing)  # Use square for simplicity
    
    def _hexagonal_grid(self, size: int, spacing: int) -> List[Tuple[int, int]]:
        """Generate hexagonal dot grid."""
        dots = []
        center_x, center_y = 400, 400
        
        # Create hexagonal pattern
        for q in range(-size, size + 1):
            for r in range(max(-size, -q - size), min(size, -q + size) + 1):
                x = center_x + spacing * (3/2 * q)
                y = center_y + spacing * (math.sqrt(3)/2 * q + math.sqrt(3) * r)
                dots.append((int(x), int(y)))
        
        return dots
    
    # Curve generation functions
    def _simple_loop_curve(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Generate simple loop curve between two points."""
        x1, y1 = start
        x2, y2 = end
        
        # Create a curved path
        points = []
        distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        
        if distance < 10:  # Too close, return straight line
            return [start, end]
        
        # Control points for smooth curve
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        
        # Add curve offset perpendicular to line
        perpendicular_x = -(y2 - y1) / distance
        perpendicular_y = (x2 - x1) / distance
        offset = min(30, distance * 0.3)
        
        ctrl_x = mid_x + offset * perpendicular_x
        ctrl_y = mid_y + offset * perpendicular_y
        
        # Generate Bezier curve points
        for t in np.linspace(0, 1, 20):
            # Quadratic Bezier curve
            bx = (1-t)**2 * x1 + 2*(1-t)*t * ctrl_x + t**2 * x2
            by = (1-t)**2 * y1 + 2*(1-t)*t * ctrl_y + t**2 * y2
            points.append((int(bx), int(by)))
        
        return points
    
    def _interlaced_curve(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Generate interlaced curve pattern."""
        # More complex curve with loops
        x1, y1 = start
        x2, y2 = end
        points = []
        
        # Create S-curve pattern
        for t in np.linspace(0, 1, 30):
            # Add sinusoidal component for interlacing effect
            base_x = x1 + t * (x2 - x1)
            base_y = y1 + t * (y2 - y1)
            
            # Add wave component
            wave_amplitude = 15
            wave_x = base_x + wave_amplitude * math.sin(4 * math.pi * t)
            wave_y = base_y + wave_amplitude * math.cos(4 * math.pi * t)
            
            points.append((int(wave_x), int(wave_y)))
        
        return points
    
    def _flowing_curve(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Generate smooth flowing curve."""
        return self._simple_loop_curve(start, end)  # Similar to simple but smoother
    
    def _geometric_line(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Generate geometric straight line."""
        return [start, end]  # Straight line for geometric patterns
    
    def _concentric_curve(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Generate concentric circular curve."""
        center_x, center_y = 400, 400
        x1, y1 = start
        
        # Create arc around center
        radius = math.sqrt((x1 - center_x)**2 + (y1 - center_y)**2)
        start_angle = math.atan2(y1 - center_y, x1 - center_x)
        
        points = []
        for i in range(20):
            angle = start_angle + i * math.pi / 10  # Quarter circle
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((int(x), int(y)))
        
        return points


class ImprovedKolamAnalyzer:
    """Enhanced analyzer with better image recognition capabilities."""
    
    def __init__(self):
        self.db = TraditionalKolamDatabase()
        self.min_dot_area = 8
        self.max_dot_area = 300
        self.dot_circularity_threshold = 0.3
    
    def analyze_image(self, image_path: str) -> Dict:
        """Analyze uploaded Kolam image with improved recognition."""
        print(f"🔍 Analyzing Kolam image: {os.path.basename(image_path)}")
        
        try:
            # Load and preprocess image
            image = cv2.imread(image_path)
            if image is None:
                return {"error": "Could not load image", "pattern_type": "unknown"}
            
            # Convert to different color spaces for analysis
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            
            # Enhance image quality
            enhanced_gray = self._enhance_image(gray)
            
            # Extract comprehensive features
            features = self._extract_comprehensive_features(enhanced_gray, hsv)
            
            # Classify pattern using traditional knowledge
            pattern_type = self._classify_traditional_pattern(features)
            
            # Generate detailed analysis
            analysis = {
                "pattern_type": pattern_type,
                "confidence": features['confidence'],
                "traditional_info": self.db.patterns.get(pattern_type, {}),
                "dots_detected": len(features['dots']),
                "grid_type": features['grid_type'],
                "symmetry_detected": features['symmetries'],
                "curve_style": features['curve_style'],
                "complexity_level": features['complexity'],
                "recommendations": self._get_authentic_recommendations(pattern_type, features),
                "cultural_significance": self._get_cultural_significance(pattern_type)
            }
            
            print(f"✅ Identified: {self.db.patterns.get(pattern_type, {}).get('name', pattern_type)} (confidence: {features['confidence']:.2f})")
            return analysis
            
        except Exception as e:
            print(f"❌ Analysis error: {str(e)}")
            return {"error": f"Analysis failed: {str(e)}", "pattern_type": "unknown"}
    
    def _enhance_image(self, gray_image: np.ndarray) -> np.ndarray:
        """Enhance image quality for better recognition."""
        # Remove noise
        denoised = cv2.medianBlur(gray_image, 5)
        
        # Enhance contrast
        enhanced = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)).apply(denoised)
        
        # Sharpen image
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(enhanced, -1, kernel)
        
        return sharpened
    
    def _extract_comprehensive_features(self, gray: np.ndarray, hsv: np.ndarray) -> Dict:
        """Extract comprehensive features from the image."""
        features = {}
        
        # 1. Improved dot detection
        features['dots'] = self._detect_dots_advanced(gray)
        
        # 2. Grid analysis
        features['grid_type'] = self._analyze_grid_structure(features['dots'])
        
        # 3. Curve analysis
        features['curve_style'] = self._analyze_curve_patterns(gray)
        
        # 4. Symmetry detection
        features['symmetries'] = self._detect_symmetry_advanced(gray)
        
        # 5. Color analysis
        features['colors'] = self._analyze_colors(hsv)
        
        # 6. Complexity assessment
        features['complexity'] = self._assess_complexity(gray, features['dots'])
        
        # 7. Pattern geometry
        features['geometry'] = self._analyze_geometry(features['dots'])
        
        # 8. Calculate confidence
        features['confidence'] = self._calculate_advanced_confidence(features)
        
        return features
    
    def _detect_dots_advanced(self, gray: np.ndarray) -> List[Tuple[int, int]]:
        """Advanced dot detection using multiple methods."""
        dots = []
        
        # Method 1: Adaptive threshold + contour analysis
        binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                     cv2.THRESH_BINARY_INV, 11, 2)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if self.min_dot_area <= area <= self.max_dot_area:
                # Check if contour is circular enough to be a dot
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    circularity = 4 * math.pi * area / (perimeter * perimeter)
                    
                    if circularity > self.dot_circularity_threshold:
                        # Get centroid
                        M = cv2.moments(contour)
                        if M["m00"] != 0:
                            cx = int(M["m10"] / M["m00"])
                            cy = int(M["m01"] / M["m00"])
                            dots.append((cx, cy))
        
        # Method 2: HoughCircles for backup
        if len(dots) < 3:
            circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1, minDist=20,
                                     param1=50, param2=30, minRadius=3, maxRadius=30)
            
            if circles is not None:
                circles = np.round(circles[0, :]).astype("int")
                for (x, y, r) in circles:
                    dots.append((x, y))
        
        # Remove duplicate dots
        dots = self._remove_duplicate_dots(dots, min_distance=15)
        
        return dots
    
    def _remove_duplicate_dots(self, dots: List[Tuple[int, int]], min_distance: int) -> List[Tuple[int, int]]:
        """Remove duplicate dots that are too close to each other."""
        if len(dots) <= 1:
            return dots
        
        unique_dots = []
        for dot in dots:
            is_duplicate = False
            for existing_dot in unique_dots:
                distance = math.sqrt((dot[0] - existing_dot[0])**2 + (dot[1] - existing_dot[1])**2)
                if distance < min_distance:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_dots.append(dot)
        
        return unique_dots
    
    def _analyze_grid_structure(self, dots: List[Tuple[int, int]]) -> str:
        """Analyze the grid structure of detected dots."""
        if len(dots) < 4:
            return 'insufficient_dots'
        
        # Calculate distances between all dots
        distances = []
        for i, dot1 in enumerate(dots):
            for j, dot2 in enumerate(dots[i+1:], i+1):
                distance = math.sqrt((dot1[0] - dot2[0])**2 + (dot1[1] - dot2[1])**2)
                distances.append(distance)
        
        if not distances:
            return 'no_pattern'
        
        # Analyze distance distribution
        distances = np.array(distances)
        hist, bins = np.histogram(distances, bins=20)
        
        # Find peaks in distance histogram
        peaks = []
        for i in range(1, len(hist)-1):
            if hist[i] > hist[i-1] and hist[i] > hist[i+1] and hist[i] > np.max(hist) * 0.2:
                peaks.append(bins[i])
        
        # Classify grid type based on distance patterns
        if len(peaks) >= 2:
            ratio = peaks[1] / peaks[0] if peaks[0] > 0 else 1
            if 1.4 < ratio < 1.5:  # sqrt(2)
                return 'square'
            elif 1.7 < ratio < 1.8:  # sqrt(3)
                return 'triangular'
            elif 1.9 < ratio < 2.1:  # 2.0
                return 'rectangular'
            else:
                return 'irregular'
        
        # Check for circular arrangement
        if self._is_circular_arrangement(dots):
            return 'circular'
        
        return 'free_form'
    
    def _is_circular_arrangement(self, dots: List[Tuple[int, int]]) -> bool:
        """Check if dots are arranged in circular pattern."""
        if len(dots) < 5:
            return False
        
        # Find center point
        center_x = np.mean([dot[0] for dot in dots])
        center_y = np.mean([dot[1] for dot in dots])
        
        # Calculate distances from center
        distances = [math.sqrt((dot[0] - center_x)**2 + (dot[1] - center_y)**2) 
                    for dot in dots]
        
        # Check if distances form concentric circles
        distance_hist, bins = np.histogram(distances, bins=min(10, len(distances)))
        significant_rings = np.sum(distance_hist > len(distances) * 0.15)
        
        return significant_rings >= 2
    
    def _analyze_curve_patterns(self, gray: np.ndarray) -> str:
        """Analyze the style of curves in the pattern."""
        # Edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return 'no_curves'
        
        # Analyze contour properties
        total_length = 0
        total_area = 0
        curvature_sum = 0
        
        for contour in contours:
            if len(contour) > 10:  # Significant contour
                length = cv2.arcLength(contour, False)
                area = cv2.contourArea(contour)
                
                total_length += length
                total_area += area
                
                # Estimate curvature
                if length > 0:
                    curvature = area / (length ** 2) if length > 0 else 0
                    curvature_sum += curvature
        
        # Classify curve style
        if total_length < 100:
            return 'minimal_curves'
        elif curvature_sum / len(contours) > 0.01:
            return 'flowing_curves'
        elif total_area / total_length > 2:
            return 'interlaced_loops'
        else:
            return 'simple_loops'
    
    def _detect_symmetry_advanced(self, gray: np.ndarray) -> List[str]:
        """Advanced symmetry detection."""
        symmetries = []
        h, w = gray.shape
        
        # Test different symmetries with better thresholds
        symmetry_tests = {
            'horizontal': cv2.flip(gray, 0),
            'vertical': cv2.flip(gray, 1),
            'diagonal': cv2.transpose(gray),
            'rotational_90': cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE),
            'rotational_180': cv2.rotate(gray, cv2.ROTATE_180)
        }
        
        for symmetry_type, transformed in symmetry_tests.items():
            if transformed.shape == gray.shape:
                # Use structural similarity instead of simple difference
                diff = cv2.absdiff(gray, transformed)
                similarity = 1 - (np.mean(diff) / 255)
                
                if similarity > 0.7:  # 70% similarity threshold
                    symmetries.append(symmetry_type)
        
        return symmetries
    
    def _analyze_colors(self, hsv: np.ndarray) -> Dict:
        """Analyze color distribution in the image."""
        # Extract color information
        colors = {
            'dominant_hue': np.median(hsv[:,:,0]),
            'saturation_level': np.mean(hsv[:,:,1]),
            'brightness_level': np.mean(hsv[:,:,2]),
            'color_variety': len(np.unique(hsv[:,:,0])) / (hsv.shape[0] * hsv.shape[1])
        }
        
        # Classify color scheme
        if colors['saturation_level'] < 50:
            colors['scheme'] = 'monochrome'
        elif colors['color_variety'] < 0.1:
            colors['scheme'] = 'simple'
        else:
            colors['scheme'] = 'colorful'
        
        return colors
    
    def _assess_complexity(self, gray: np.ndarray, dots: List[Tuple[int, int]]) -> str:
        """Assess the complexity level of the pattern."""
        # Calculate complexity metrics
        edge_density = np.sum(cv2.Canny(gray, 50, 150) > 0) / (gray.shape[0] * gray.shape[1])
        dot_density = len(dots) / (gray.shape[0] * gray.shape[1]) * 10000
        
        # Classify complexity
        if edge_density < 0.02 and dot_density < 0.5:
            return 'simple'
        elif edge_density < 0.08 and dot_density < 2.0:
            return 'intermediate'
        else:
            return 'complex'
    
    def _analyze_geometry(self, dots: List[Tuple[int, int]]) -> Dict:
        """Analyze geometric properties."""
        if len(dots) < 3:
            return {'angles': [], 'regularity': 0}
        
        # Calculate angles between dots
        angles = []
        for i in range(len(dots)):
            for j in range(i+1, len(dots)):
                for k in range(j+1, len(dots)):
                    # Calculate angle at point j
                    v1 = (dots[i][0] - dots[j][0], dots[i][1] - dots[j][1])
                    v2 = (dots[k][0] - dots[j][0], dots[k][1] - dots[j][1])
                    
                    dot_product = v1[0]*v2[0] + v1[1]*v2[1]
                    mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
                    mag2 = math.sqrt(v2[0]**2 + v2[1]**2)
                    
                    if mag1 > 0 and mag2 > 0:
                        cos_angle = dot_product / (mag1 * mag2)
                        cos_angle = max(-1, min(1, cos_angle))  # Clamp to valid range
                        angle = math.degrees(math.acos(cos_angle))
                        angles.append(angle)
        
        # Calculate regularity (how consistent the angles are)
        if angles:
            regularity = 1 - (np.std(angles) / 180)  # Normalized standard deviation
        else:
            regularity = 0
        
        return {'angles': angles, 'regularity': max(0, regularity)}
    
    def _calculate_advanced_confidence(self, features: Dict) -> float:
        """Calculate confidence based on multiple factors."""
        confidence = 0.5  # Base confidence
        
        # Dot detection quality
        if len(features['dots']) >= 5:
            confidence += 0.15
        elif len(features['dots']) >= 3:
            confidence += 0.1
        
        # Grid structure quality
        if features['grid_type'] not in ['insufficient_dots', 'no_pattern']:
            confidence += 0.15
        
        # Symmetry detection
        if features['symmetries']:
            confidence += 0.1
        
        # Geometry regularity
        if features['geometry']['regularity'] > 0.5:
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _classify_traditional_pattern(self, features: Dict) -> str:
        """Classify pattern using traditional Kolam knowledge."""
        scores = {}
        
        for pattern_name, pattern_info in self.db.patterns.items():
            score = 0
            
            # Grid type matching
            if features['grid_type'] in pattern_info['grid_types']:
                score += 30
            
            # Curve style matching
            if features['curve_style'] == pattern_info['curve_style']:
                score += 25
            
            # Symmetry matching
            for symmetry in features['symmetries']:
                if any(sym in symmetry for sym in pattern_info['symmetry']):
                    score += 15
            
            # Complexity matching
            complexity_map = {'simple': 'beginner', 'intermediate': 'intermediate', 'complex': 'advanced'}
            if complexity_map.get(features['complexity']) == pattern_info['difficulty']:
                score += 20
            
            # Dot count consistency (for patterns that use dots)
            expected_dot_range = pattern_info['dot_spacing']
            if expected_dot_range[0] == 0:  # No dots expected
                if len(features['dots']) < 5:
                    score += 10
            else:  # Dots expected
                if len(features['dots']) >= 5:
                    score += 10
            
            scores[pattern_name] = score
        
        # Return the pattern with highest score
        if scores:
            best_pattern = max(scores.keys(), key=lambda k: scores[k])
            return best_pattern
        
        return 'pulli_kolam'  # Default fallback
    
    def _get_authentic_recommendations(self, pattern_type: str, features: Dict) -> List[str]:
        """Get authentic recommendations based on traditional knowledge."""
        recommendations = []
        
        pattern_info = self.db.patterns.get(pattern_type, {})
        
        if features['confidence'] < 0.7:
            recommendations.append("📸 For better analysis, use a clear image with good lighting")
        
        if len(features['dots']) < 5 and pattern_info.get('dot_spacing', [0, 0])[0] > 0:
            recommendations.append("📍 Traditional Kolam patterns typically use more dots for better structure")
        
        if not features['symmetries']:
            recommendations.append("🔄 Traditional Kolam patterns usually have symmetrical elements")
        
        # Pattern-specific recommendations
        if pattern_type == 'pulli_kolam':
            recommendations.append("💡 Try connecting dots with smooth curves without lifting your hand")
        elif pattern_type == 'sikku_kolam':
            recommendations.append("🌟 Create interwoven patterns where lines pass over and under each other")
        elif pattern_type == 'neli_kolam':
            recommendations.append("🌊 Focus on flowing, continuous lines without using dots")
        elif pattern_type == 'mandala_kolam':
            recommendations.append("🎯 Start from the center and work outward in concentric circles")
        
        return recommendations
    
    def _get_cultural_significance(self, pattern_type: str) -> Dict:
        """Get cultural significance of the pattern."""
        cultural_info = {
            'pulli_kolam': {
                'significance': 'Daily spiritual practice, represents order in chaos',
                'time_of_day': 'Early morning before sunrise',
                'materials': 'Rice flour, turmeric powder',
                'regional_variations': 'Tamil Nadu, Karnataka (as Rangoli)',
                'spiritual_meaning': 'Invites prosperity and good fortune'
            },
            'sikku_kolam': {
                'significance': 'Festival celebrations, demonstrates artistic skill',
                'time_of_day': 'Special occasions and festivals',
                'materials': 'Colored powders, flower petals',
                'regional_variations': 'Elaborate versions in Mylapore, Chennai',
                'spiritual_meaning': 'Complex patterns represent lifes interconnectedness'
            },
            'neli_kolam': {
                'significance': 'Free-form artistic expression',
                'time_of_day': 'Evening cultural events',
                'materials': 'Chalk, colored powders',
                'regional_variations': 'Modern urban adaptations',
                'spiritual_meaning': 'Creative freedom within traditional bounds'
            },
            'kambi_kolam': {
                'significance': 'Temple festivals, geometric perfection',
                'time_of_day': 'Religious ceremonies',
                'materials': 'White rice flour, sacred ash',
                'regional_variations': 'South Indian temples',
                'spiritual_meaning': 'Mathematical harmony reflects cosmic order'
            },
            'mandala_kolam': {
                'significance': 'Meditation and spiritual practice',
                'time_of_day': 'Prayer times, meditation sessions',
                'materials': 'Colored sand, flower petals',
                'regional_variations': 'Buddhist and Hindu influences',
                'spiritual_meaning': 'Circular patterns represent unity and completion'
            }
        }
        
        return cultural_info.get(pattern_type, {
            'significance': 'Traditional South Indian art form',
            'time_of_day': 'Morning practice',
            'materials': 'Rice flour, turmeric',
            'regional_variations': 'Various South Indian states',
            'spiritual_meaning': 'Sacred geometric patterns'
        })


class AuthenticKolamGenerator:
    """Generate authentic traditional Kolam patterns."""
    
    def __init__(self, width: int = 800, height: int = 800):
        self.width = width
        self.height = height
        self.center_x = width // 2
        self.center_y = height // 2
        self.db = TraditionalKolamDatabase()
    
    def generate_authentic_kolam(self, pattern_type: str, customization: Dict = None) -> Image.Image:
        """Generate authentic Kolam pattern based on traditional rules."""
        print(f"🎨 Generating authentic {pattern_type}...")
        
        if customization is None:
            customization = {}
        
        pattern_info = self.db.patterns.get(pattern_type, self.db.patterns['pulli_kolam'])
        
        # Create high-quality canvas
        image = Image.new('RGB', (self.width, self.height), 'white')
        draw = ImageDraw.Draw(image)
        
        # Get pattern parameters
        size = customization.get('grid_size', 7)
        spacing = customization.get('spacing', 60)
        colors = customization.get('colors', {'dots': '#2E7D32', 'lines': '#D32F2F'})  # Traditional colors
        
        # Generate pattern based on type
        if pattern_type == 'pulli_kolam':
            image = self._create_pulli_kolam(draw, size, spacing, colors)
        elif pattern_type == 'sikku_kolam':
            image = self._create_sikku_kolam(draw, size, spacing, colors)
        elif pattern_type == 'neli_kolam':
            image = self._create_neli_kolam(draw, size, spacing, colors)
        elif pattern_type == 'kambi_kolam':
            image = self._create_kambi_kolam(draw, size, spacing, colors)
        elif pattern_type == 'mandala_kolam':
            image = self._create_mandala_kolam(draw, size, spacing, colors)
        else:
            image = self._create_pulli_kolam(draw, size, spacing, colors)
        
        print(f"✅ Generated authentic {pattern_info['name']}!")
        return image
    
    def _create_pulli_kolam(self, draw: ImageDraw, size: int, spacing: int, colors: Dict) -> Image.Image:
        """Create authentic Pulli Kolam (dot pattern)."""
        # Generate square grid of dots
        dots = self.db.dot_arrangements['square'](size, spacing)
        
        # Draw dots with traditional style
        dot_size = max(3, spacing // 15)
        for x, y in dots:
            draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                        fill=colors['dots'], outline=colors['dots'])
        
        # Connect dots with traditional curved patterns
        self._connect_dots_traditional(draw, dots, size, spacing, colors['lines'])
        
        # Return the image object directly
        return draw._image
    
    def _connect_dots_traditional(self, draw: ImageDraw, dots: List[Tuple[int, int]], 
                                size: int, spacing: int, color: str):
        """Connect dots using traditional Kolam rules."""
        # Traditional rule: connect dots in a continuous path without lifting
        grid = {}
        for i, (x, y) in enumerate(dots):
            row = i // size
            col = i % size
            grid[(row, col)] = (x, y)
        
        # Create continuous loops around each 2x2 square of dots
        for row in range(size - 1):
            for col in range(size - 1):
                # Get the 4 dots forming a square
                if all((r, c) in grid for r, c in [(row, col), (row, col+1), 
                                                  (row+1, col), (row+1, col+1)]):
                    
                    top_left = grid[(row, col)]
                    top_right = grid[(row, col+1)]
                    bottom_left = grid[(row+1, col)]
                    bottom_right = grid[(row+1, col+1)]
                    
                    # Create loop around these 4 dots
                    self._draw_traditional_loop(draw, [top_left, top_right, 
                                               bottom_right, bottom_left], color)
    
    def _draw_traditional_loop(self, draw: ImageDraw, dots: List[Tuple[int, int]], color: str):
        """Draw traditional loop around dots."""
        if len(dots) < 3:
            return
        
        # Create smooth curves connecting the dots
        loop_points = []
        offset = 25  # Distance from dots
        
        for i in range(len(dots)):
            x1, y1 = dots[i]
            x2, y2 = dots[(i + 1) % len(dots)]
            
            # Calculate curve points
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            
            # Create outward bulge
            center_x = sum(dot[0] for dot in dots) / len(dots)
            center_y = sum(dot[1] for dot in dots) / len(dots)
            
            # Vector from center to midpoint
            dx = mid_x - center_x
            dy = mid_y - center_y
            length = math.sqrt(dx*dx + dy*dy)
            
            if length > 0:
                # Normalize and scale
                dx = (dx / length) * offset
                dy = (dy / length) * offset
                
                curve_x = mid_x + dx
                curve_y = mid_y + dy
                
                loop_points.extend(self._bezier_curve((x1, y1), (curve_x, curve_y), (x2, y2)))
        
        # Draw the complete loop
        if len(loop_points) > 1:
            for i in range(len(loop_points) - 1):
                draw.line([loop_points[i], loop_points[i + 1]], fill=color, width=3)
            # Close the loop
            draw.line([loop_points[-1], loop_points[0]], fill=color, width=3)
    
    def _bezier_curve(self, p0: Tuple[int, int], p1: Tuple[int, int], 
                     p2: Tuple[int, int], num_points: int = 10) -> List[Tuple[int, int]]:
        """Generate quadratic Bezier curve points."""
        points = []
        for i in range(num_points + 1):
            t = i / num_points
            x = (1-t)**2 * p0[0] + 2*(1-t)*t * p1[0] + t**2 * p2[0]
            y = (1-t)**2 * p0[1] + 2*(1-t)*t * p1[1] + t**2 * p2[1]
            points.append((int(x), int(y)))
        return points
    
    def _create_sikku_kolam(self, draw: ImageDraw, size: int, spacing: int, colors: Dict) -> Image.Image:
        """Create authentic Sikku Kolam (intricate pattern)."""
        # Use triangular grid for more complex patterns
        dots = self.db.dot_arrangements['triangular'](size, spacing)
        
        # Draw dots
        dot_size = max(4, spacing // 12)
        for x, y in dots:
            draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                        fill=colors['dots'], outline=colors['dots'])
        
        # Create complex interlacing patterns
        self._create_interlacing_pattern(draw, dots, colors['lines'])
        
        # Return the image object directly
        return draw._image
    
    def _create_interlacing_pattern(self, draw: ImageDraw, dots: List[Tuple[int, int]], color: str):
        """Create interlacing patterns typical of Sikku Kolam."""
        # Create multiple overlapping loops
        for i in range(0, len(dots), 3):
            if i + 2 < len(dots):
                # Create triangular loops
                triangle = dots[i:i+3]
                self._draw_interlaced_triangle(draw, triangle, color)
        
        # Add connecting curves between triangles
        for i in range(len(dots)):
            for j in range(i + 3, min(i + 6, len(dots))):
                self._draw_interlaced_connection(draw, dots[i], dots[j], color)
    
    def _draw_interlaced_triangle(self, draw: ImageDraw, triangle: List[Tuple[int, int]], color: str):
        """Draw interlaced triangular pattern."""
        if len(triangle) != 3:
            return
        
        # Create curved triangle with traditional interlacing
        for i in range(3):
            start = triangle[i]
            end = triangle[(i + 1) % 3]
            
            # Create S-curve for interlacing effect
            curve_points = self._s_curve(start, end)
            
            for j in range(len(curve_points) - 1):
                draw.line([curve_points[j], curve_points[j + 1]], fill=color, width=2)
    
    def _s_curve(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Create S-shaped curve for interlacing effect."""
        x1, y1 = start
        x2, y2 = end
        
        points = []
        for i in range(20):
            t = i / 19
            
            # Base line
            base_x = x1 + t * (x2 - x1)
            base_y = y1 + t * (y2 - y1)
            
            # Add S-curve offset
            offset = 10 * math.sin(2 * math.pi * t)
            
            # Perpendicular direction
            length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            if length > 0:
                perp_x = -(y2 - y1) / length
                perp_y = (x2 - x1) / length
                
                curve_x = base_x + offset * perp_x
                curve_y = base_y + offset * perp_y
                
                points.append((int(curve_x), int(curve_y)))
        
        return points
    
    def _draw_interlaced_connection(self, draw: ImageDraw, start: Tuple[int, int], 
                                  end: Tuple[int, int], color: str):
        """Draw interlaced connection between distant points."""
        # Create wavy line to simulate interlacing
        curve_points = self._wavy_curve(start, end)
        
        for i in range(len(curve_points) - 1):
            draw.line([curve_points[i], curve_points[i + 1]], fill=color, width=1)
    
    def _wavy_curve(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Create wavy curve between two points."""
        x1, y1 = start
        x2, y2 = end
        
        points = []
        for i in range(15):
            t = i / 14
            
            # Base line
            base_x = x1 + t * (x2 - x1)
            base_y = y1 + t * (y2 - y1)
            
            # Add wave
            wave_amplitude = 8
            wave = wave_amplitude * math.sin(4 * math.pi * t)
            
            # Perpendicular direction for wave
            length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            if length > 0:
                perp_x = -(y2 - y1) / length
                perp_y = (x2 - x1) / length
                
                wave_x = base_x + wave * perp_x
                wave_y = base_y + wave * perp_y
                
                points.append((int(wave_x), int(wave_y)))
        
        return points
    
    def _create_neli_kolam(self, draw: ImageDraw, size: int, spacing: int, colors: Dict) -> Image.Image:
        """Create authentic Neli Kolam (free-form pattern)."""
        # No dots for Neli Kolam - pure flowing lines
        
        # Create flowing patterns from center outward
        center_x, center_y = self.center_x, self.center_y
        
        # Create multiple flowing curves
        num_curves = max(6, size)
        
        for i in range(num_curves):
            angle = 2 * math.pi * i / num_curves
            
            # Create flowing curve from center
            self._draw_flowing_curve(draw, center_x, center_y, angle, 
                                   size * spacing // 2, colors['lines'])
        
        # Add interconnecting flows
        for i in range(num_curves):
            for j in range(i + 2, min(i + 4, num_curves)):
                self._connect_flowing_curves(draw, i, j, num_curves, 
                                           center_x, center_y, size * spacing // 3, colors['lines'])
        
        # Return the image object directly
        return draw._image
    
    def _draw_flowing_curve(self, draw: ImageDraw, center_x: int, center_y: int, 
                           angle: float, radius: int, color: str):
        """Draw flowing curve for Neli Kolam."""
        points = []
        
        # Create spiral-like flowing curve
        for i in range(30):
            t = i / 29
            
            # Spiral outward
            current_radius = radius * (0.3 + 0.7 * t)
            current_angle = angle + t * math.pi
            
            # Add flowing variation
            flow_offset = 20 * math.sin(3 * t * math.pi)
            
            x = center_x + current_radius * math.cos(current_angle) + flow_offset * math.cos(current_angle + math.pi/2)
            y = center_y + current_radius * math.sin(current_angle) + flow_offset * math.sin(current_angle + math.pi/2)
            
            points.append((int(x), int(y)))
        
        # Draw the flowing curve
        for i in range(len(points) - 1):
            draw.line([points[i], points[i + 1]], fill=color, width=3)
    
    def _connect_flowing_curves(self, draw: ImageDraw, curve1_idx: int, curve2_idx: int, 
                               total_curves: int, center_x: int, center_y: int, 
                               radius: int, color: str):
        """Connect flowing curves with smooth transitions."""
        angle1 = 2 * math.pi * curve1_idx / total_curves
        angle2 = 2 * math.pi * curve2_idx / total_curves
        
        # Connection points on the curves
        x1 = center_x + radius * 0.7 * math.cos(angle1)
        y1 = center_y + radius * 0.7 * math.sin(angle1)
        
        x2 = center_x + radius * 0.7 * math.cos(angle2)
        y2 = center_y + radius * 0.7 * math.sin(angle2)
        
        # Create smooth connecting curve
        connection_points = self._smooth_connection((int(x1), int(y1)), (int(x2), int(y2)))
        
        for i in range(len(connection_points) - 1):
            draw.line([connection_points[i], connection_points[i + 1]], fill=color, width=2)
    
    def _smooth_connection(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Create smooth connection curve."""
        x1, y1 = start
        x2, y2 = end
        
        # Control point for smooth curve
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        
        # Offset control point for curvature
        offset = 30
        ctrl_x = mid_x + offset
        ctrl_y = mid_y + offset
        
        return self._bezier_curve(start, (int(ctrl_x), int(ctrl_y)), end, 15)
    
    def _create_kambi_kolam(self, draw: ImageDraw, size: int, spacing: int, colors: Dict) -> Image.Image:
        """Create authentic Kambi Kolam (geometric line pattern)."""
        # Use hexagonal grid for geometric patterns
        dots = self.db.dot_arrangements['hexagonal'](size, spacing // 2)
        
        # Draw dots
        dot_size = max(2, spacing // 20)
        for x, y in dots:
            draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                        fill=colors['dots'], outline=colors['dots'])
        
        # Create geometric line patterns
        self._create_geometric_lines(draw, dots, colors['lines'])
        
        # Return the image object directly
        return draw._image
    
    def _create_geometric_lines(self, draw: ImageDraw, dots: List[Tuple[int, int]], color: str):
        """Create geometric line patterns for Kambi Kolam."""
        # Create triangular and hexagonal patterns
        for i, dot in enumerate(dots):
            # Connect each dot to nearby dots forming geometric shapes
            for j, other_dot in enumerate(dots[i+1:], i+1):
                distance = math.sqrt((dot[0] - other_dot[0])**2 + (dot[1] - other_dot[1])**2)
                
                # Connect dots at specific distances for geometric patterns
                if 40 <= distance <= 80:  # Immediate neighbors
                    draw.line([dot, other_dot], fill=color, width=2)
                elif 80 <= distance <= 120:  # Secondary connections
                    draw.line([dot, other_dot], fill=color, width=1)
    
    def _create_mandala_kolam(self, draw: ImageDraw, size: int, spacing: int, colors: Dict) -> Image.Image:
        """Create authentic Mandala Kolam (circular pattern)."""
        # Use circular dot arrangement
        dots = self.db.dot_arrangements['circular'](size, spacing)
        
        # Draw dots
        dot_size = max(3, spacing // 15)
        for x, y in dots:
            draw.ellipse([x-dot_size, y-dot_size, x+dot_size, y+dot_size], 
                        fill=colors['dots'], outline=colors['dots'])
        
        # Create mandala patterns
        self._create_mandala_patterns(draw, dots, size, spacing, colors['lines'])
        
        # Return the image object directly
        return draw._image
    
    def _create_mandala_patterns(self, draw: ImageDraw, dots: List[Tuple[int, int]], 
                                size: int, spacing: int, color: str):
        """Create mandala patterns with concentric circles and radial lines."""
        center_x, center_y = self.center_x, self.center_y
        
        # Draw concentric circles
        for ring in range(1, size):
            radius = ring * spacing
            
            # Draw circle outline
            points = []
            for i in range(36):  # 36 points for smooth circle
                angle = 2 * math.pi * i / 36
                x = center_x + radius * math.cos(angle)
                y = center_y + radius * math.sin(angle)
                points.append((int(x), int(y)))
            
            # Connect points to form circle
            for i in range(len(points)):
                draw.line([points[i], points[(i + 1) % len(points)]], fill=color, width=1)
        
        # Draw radial lines
        num_radials = max(8, size * 2)
        for i in range(num_radials):
            angle = 2 * math.pi * i / num_radials
            
            # Draw from center to outer edge
            start_x = center_x + spacing * 0.5 * math.cos(angle)
            start_y = center_y + spacing * 0.5 * math.sin(angle)
            
            end_x = center_x + (size - 1) * spacing * math.cos(angle)
            end_y = center_y + (size - 1) * spacing * math.sin(angle)
            
            draw.line([(int(start_x), int(start_y)), (int(end_x), int(end_y))], 
                     fill=color, width=1)
        
        # Add decorative patterns between rings
        for ring in range(1, size - 1):
            radius = ring * spacing + spacing // 2
            num_decorations = max(6, ring * 6)
            
            for i in range(num_decorations):
                angle = 2 * math.pi * i / num_decorations
                x = center_x + radius * math.cos(angle)
                y = center_y + radius * math.sin(angle)
                
                # Draw small decorative petals
                self._draw_mandala_petal(draw, int(x), int(y), angle, spacing // 4, color)
    
    def _draw_mandala_petal(self, draw: ImageDraw, center_x: int, center_y: int, 
                           angle: float, size: int, color: str):
        """Draw decorative petal for mandala pattern."""
        # Create petal shape
        points = []
        
        for i in range(8):
            t = i / 7
            petal_angle = angle + (t - 0.5) * math.pi / 3  # 60-degree spread
            petal_radius = size * (1 - 2 * abs(t - 0.5))  # Petal shape
            
            x = center_x + petal_radius * math.cos(petal_angle)
            y = center_y + petal_radius * math.sin(petal_angle)
            points.append((int(x), int(y)))
        
        # Draw petal outline
        for i in range(len(points) - 1):
            draw.line([points[i], points[i + 1]], fill=color, width=1)


# Interactive interface with improved functionality
class EnhancedKolamInterface:
    """Enhanced interface for authentic Kolam creation and analysis."""
    
    def __init__(self):
        self.analyzer = ImprovedKolamAnalyzer()
        self.generator = AuthenticKolamGenerator()
        self.db = TraditionalKolamDatabase()
    
    def interactive_session(self):
        """Run enhanced interactive session."""
        print("🕉️ AUTHENTIC KOLAM CREATOR & ANALYZER")
        print("="*60)
        print("✨ Now with realistic traditional patterns!")
        print("✨ Enhanced image recognition!")
        print("✨ Cultural authenticity!")
        print("="*60)
        
        while True:
            print("\nWhat would you like to do?")
            print("1. 📊 Analyze an existing Kolam image")
            print("2. 🎨 Generate authentic traditional Kolam")
            print("3. 📚 Learn about Kolam types")
            print("4. 🖼️ View generated patterns")
            print("5. 🚪 Exit")
            
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == '1':
                self._handle_enhanced_analysis()
            elif choice == '2':
                self._handle_authentic_generation()
            elif choice == '3':
                self._show_kolam_education()
            elif choice == '4':
                self._show_pattern_gallery()
            elif choice == '5':
                print("🙏 Thank you for exploring traditional Kolam art!")
                break
            else:
                print("❌ Invalid choice. Please try again.")
    
    def _handle_enhanced_analysis(self):
        """Handle enhanced image analysis."""
        image_path = input("📁 Enter path to Kolam image: ").strip().strip('"')
        
        if not os.path.exists(image_path):
            print(f"❌ File not found: {image_path}")
            return
        
        try:
            analysis = self.analyzer.analyze_image(image_path)
            
            if 'error' in analysis:
                print(f"❌ Analysis failed: {analysis['error']}")
                return
            
            self._display_detailed_analysis(analysis, os.path.basename(image_path))
            
            # Offer to generate similar pattern
            if input("\n🎨 Generate similar authentic pattern? (y/n): ").lower() == 'y':
                self._generate_from_analysis(analysis)
                
        except Exception as e:
            print(f"❌ Analysis error: {str(e)}")
    
    def _display_detailed_analysis(self, analysis: Dict, filename: str):
        """Display comprehensive analysis results."""
        print(f"\n🔍 DETAILED ANALYSIS: {filename}")
        print("="*60)
        
        # Pattern identification
        traditional_info = analysis.get('traditional_info', {})
        print(f"🏷️  Pattern Type: {traditional_info.get('name', 'Unknown Pattern')}")
        print(f"🎯 Confidence: {analysis['confidence']:.2f}")
        print(f"📊 Complexity: {analysis['complexity_level'].title()}")
        print(f"📍 Dots Detected: {analysis['dots_detected']}")
        
        # Grid and structure
        print(f"\n🔧 STRUCTURAL ANALYSIS:")
        print(f"   Grid Type: {analysis['grid_type'].replace('_', ' ').title()}")
        print(f"   Curve Style: {analysis['curve_style'].replace('_', ' ').title()}")
        print(f"   Symmetries: {', '.join(analysis['symmetry_detected'])}")
        
        # Traditional information
        if traditional_info:
            print(f"\n📜 TRADITIONAL INFORMATION:")
            print(f"   Description: {traditional_info.get('description', 'Traditional pattern')}")
            print(f"   Difficulty: {traditional_info.get('difficulty', 'Unknown').title()}")
            print(f"   Occasions: {traditional_info.get('occasions', 'Various').replace('_', ' ').title()}")
        
        # Cultural significance
        cultural = analysis.get('cultural_significance', {})
        if cultural:
            print(f"\n🏛️ CULTURAL SIGNIFICANCE:")
            print(f"   Significance: {cultural.get('significance', 'Traditional art')}")
            print(f"   Best Time: {cultural.get('time_of_day', 'Morning')}")
            print(f"   Materials: {cultural.get('materials', 'Rice flour')}")
            print(f"   Spiritual Meaning: {cultural.get('spiritual_meaning', 'Sacred pattern')}")
        
        # Recommendations
        if analysis.get('recommendations'):
            print(f"\n💡 RECOMMENDATIONS:")
            for rec in analysis['recommendations']:
                print(f"   {rec}")
    
    def _handle_authentic_generation(self):
        """Handle authentic pattern generation."""
        print(f"\n🎨 AUTHENTIC KOLAM GENERATION")
        print("="*50)
        
        # Show available patterns
        print("Available traditional patterns:")
        patterns = list(self.db.patterns.keys())
        for i, pattern_key in enumerate(patterns):
            pattern_info = self.db.patterns[pattern_key]
            print(f"  {i+1}. {pattern_info['name']} - {pattern_info['description']}")
        
        # Get user choice
        while True:
            try:
                choice = int(input(f"\nSelect pattern (1-{len(patterns)}): ")) - 1
                if 0 <= choice < len(patterns):
                    pattern_type = patterns[choice]
                    break
                else:
                    print(f"Please enter a number between 1 and {len(patterns)}")
            except ValueError:
                print("Please enter a valid number")
        
        # Get customization options
        customization = self._get_pattern_customization(pattern_type)
        
        try:
            # Generate authentic pattern
            kolam_image = self.generator.generate_authentic_kolam(pattern_type, customization)
            
            # Save with descriptive name
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pattern_name = pattern_type.replace('_', '-')
            filename = f"authentic_{pattern_name}_{timestamp}.png"
            kolam_image.save(filename)
            
            print(f"\n✅ Authentic Kolam generated: {filename}")
            
            # Display pattern information
            pattern_info = self.db.patterns[pattern_type]
            print(f"\n📋 PATTERN DETAILS:")
            print(f"   Name: {pattern_info['name']}")
            print(f"   Type: {pattern_type.replace('_', ' ').title()}")
            print(f"   Difficulty: {pattern_info['difficulty'].title()}")
            print(f"   Traditional Use: {pattern_info['occasions'].replace('_', ' ').title()}")
            
            # Ask to view
            if input("\n👁️ View the generated pattern? (y/n): ").lower() == 'y':
                self._display_pattern_image(kolam_image, filename)
                
        except Exception as e:
            print(f"❌ Generation failed: {str(e)}")
    
    def _get_pattern_customization(self, pattern_type: str) -> Dict:
        """Get customization options for pattern generation."""
        customization = {}
        pattern_info = self.db.patterns[pattern_type]
        
        # Grid size
        try:
            if pattern_info['dot_spacing'][0] > 0:  # Pattern uses dots
                grid_size = int(input("Grid size (5-12, default 7): ") or "7")
                customization['grid_size'] = max(5, min(12, grid_size))
            else:
                grid_size = int(input("Pattern size (4-10, default 6): ") or "6")
                customization['grid_size'] = max(4, min(10, grid_size))
        except ValueError:
            customization['grid_size'] = 7 if pattern_info['dot_spacing'][0] > 0 else 6
        
        # Spacing
        default_spacing = (pattern_info['dot_spacing'][0] + pattern_info['dot_spacing'][1]) // 2
        if default_spacing == 0:
            default_spacing = 50
        
        try:
            spacing = int(input(f"Spacing (30-100, default {default_spacing}): ") or str(default_spacing))
            customization['spacing'] = max(30, min(100, spacing))
        except ValueError:
            customization['spacing'] = default_spacing
        
        # Colors (traditional options)
        print("\nTraditional color schemes:")
        print("  1. Traditional (Green dots, Red lines)")
        print("  2. Festival (Orange dots, Purple lines)")
        print("  3. Temple (Yellow dots, Brown lines)")
        print("  4. Modern (Blue dots, Teal lines)")
        
        try:
            color_choice = int(input("Select colors (1-4, default 1): ") or "1")
            color_schemes = {
                1: {'dots': '#2E7D32', 'lines': '#D32F2F'},  # Traditional green/red
                2: {'dots': '#FF8F00', 'lines': '#7B1FA2'},  # Festival orange/purple
                3: {'dots': '#F57C00', 'lines': '#5D4037'},  # Temple yellow/brown
                4: {'dots': '#1976D2', 'lines': '#00796B'}   # Modern blue/teal
            }
            customization['colors'] = color_schemes.get(color_choice, color_schemes[1])
        except ValueError:
            customization['colors'] = {'dots': '#2E7D32', 'lines': '#D32F2F'}
        
        return customization
    
    def _generate_from_analysis(self, analysis: Dict):
        """Generate pattern based on analysis results."""
        pattern_type = analysis['pattern_type']
        
        # Extract parameters from analysis
        customization = {
            'grid_size': max(5, min(10, analysis['dots_detected'] // 4 + 3)),
            'spacing': 60,  # Default spacing
            'colors': {'dots': '#2E7D32', 'lines': '#D32F2F'}
        }
        
        try:
            similar_kolam = self.generator.generate_authentic_kolam(pattern_type, customization)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"similar_{pattern_type}_{timestamp}.png"
            similar_kolam.save(filename)
            
            print(f"✅ Similar pattern generated: {filename}")
            
            if input("👁️ View the generated pattern? (y/n): ").lower() == 'y':
                self._display_pattern_image(similar_kolam, filename)
                
        except Exception as e:
            print(f"❌ Generation failed: {str(e)}")
    
    def _show_kolam_education(self):
        """Show educational information about Kolam types."""
        print(f"\n📚 TRADITIONAL KOLAM EDUCATION")
        print("="*60)
        
        for pattern_key, pattern_info in self.db.patterns.items():
            print(f"\n🎨 {pattern_info['name']}")
            print(f"   Description: {pattern_info['description']}")
            print(f"   Difficulty: {pattern_info['difficulty'].title()}")
            print(f"   Grid Types: {', '.join(pattern_info['grid_types']).replace('_', ' ').title()}")
            print(f"   Curve Style: {pattern_info['curve_style'].replace('_', ' ').title()}")
            print(f"   Occasions: {pattern_info['occasions'].replace('_', ' ').title()}")
            print(f"   Symmetry: {', '.join(pattern_info['symmetry'])}")
        
        print(f"\n💡 CULTURAL NOTES:")
        print("• Kolam is drawn early morning to invite prosperity")
        print("• Patterns are temporary, representing life's impermanence")
        print("• Rice flour feeds ants and birds, showing compassion")
        print("• Each region has unique variations and meanings")
        print("• Advanced patterns can take hours to complete")
    
    def _show_pattern_gallery(self):
        """Show generated pattern gallery."""
        pattern_files = [f for f in os.listdir('.') if f.startswith(('authentic_', 'similar_')) and f.endswith('.png')]
        
        if not pattern_files:
            print("📭 No authentic patterns generated yet.")
            return
        
        print(f"\n🖼️ PATTERN GALLERY ({len(pattern_files)} patterns)")
        print("="*60)
        
        for i, filename in enumerate(pattern_files, 1):
            file_size = os.path.getsize(filename)
            # Extract pattern type from filename
            parts = filename.split('_')
            if len(parts) >= 2:
                pattern_type = parts[1]
                pattern_info = self.db.patterns.get(pattern_type, {})
                pattern_name = pattern_info.get('name', pattern_type.title())
            else:
                pattern_name = "Unknown Pattern"
            
            print(f"  {i}. {pattern_name} - {filename} ({file_size//1024}KB)")
        
        try:
            choice = input(f"\n👁️ Enter number to view (1-{len(pattern_files)}, or Enter to skip): ").strip()
            if choice:
                idx = int(choice) - 1
                if 0 <= idx < len(pattern_files):
                    selected_file = pattern_files[idx]
                    image = Image.open(selected_file)
                    self._display_pattern_image(image, selected_file)
        except (ValueError, IndexError):
            print("❌ Invalid selection")
        except Exception as e:
            print(f"❌ Error loading image: {str(e)}")
    
    def _display_pattern_image(self, image: Image.Image, filename: str):
        """Display pattern image using matplotlib."""
        try:
            plt.figure(figsize=(12, 12))
            plt.imshow(image)
            plt.title(f"Authentic Kolam Pattern: {filename}", fontsize=16, fontweight='bold')
            plt.axis('off')
            plt.tight_layout()
            plt.show()
        except Exception as e:
            print(f"❌ Could not display image: {str(e)}")


def run_authentic_demo():
    """Run demonstration of authentic Kolam system."""
    print("🚀 AUTHENTIC KOLAM DEMO")
    print("="*50)
    
    generator = AuthenticKolamGenerator(600, 600)
    analyzer = ImprovedKolamAnalyzer()
    
    # Generate authentic patterns
    demo_patterns = ['pulli_kolam', 'sikku_kolam', 'mandala_kolam']
    
    print("Generating authentic traditional patterns...")
    
    generated_files = []
    for pattern_type in demo_patterns:
        try:
            customization = {
                'grid_size': 6,
                'spacing': 50,
                'colors': {'dots': '#2E7D32', 'lines': '#D32F2F'}
            }
            
            pattern = generator.generate_authentic_kolam(pattern_type, customization)
            filename = f"demo_authentic_{pattern_type}.png"
            pattern.save(filename)
            generated_files.append(filename)
            
            print(f"✅ Generated: {filename}")
            
        except Exception as e:
            print(f"❌ Failed to generate {pattern_type}: {e}")
    
    # Analyze generated patterns
    print("\nAnalyzing generated authentic patterns...")
    
    for filename in generated_files:
        if os.path.exists(filename):
            try:
                analysis = analyzer.analyze_image(filename)
                if 'error' not in analysis:
                    traditional_info = analysis.get('traditional_info', {})
                    pattern_name = traditional_info.get('name', 'Unknown')
                    print(f"📊 {filename}: Identified as {pattern_name} (confidence: {analysis['confidence']:.2f})")
                else:
                    print(f"❌ {filename}: {analysis['error']}")
            except Exception as e:
                print(f"❌ Analysis failed for {filename}: {e}")
    
    print("\n🎉 Demo completed! Authentic Kolam patterns generated and analyzed.")
    print("📁 Check the generated files to see traditional patterns.")


def main():
    """Main function for authentic Kolam system."""
    print("🕉️ AUTHENTIC KOLAM SYSTEM")
    print("="*50)
    print("🎯 Features:")
    print("✅ Realistic traditional pattern generation")
    print("✅ Enhanced image recognition")
    print("✅ Cultural authenticity and education")
    print("✅ 5 traditional Kolam types")
    print("✅ Improved dot detection and analysis")
    print("="*50)
    
    mode = input("\nChoose mode:\n1. 🎮 Interactive Mode\n2. 🚀 Quick Demo\n\nEnter choice (1 or 2): ").strip()
    
    if mode == '1':
        interface = EnhancedKolamInterface()
        interface.interactive_session()
    else:
        run_authentic_demo()


if __name__ == "__main__":
    main()

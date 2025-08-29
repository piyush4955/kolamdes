"""
Enhanced Kolam Analyzer - Multi-Algorithm Approach
=================================================

This module provides enhanced pattern recognition capabilities with
improved accuracy and confidence scoring for production use.
"""

import numpy as np
import cv2
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt
from scipy.spatial.distance import pdist
from scipy import ndimage
from sklearn.cluster import DBSCAN
from sklearn.ensemble import RandomForestClassifier
import joblib
import json
import time
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict


@dataclass
class AnalysisResult:
    """Structured result from Kolam analysis."""
    dots: List[Tuple[int, int]]
    grid_type: str
    grid_spacing: float
    confidence_score: float
    symmetries: Dict[str, List]
    pattern_classification: str
    cultural_context: str
    processing_time: float
    recommendations: List[str]


class EnhancedDotDetector:
    """Multi-algorithm dot detection with ensemble approach."""
    
    def __init__(self):
        self.algorithms = {
            'hough_circles': self._hough_circles_detection,
            'blob_detection': self._blob_detection,
            'contour_based': self._contour_based_detection
        }
        self.weights = {'hough_circles': 0.5, 'blob_detection': 0.3, 'contour_based': 0.2}
    
    def detect_dots(self, image: np.ndarray, confidence_threshold: float = 0.6) -> Tuple[List[Tuple[int, int]], float]:
        """Detect dots using ensemble of algorithms."""
        all_detections = {}
        
        # Run all detection algorithms
        for name, algorithm in self.algorithms.items():
            try:
                detections = algorithm(image)
                all_detections[name] = detections
            except Exception as e:
                print(f"Algorithm {name} failed: {e}")
                all_detections[name] = []
        
        # Ensemble voting
        final_dots, confidence = self._ensemble_voting(all_detections)
        
        # Filter by confidence threshold
        if confidence < confidence_threshold:
            # Fall back to best individual algorithm
            best_algo = max(all_detections.keys(), key=lambda k: len(all_detections[k]))
            final_dots = all_detections[best_algo]
            confidence = 0.5  # Lower confidence for fallback
        
        return final_dots, confidence
    
    def _hough_circles_detection(self, image: np.ndarray) -> List[Tuple[int, int]]:
        """Original HoughCircles detection."""
        blurred = cv2.GaussianBlur(image, (5, 5), 0)
        
        circles = cv2.HoughCircles(
            blurred, cv2.HOUGH_GRADIENT, dp=1, minDist=20,
            param1=50, param2=30, minRadius=3, maxRadius=20
        )
        
        dots = []
        if circles is not None:
            circles = np.round(circles[0, :]).astype("int")
            for (x, y, r) in circles:
                dots.append((x, y))
        
        return dots
    
    def _blob_detection(self, image: np.ndarray) -> List[Tuple[int, int]]:
        """Blob-based dot detection."""
        # Setup SimpleBlobDetector parameters
        params = cv2.SimpleBlobDetector_Params()
        
        # Filter by Area
        params.filterByArea = True
        params.minArea = 10
        params.maxArea = 500
        
        # Filter by Circularity
        params.filterByCircularity = True
        params.minCircularity = 0.3
        
        # Filter by Convexity
        params.filterByConvexity = True
        params.minConvexity = 0.3
        
        # Create detector
        detector = cv2.SimpleBlobDetector_create(params)
        
        # Detect blobs
        keypoints = detector.detect(image)
        
        dots = [(int(kp.pt[0]), int(kp.pt[1])) for kp in keypoints]
        return dots
    
    def _contour_based_detection(self, image: np.ndarray) -> List[Tuple[int, int]]:
        """Contour-based dot detection."""
        # Apply threshold
        _, binary = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        dots = []
        for contour in contours:
            # Calculate contour properties
            area = cv2.contourArea(contour)
            if 10 < area < 500:  # Filter by area
                # Calculate center
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Check circularity
                    perimeter = cv2.arcLength(contour, True)
                    if perimeter > 0:
                        circularity = 4 * np.pi * area / (perimeter * perimeter)
                        if circularity > 0.3:  # Reasonably circular
                            dots.append((cx, cy))
        
        return dots
    
    def _ensemble_voting(self, detections: Dict[str, List]) -> Tuple[List[Tuple[int, int]], float]:
        """Combine detections from multiple algorithms."""
        all_points = []
        
        # Collect all detection points with weights
        for algo_name, points in detections.items():
            weight = self.weights[algo_name]
            for point in points:
                all_points.append((*point, weight))
        
        if not all_points:
            return [], 0.0
        
        # Convert to numpy array
        points_array = np.array([[p[0], p[1]] for p in all_points])
        weights_array = np.array([p[2] for p in all_points])
        
        # Use DBSCAN clustering to group nearby detections
        clustering = DBSCAN(eps=15, min_samples=1).fit(points_array)
        labels = clustering.labels_
        
        # Combine clustered detections
        final_dots = []
        total_weight = 0
        
        for label in set(labels):
            if label == -1:  # Noise
                continue
            
            # Get points in this cluster
            cluster_mask = labels == label
            cluster_points = points_array[cluster_mask]
            cluster_weights = weights_array[cluster_mask]
            
            # Weighted average position
            total_cluster_weight = np.sum(cluster_weights)
            avg_x = np.sum(cluster_points[:, 0] * cluster_weights) / total_cluster_weight
            avg_y = np.sum(cluster_points[:, 1] * cluster_weights) / total_cluster_weight
            
            final_dots.append((int(avg_x), int(avg_y)))
            total_weight += total_cluster_weight
        
        # Calculate confidence based on agreement between algorithms
        num_algorithms = len([d for d in detections.values() if d])
        if num_algorithms == 0:
            confidence = 0.0
        else:
            # Higher confidence if multiple algorithms agree
            confidence = min(1.0, total_weight / len(final_dots) if final_dots else 0)
        
        return final_dots, confidence


class SmartGridClassifier:
    """Enhanced grid classification with machine learning."""
    
    def __init__(self):
        self.model = self._train_model()
    
    def _train_model(self) -> RandomForestClassifier:
        """Train a simple model for grid classification."""
        # Generate synthetic training data
        X_train = []
        y_train = []
        
        # Square grid samples
        for _ in range(100):
            features = self._generate_square_features()
            X_train.append(features)
            y_train.append('square')
        
        # Triangular grid samples
        for _ in range(100):
            features = self._generate_triangular_features()
            X_train.append(features)
            y_train.append('triangular')
        
        # Irregular samples
        for _ in range(50):
            features = self._generate_irregular_features()
            X_train.append(features)
            y_train.append('irregular')
        
        # Train model
        model = RandomForestClassifier(n_estimators=50, random_state=42)
        model.fit(X_train, y_train)
        
        return model
    
    def _generate_square_features(self) -> List[float]:
        """Generate features for square grid."""
        return [
            90 + np.random.normal(0, 5),  # Primary angle
            90 + np.random.normal(0, 5),  # Secondary angle
            1.0 + np.random.normal(0, 0.1),  # Aspect ratio
            0.8 + np.random.random() * 0.2,  # Regularity score
            4 + np.random.randint(-1, 2)  # Average neighbors
        ]
    
    def _generate_triangular_features(self) -> List[float]:
        """Generate features for triangular grid."""
        return [
            60 + np.random.normal(0, 5),  # Primary angle
            120 + np.random.normal(0, 5),  # Secondary angle
            1.0 + np.random.normal(0, 0.1),  # Aspect ratio
            0.7 + np.random.random() * 0.2,  # Regularity score
            6 + np.random.randint(-1, 2)  # Average neighbors
        ]
    
    def _generate_irregular_features(self) -> List[float]:
        """Generate features for irregular grid."""
        return [
            np.random.uniform(30, 150),  # Primary angle
            np.random.uniform(30, 150),  # Secondary angle
            0.5 + np.random.random() * 1.0,  # Aspect ratio
            0.1 + np.random.random() * 0.5,  # Regularity score
            2 + np.random.randint(0, 4)  # Average neighbors
        ]
    
    def classify_grid(self, dots: List[Tuple[int, int]]) -> Tuple[str, float]:
        """Classify grid type with confidence score."""
        if len(dots) < 4:
            return "insufficient_dots", 0.0
        
        # Extract features
        features = self._extract_features(dots)
        
        # Predict
        prediction = self.model.predict([features])[0]
        probabilities = self.model.predict_proba([features])[0]
        confidence = np.max(probabilities)
        
        return prediction, confidence
    
    def _extract_features(self, dots: List[Tuple[int, int]]) -> List[float]:
        """Extract geometric features from dots."""
        dots_array = np.array(dots)
        
        # Calculate pairwise distances
        distances = pdist(dots_array)
        
        # Calculate angles
        angles = []
        for i, dot1 in enumerate(dots):
            for j, dot2 in enumerate(dots[i+1:], i+1):
                for k, dot3 in enumerate(dots[j+1:], j+1):
                    v1 = np.array(dot2) - np.array(dot1)
                    v2 = np.array(dot3) - np.array(dot1)
                    
                    if np.linalg.norm(v1) > 0 and np.linalg.norm(v2) > 0:
                        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                        cos_angle = np.clip(cos_angle, -1, 1)
                        angle = np.degrees(np.arccos(cos_angle))
                        angles.append(angle)
        
        if not angles:
            return [0, 0, 1, 0, 0]
        
        # Feature extraction
        primary_angle = np.percentile(angles, 50)  # Median angle
        secondary_angle = np.percentile(angles, 75)  # 75th percentile
        
        # Bounding box aspect ratio
        min_x, max_x = np.min(dots_array[:, 0]), np.max(dots_array[:, 0])
        min_y, max_y = np.min(dots_array[:, 1]), np.max(dots_array[:, 1])
        aspect_ratio = (max_x - min_x) / max(1, max_y - min_y)
        
        # Regularity score (coefficient of variation of distances)
        regularity = 1.0 / (1.0 + np.std(distances) / np.mean(distances)) if len(distances) > 0 else 0
        
        # Average number of neighbors (simplified)
        avg_neighbors = min(6, len(dots) - 1)
        
        return [primary_angle, secondary_angle, aspect_ratio, regularity, avg_neighbors]


class AdvancedSymmetryDetector:
    """Enhanced symmetry detection with confidence scoring."""
    
    def detect_symmetries(self, image: np.ndarray) -> Dict[str, any]:
        """Detect symmetries with confidence scores."""
        results = {
            'rotational': [],
            'reflectional': [],
            'confidence_scores': {}
        }
        
        # Test rotational symmetries
        for order in [2, 3, 4, 6, 8]:
            confidence = self._test_rotational_symmetry(image, order)
            results['confidence_scores'][f'rotational_{order}'] = confidence
            
            if confidence > 0.7:  # Higher threshold for better accuracy
                results['rotational'].append(order)
        
        # Test reflectional symmetries
        h_confidence = self._test_horizontal_symmetry(image)
        v_confidence = self._test_vertical_symmetry(image)
        d_confidence = self._test_diagonal_symmetry(image)
        
        results['confidence_scores']['horizontal'] = h_confidence
        results['confidence_scores']['vertical'] = v_confidence
        results['confidence_scores']['diagonal'] = d_confidence
        
        if h_confidence > 0.7:
            results['reflectional'].append('horizontal')
        if v_confidence > 0.7:
            results['reflectional'].append('vertical')
        if d_confidence > 0.7:
            results['reflectional'].append('diagonal')
        
        return results
    
    def _test_rotational_symmetry(self, image: np.ndarray, order: int) -> float:
        """Test rotational symmetry with improved accuracy."""
        angle = 360.0 / order
        
        # Rotate image
        rotated = ndimage.rotate(image, angle, reshape=False, order=1, mode='constant', cval=255)
        
        # Use structural similarity instead of just pixel difference
        # Focus on pattern regions (ignore background)
        mask = image < 200  # Pattern pixels (darker)
        
        if np.sum(mask) < 100:  # Too few pattern pixels
            return 0.0
        
        # Calculate similarity only on pattern regions
        original_pattern = image[mask]
        rotated_pattern = rotated[mask]
        
        # Normalized cross-correlation
        if len(original_pattern) > 0 and len(rotated_pattern) > 0:
            correlation = np.corrcoef(original_pattern.flatten(), rotated_pattern.flatten())[0, 1]
            confidence = max(0.0, correlation)  # Ensure non-negative
        else:
            confidence = 0.0
        
        return confidence
    
    def _test_horizontal_symmetry(self, image: np.ndarray) -> float:
        """Test horizontal mirror symmetry."""
        flipped = np.flipud(image)
        
        # Calculate correlation
        correlation = np.corrcoef(image.flatten(), flipped.flatten())[0, 1]
        return max(0.0, correlation)
    
    def _test_vertical_symmetry(self, image: np.ndarray) -> float:
        """Test vertical mirror symmetry."""
        flipped = np.fliplr(image)
        
        # Calculate correlation
        correlation = np.corrcoef(image.flatten(), flipped.flatten())[0, 1]
        return max(0.0, correlation)
    
    def _test_diagonal_symmetry(self, image: np.ndarray) -> float:
        """Test diagonal mirror symmetry."""
        if image.shape[0] != image.shape[1]:
            # Resize to square for diagonal test
            size = min(image.shape[0], image.shape[1])
            image_square = cv2.resize(image, (size, size))
        else:
            image_square = image
        
        transposed = np.transpose(image_square)
        
        # Calculate correlation
        correlation = np.corrcoef(image_square.flatten(), transposed.flatten())[0, 1]
        return max(0.0, correlation)


class CulturalContextProvider:
    """Provides cultural context and educational information."""
    
    def __init__(self):
        self.cultural_database = self._load_cultural_data()
    
    def _load_cultural_data(self) -> Dict:
        """Load cultural context database."""
        return {
            'square': {
                'name': 'Chaturasra Kolam',
                'region': 'Tamil Nadu, South India',
                'significance': 'Represents stability and balance in life',
                'occasions': 'Daily practice, festivals',
                'difficulty': 'Beginner',
                'traditional_materials': 'Rice flour, chalk powder'
            },
            'triangular': {
                'name': 'Trikonamani Kolam',
                'region': 'Andhra Pradesh, Karnataka',
                'significance': 'Symbolizes the three aspects of existence',
                'occasions': 'Religious ceremonies, special occasions',
                'difficulty': 'Intermediate',
                'traditional_materials': 'Rice flour, turmeric'
            },
            'mandala': {
                'name': 'Mandala Kolam',
                'region': 'Pan-Indian',
                'significance': 'Represents cosmic unity and spiritual journey',
                'occasions': 'Meditation, religious festivals',
                'difficulty': 'Advanced',
                'traditional_materials': 'Colored powders, flowers'
            }
        }
    
    def get_context(self, pattern_type: str) -> Dict:
        """Get cultural context for pattern type."""
        return self.cultural_database.get(pattern_type, {
            'name': 'Traditional Kolam',
            'region': 'South India',
            'significance': 'Sacred geometric pattern',
            'occasions': 'Various occasions',
            'difficulty': 'Unknown',
            'traditional_materials': 'Natural powders'
        })


class EnhancedKolamAnalyzer:
    """Main enhanced analyzer class."""
    
    def __init__(self):
        self.dot_detector = EnhancedDotDetector()
        self.grid_classifier = SmartGridClassifier()
        self.symmetry_detector = AdvancedSymmetryDetector()
        self.cultural_provider = CulturalContextProvider()
    
    def analyze_pattern(self, image_path: str) -> AnalysisResult:
        """Complete enhanced analysis of a Kolam pattern."""
        start_time = time.time()
        
        # Load and preprocess image
        try:
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")
        except Exception as e:
            raise ValueError(f"Error loading image: {str(e)}")
        
        # Detect dots with confidence
        dots, dot_confidence = self.dot_detector.detect_dots(image)
        
        # Classify grid type
        grid_type, grid_confidence = self.grid_classifier.classify_grid(dots)
        
        # Calculate grid spacing
        grid_spacing = self._calculate_grid_spacing(dots)
        
        # Detect symmetries
        symmetries = self.symmetry_detector.detect_symmetries(image)
        
        # Overall confidence score
        confidence_score = (dot_confidence + grid_confidence) / 2
        
        # Get cultural context
        cultural_info = self.cultural_provider.get_context(grid_type)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            dots, grid_type, symmetries, confidence_score
        )
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        return AnalysisResult(
            dots=dots,
            grid_type=grid_type,
            grid_spacing=grid_spacing,
            confidence_score=confidence_score,
            symmetries=symmetries,
            pattern_classification=cultural_info['name'],
            cultural_context=json.dumps(cultural_info),
            processing_time=processing_time,
            recommendations=recommendations
        )
    
    def _calculate_grid_spacing(self, dots: List[Tuple[int, int]]) -> float:
        """Calculate average grid spacing."""
        if len(dots) < 2:
            return 0.0
        
        dots_array = np.array(dots)
        distances = pdist(dots_array)
        
        # Use histogram to find most common distance
        if len(distances) > 0:
            hist, bins = np.histogram(distances, bins=min(20, len(distances)))
            most_common_idx = np.argmax(hist)
            return float(bins[most_common_idx])
        
        return 0.0
    
    def _generate_recommendations(self, dots, grid_type, symmetries, confidence_score) -> List[str]:
        """Generate improvement recommendations."""
        recommendations = []
        
        if confidence_score < 0.7:
            recommendations.append("Consider using higher quality image for better analysis")
        
        if len(dots) < 5:
            recommendations.append("Pattern might be too simple - try analyzing more complex Kolams")
        
        if not symmetries['rotational'] and not symmetries['reflectional']:
            recommendations.append("Try creating patterns with symmetrical elements")
        
        if grid_type == 'irregular':
            recommendations.append("Consider using more regular dot spacing for traditional patterns")
        
        if len(recommendations) == 0:
            recommendations.append("Excellent pattern! Try creating variations with different symmetries")
        
        return recommendations


def main():
    """Test the enhanced analyzer."""
    print("Enhanced Kolam Analyzer Test")
    print("=" * 40)
    
    analyzer = EnhancedKolamAnalyzer()
    
    # Test with existing generated patterns
    test_files = [
        'test_simple_square.png',
        'test_mandala.png',
        'test_flower_petals.png'
    ]
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\nAnalyzing: {test_file}")
            try:
                result = analyzer.analyze_pattern(test_file)
                print(f"Grid Type: {result.grid_type}")
                print(f"Confidence: {result.confidence_score:.2f}")
                print(f"Dots Found: {len(result.dots)}")
                print(f"Processing Time: {result.processing_time:.3f}s")
                print(f"Recommendations: {result.recommendations}")
            except Exception as e:
                print(f"Error: {e}")


if __name__ == "__main__":
    import os
    main()

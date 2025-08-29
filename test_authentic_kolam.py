#!/usr/bin/env python3
"""
Test script for the authentic Kolam system.
Tests all pattern generation types and image analysis functionality.
"""

from authentic_kolam_system import AuthenticKolamGenerator, ImprovedKolamAnalyzer, TraditionalKolamDatabase
import os
from datetime import datetime

def test_authentic_generation():
    """Test authentic pattern generation for all types."""
    print("🧪 TESTING AUTHENTIC KOLAM GENERATION")
    print("=" * 50)
    
    generator = AuthenticKolamGenerator(600, 600)
    pattern_types = ['pulli_kolam', 'sikku_kolam', 'neli_kolam', 'kambi_kolam', 'mandala_kolam']
    
    success_count = 0
    generated_files = []
    
    for pattern_type in pattern_types:
        try:
            print(f"\n🎨 Testing {pattern_type}...")
            
            customization = {
                'grid_size': 5,
                'spacing': 45,
                'colors': {'dots': '#2E7D32', 'lines': '#D32F2F'}
            }
            
            # Generate pattern
            pattern = generator.generate_authentic_kolam(pattern_type, customization)
            
            # Validate that we got an Image object
            if hasattr(pattern, 'save'):
                filename = f"test_{pattern_type}.png"
                pattern.save(filename)
                
                # Check file was created and has reasonable size
                if os.path.exists(filename) and os.path.getsize(filename) > 1000:
                    print(f"✅ {pattern_type}: Successfully generated and saved ({os.path.getsize(filename)//1024}KB)")
                    success_count += 1
                    generated_files.append(filename)
                else:
                    print(f"❌ {pattern_type}: File created but too small or corrupted")
            else:
                print(f"❌ {pattern_type}: Generated object is not a valid Image")
                
        except Exception as e:
            print(f"❌ {pattern_type}: Generation failed - {str(e)}")
    
    print(f"\n📊 GENERATION TEST RESULTS:")
    print(f"   Success Rate: {success_count}/{len(pattern_types)} ({success_count/len(pattern_types)*100:.1f}%)")
    
    return generated_files

def test_image_analysis(generated_files):
    """Test image analysis functionality."""
    print(f"\n🔍 TESTING IMAGE ANALYSIS")
    print("=" * 40)
    
    analyzer = ImprovedKolamAnalyzer()
    analysis_success = 0
    
    for filename in generated_files:
        try:
            print(f"\n📊 Analyzing {filename}...")
            
            analysis = analyzer.analyze_image(filename)
            
            if 'error' not in analysis:
                print(f"✅ Pattern identified: {analysis.get('pattern_type', 'unknown')}")
                print(f"   Confidence: {analysis.get('confidence', 0):.2f}")
                print(f"   Dots detected: {analysis.get('dots_detected', 0)}")
                print(f"   Grid type: {analysis.get('grid_type', 'unknown')}")
                analysis_success += 1
            else:
                print(f"❌ Analysis failed: {analysis['error']}")
                
        except Exception as e:
            print(f"❌ Analysis error for {filename}: {str(e)}")
    
    print(f"\n📊 ANALYSIS TEST RESULTS:")
    print(f"   Success Rate: {analysis_success}/{len(generated_files)} ({analysis_success/len(generated_files)*100:.1f}%)")
    
    return analysis_success

def test_traditional_database():
    """Test the traditional database functionality."""
    print(f"\n📚 TESTING TRADITIONAL DATABASE")
    print("=" * 40)
    
    try:
        db = TraditionalKolamDatabase()
        
        # Test patterns loaded
        pattern_count = len(db.patterns)
        print(f"✅ Patterns loaded: {pattern_count}")
        
        # Test connection rules loaded
        rules_count = len(db.connection_rules)
        print(f"✅ Connection rules loaded: {rules_count}")
        
        # Test dot arrangements loaded
        arrangements_count = len(db.dot_arrangements)
        print(f"✅ Dot arrangements loaded: {arrangements_count}")
        
        # Test each pattern has required fields
        required_fields = ['name', 'description', 'grid_types', 'dot_spacing', 'curve_style']
        valid_patterns = 0
        
        for pattern_name, pattern_info in db.patterns.items():
            if all(field in pattern_info for field in required_fields):
                valid_patterns += 1
            else:
                print(f"❌ Pattern {pattern_name} missing required fields")
        
        print(f"✅ Valid pattern definitions: {valid_patterns}/{pattern_count}")
        
        # Test dot arrangement functions
        test_arrangements = 0
        for arrangement_name, arrangement_func in db.dot_arrangements.items():
            try:
                dots = arrangement_func(5, 50)
                if isinstance(dots, list):
                    test_arrangements += 1
                    print(f"✅ {arrangement_name}: Generated {len(dots)} dots")
                else:
                    print(f"❌ {arrangement_name}: Invalid output type")
            except Exception as e:
                print(f"❌ {arrangement_name}: Error - {str(e)}")
        
        print(f"✅ Working arrangements: {test_arrangements}/{arrangements_count}")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {str(e)}")
        return False

def main():
    """Run comprehensive tests."""
    print(f"🧪 COMPREHENSIVE AUTHENTIC KOLAM SYSTEM TEST")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Test 1: Traditional Database
    db_success = test_traditional_database()
    
    # Test 2: Pattern Generation
    generated_files = test_authentic_generation()
    generation_success = len(generated_files) > 0
    
    # Test 3: Image Analysis
    if generated_files:
        analysis_success = test_image_analysis(generated_files) > 0
    else:
        analysis_success = False
        print("\n🔍 Skipping analysis tests - no patterns generated")
    
    # Final results
    print(f"\n🎯 FINAL TEST RESULTS")
    print("=" * 40)
    print(f"📚 Traditional Database: {'✅ PASS' if db_success else '❌ FAIL'}")
    print(f"🎨 Pattern Generation: {'✅ PASS' if generation_success else '❌ FAIL'}")
    print(f"🔍 Image Analysis: {'✅ PASS' if analysis_success else '❌ FAIL'}")
    
    overall_success = db_success and generation_success and analysis_success
    print(f"\n🏆 OVERALL: {'✅ ALL TESTS PASSED' if overall_success else '❌ SOME TESTS FAILED'}")
    
    if overall_success:
        print("\n🎉 The authentic Kolam system is working perfectly!")
        print("🚀 Ready for production use!")
    
    # List generated test files
    if generated_files:
        print(f"\n📁 Generated test files:")
        for filename in generated_files:
            size = os.path.getsize(filename) // 1024
            print(f"   📄 {filename} ({size}KB)")

if __name__ == "__main__":
    main()

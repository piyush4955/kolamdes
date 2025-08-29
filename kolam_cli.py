"""
Kolam CLI - Command Line Interface for Kolam Analysis and Generation
==================================================================

A user-friendly command-line interface for analyzing existing Kolam patterns
and generating new ones based on mathematical principles.

Usage:
    python kolam_cli.py analyze <image_path>
    python kolam_cli.py generate <pattern_type> [options]
    python kolam_cli.py patterns [list]
    python kolam_cli.py demo
"""

import click
import os
import sys
from PIL import Image
import numpy as np
from kolam import KolamAnalyzer, KolamGenerator, KolamVisualizer


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Kolam Design Analysis and Recreation System
    
    Analyze traditional Kolam patterns and generate new designs based on
    mathematical principles including symmetry, repetition, and spatial reasoning.
    """
    pass


@cli.command()
@click.argument('image_path', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Save analysis results to JSON file')
@click.option('--visualize', '-v', is_flag=True, help='Show visual analysis')
@click.option('--min-distance', '-d', default=20, help='Minimum distance between dots for detection')
def analyze(image_path, output, visualize, min_distance):
    """
    Analyze an existing Kolam pattern image.
    
    Extracts design principles including:
    - Dot grid structure
    - Symmetries (rotational and reflectional)
    - Curve patterns
    - Mathematical relationships
    """
    click.echo(f"Analyzing Kolam pattern: {image_path}")
    
    try:
        analyzer = KolamAnalyzer()
        
        # Perform analysis
        analysis = analyzer.analyze_pattern(image_path)
        
        if "error" in analysis:
            click.echo(f"Error: {analysis['error']}", err=True)
            return
        
        # Display results
        click.echo("\n" + "="*50)
        click.echo("KOLAM ANALYSIS RESULTS")
        click.echo("="*50)
        
        # Dot analysis
        dots = analysis.get('dots', [])
        click.echo(f"Dots detected: {len(dots)}")
        
        # Grid structure
        grid = analysis.get('grid_structure', {})
        click.echo(f"Grid type: {grid.get('grid_type', 'Unknown')}")
        click.echo(f"Grid spacing: {grid.get('spacing', 0):.2f} pixels")
        
        # Symmetries
        symmetries = analysis.get('symmetries', {})
        if symmetries.get('rotational'):
            click.echo(f"Rotational symmetries: {symmetries['rotational']}-fold")
        if symmetries.get('reflectional'):
            click.echo(f"Reflectional symmetries: {', '.join(symmetries['reflectional'])}")
        
        # Curves
        curve_count = analysis.get('curves', 0)
        click.echo(f"Curve segments: {curve_count}")
        
        # Dimensions
        dims = analysis.get('image_dimensions', (0, 0))
        click.echo(f"Image size: {dims[1]}x{dims[0]} pixels")
        
        # Save results
        if output:
            import json
            with open(output, 'w') as f:
                # Convert numpy arrays to lists for JSON serialization
                json_analysis = {}
                for key, value in analysis.items():
                    if isinstance(value, list) and value and isinstance(value[0], tuple):
                        json_analysis[key] = [[int(x), int(y)] for x, y in value]
                    elif isinstance(value, np.ndarray):
                        json_analysis[key] = value.tolist()
                    else:
                        json_analysis[key] = value
                
                json.dump(json_analysis, f, indent=2)
            click.echo(f"Analysis saved to: {output}")
        
        # Show visualization
        if visualize:
            KolamVisualizer.display_analysis(analysis)
            
    except Exception as e:
        click.echo(f"Analysis failed: {str(e)}", err=True)


@cli.command()
@click.argument('pattern_type', type=click.Choice([
    'simple_square', 'flower_petals', 'mandala', 'spiral', 'geometric'
]))
@click.option('--width', '-w', default=800, help='Canvas width in pixels')
@click.option('--height', '-h', default=800, help='Canvas height in pixels')
@click.option('--symmetry', '-s', type=click.Choice(['rotational_4', 'rotational_8', 'mirror']), 
              help='Apply symmetry transformation')
@click.option('--output', '-o', type=click.Path(), help='Save generated image to file')
@click.option('--show', is_flag=True, help='Display the generated pattern')
@click.option('--grid-spacing', '-g', default=60, help='Spacing between grid dots')
@click.option('--grid-size', default=7, help='Grid size (NxN)')
def generate(pattern_type, width, height, symmetry, output, show, grid_spacing, grid_size):
    """
    Generate a new Kolam pattern based on traditional design principles.
    
    Available patterns:
    - simple_square: Basic square grid pattern
    - flower_petals: Floral motif with petals
    - mandala: Circular mandala-style pattern
    - spiral: Spiral-based design
    - geometric: Complex geometric pattern
    """
    click.echo(f"Generating {pattern_type} pattern...")
    
    try:
        generator = KolamGenerator(width, height)
        
        # Generate the pattern
        image = generator.generate_kolam(pattern_type, symmetry)
        
        # Save if requested
        if output:
            image.save(output)
            click.echo(f"Pattern saved to: {output}")
        
        # Display if requested
        if show:
            KolamVisualizer.show_kolam(image, f"{pattern_type.replace('_', ' ').title()} Kolam")
        
        click.echo("Pattern generated successfully!")
        
    except Exception as e:
        click.echo(f"Generation failed: {str(e)}", err=True)


@cli.command()
@click.option('--detailed', '-d', is_flag=True, help='Show detailed pattern descriptions')
def patterns(detailed):
    """
    List available Kolam patterns and their characteristics.
    """
    pattern_info = {
        'simple_square': {
            'description': 'Basic square grid with connecting curves',
            'complexity': 'Beginner',
            'symmetry': '4-fold rotational, horizontal/vertical reflection',
            'traditional_use': 'Daily practice, basic designs'
        },
        'flower_petals': {
            'description': 'Floral motifs with petal patterns around center dots',
            'complexity': 'Intermediate',
            'symmetry': '4-fold or 8-fold rotational',
            'traditional_use': 'Festival celebrations, decorative purposes'
        },
        'mandala': {
            'description': 'Circular mandala with concentric patterns',
            'complexity': 'Advanced',
            'symmetry': 'Multiple rotational symmetries',
            'traditional_use': 'Religious ceremonies, meditation'
        },
        'spiral': {
            'description': 'Spiral-based designs with flowing curves',
            'complexity': 'Intermediate',
            'symmetry': 'Translational, some rotational',
            'traditional_use': 'Artistic expression, mathematical exploration'
        },
        'geometric': {
            'description': 'Complex geometric patterns with mathematical precision',
            'complexity': 'Advanced',
            'symmetry': 'Multiple types, highly structured',
            'traditional_use': 'Special occasions, artistic mastery'
        }
    }
    
    click.echo("Available Kolam Patterns:")
    click.echo("=" * 40)
    
    for pattern, info in pattern_info.items():
        click.echo(f"\n{pattern.replace('_', ' ').title()}:")
        if detailed:
            click.echo(f"  Description: {info['description']}")
            click.echo(f"  Complexity: {info['complexity']}")
            click.echo(f"  Symmetry: {info['symmetry']}")
            click.echo(f"  Traditional use: {info['traditional_use']}")
        else:
            click.echo(f"  {info['description']}")


@cli.command()
@click.option('--save-images', '-s', is_flag=True, help='Save generated demo images')
def demo():
    """
    Run a demonstration of the Kolam system capabilities.
    
    Generates several example patterns and shows analysis capabilities.
    """
    click.echo("Kolam System Demonstration")
    click.echo("=" * 40)
    
    try:
        generator = KolamGenerator(600, 600)
        
        # Generate demo patterns
        demo_patterns = [
            ('simple_square', None),
            ('flower_petals', None),
            ('simple_square', 'rotational_4')
        ]
        
        for i, (pattern, symmetry) in enumerate(demo_patterns, 1):
            click.echo(f"\n{i}. Generating {pattern} pattern", end="")
            if symmetry:
                click.echo(f" with {symmetry} symmetry...")
            else:
                click.echo("...")
            
            image = generator.generate_kolam(pattern, symmetry)
            
            if save_images:
                filename = f"demo_{pattern}_{symmetry or 'basic'}.png"
                image.save(filename)
                click.echo(f"   Saved as: {filename}")
            
            # Show pattern
            title = f"Demo: {pattern.replace('_', ' ').title()}"
            if symmetry:
                title += f" ({symmetry})"
            KolamVisualizer.show_kolam(image, title)
        
        click.echo(f"\nDemo completed! Generated {len(demo_patterns)} patterns.")
        
        # Show analysis demo if we have a sample image
        click.echo("\nFor analysis demo, use:")
        click.echo("  python kolam_cli.py analyze <your_kolam_image.jpg> --visualize")
        
    except Exception as e:
        click.echo(f"Demo failed: {str(e)}", err=True)


@cli.command()
@click.argument('input_image', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Save recreated pattern')
@click.option('--show-comparison', '-c', is_flag=True, help='Show side-by-side comparison')
def recreate(input_image, output, show_comparison):
    """
    Analyze an existing Kolam and recreate it based on identified principles.
    
    This command combines analysis and generation to recreate a pattern
    similar to the input image.
    """
    click.echo(f"Recreating Kolam from: {input_image}")
    
    try:
        # Analyze the input image
        analyzer = KolamAnalyzer()
        analysis = analyzer.analyze_pattern(input_image)
        
        if "error" in analysis:
            click.echo(f"Analysis error: {analysis['error']}", err=True)
            return
        
        # Extract key parameters
        grid_info = analysis.get('grid_structure', {})
        dots = analysis.get('dots', [])
        
        # Determine best matching pattern type
        dot_count = len(dots)
        if dot_count < 20:
            pattern_type = 'simple_square'
        elif dot_count > 50:
            pattern_type = 'geometric'
        else:
            pattern_type = 'flower_petals'
        
        # Determine symmetry
        symmetries = analysis.get('symmetries', {})
        symmetry = None
        if 4 in symmetries.get('rotational', []):
            symmetry = 'rotational_4'
        
        click.echo(f"Detected pattern characteristics:")
        click.echo(f"  Grid type: {grid_info.get('grid_type', 'unknown')}")
        click.echo(f"  Dot count: {dot_count}")
        click.echo(f"  Spacing: {grid_info.get('spacing', 0):.1f}")
        click.echo(f"  Recreating as: {pattern_type}")
        
        # Generate similar pattern
        generator = KolamGenerator(800, 800)
        recreated = generator.generate_kolam(pattern_type, symmetry)
        
        # Save if requested
        if output:
            recreated.save(output)
            click.echo(f"Recreated pattern saved to: {output}")
        
        # Show comparison
        if show_comparison:
            original = Image.open(input_image)
            KolamVisualizer.compare_patterns(original, recreated)
        else:
            KolamVisualizer.show_kolam(recreated, "Recreated Kolam")
        
        click.echo("Recreation completed!")
        
    except Exception as e:
        click.echo(f"Recreation failed: {str(e)}", err=True)


if __name__ == '__main__':
    cli()

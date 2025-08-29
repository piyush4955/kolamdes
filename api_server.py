"""
FastAPI Server for Kolam Analysis Platform
==========================================

High-performance web API for Kolam pattern analysis and generation.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import numpy as np
import cv2
from PIL import Image
import io
import base64
import json
import uuid
import time
import os
import asyncio
from datetime import datetime
from dataclasses import asdict

# Import our enhanced analyzer
from enhanced_kolam import EnhancedKolamAnalyzer, AnalysisResult
from kolam import KolamGenerator, KolamVisualizer


# FastAPI app initialization
app = FastAPI(
    title="Kolam Analysis Platform API",
    description="Advanced API for analyzing and generating traditional Kolam patterns",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for frontend
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Global instances
analyzer = EnhancedKolamAnalyzer()
generator = KolamGenerator()

# In-memory storage for demo (use proper DB in production)
analysis_cache = {}
generated_patterns = {}


# Pydantic models for API
class AnalysisResponse(BaseModel):
    success: bool
    analysis_id: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    processing_time: float


class GenerationRequest(BaseModel):
    pattern_type: str = "simple_square"
    width: int = 800
    height: int = 800
    symmetry: Optional[str] = None
    grid_spacing: int = 60
    grid_size: int = 7


class GenerationResponse(BaseModel):
    success: bool
    pattern_id: str
    image_data: Optional[str] = None  # Base64 encoded image
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class BatchAnalysisRequest(BaseModel):
    images: List[str]  # Base64 encoded images
    options: Optional[Dict[str, Any]] = None


# Utility functions
def image_to_base64(image: Image.Image) -> str:
    """Convert PIL Image to base64 string."""
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"


def base64_to_image(base64_str: str) -> Image.Image:
    """Convert base64 string to PIL Image."""
    # Remove data URL prefix if present
    if base64_str.startswith('data:image'):
        base64_str = base64_str.split(',')[1]
    
    image_data = base64.b64decode(base64_str)
    image = Image.open(io.BytesIO(image_data))
    return image


def save_temp_image(image: Image.Image) -> str:
    """Save image temporarily and return path."""
    temp_id = str(uuid.uuid4())
    temp_path = f"temp_{temp_id}.png"
    image.save(temp_path)
    return temp_path


async def cleanup_temp_file(file_path: str, delay: int = 300):
    """Clean up temporary file after delay."""
    await asyncio.sleep(delay)
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Error cleaning up {file_path}: {e}")


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Kolam Analysis Platform API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "analyze": "/analyze",
            "generate": "/generate", 
            "batch_analyze": "/batch-analyze",
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "analyzer_ready": analyzer is not None,
        "generator_ready": generator is not None
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_kolam(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(None),
    image_data: str = None
):
    """
    Analyze a Kolam pattern from uploaded file or base64 data.
    
    Args:
        file: Uploaded image file
        image_data: Base64 encoded image data
    
    Returns:
        AnalysisResponse with detailed analysis results
    """
    start_time = time.time()
    analysis_id = str(uuid.uuid4())
    
    try:
        # Get image from either file upload or base64 data
        if file:
            # Handle file upload
            contents = await file.read()
            image = Image.open(io.BytesIO(contents))
        elif image_data:
            # Handle base64 data
            image = base64_to_image(image_data)
        else:
            raise HTTPException(status_code=400, detail="No image provided")
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Save temporary file for analysis
        temp_path = save_temp_image(image)
        
        # Schedule cleanup
        background_tasks.add_task(cleanup_temp_file, temp_path)
        
        # Perform analysis
        result = analyzer.analyze_pattern(temp_path)
        
        # Convert result to dict
        result_dict = asdict(result)
        
        # Parse cultural context JSON
        if result_dict['cultural_context']:
            result_dict['cultural_context'] = json.loads(result_dict['cultural_context'])
        
        # Cache result
        analysis_cache[analysis_id] = result_dict
        
        processing_time = time.time() - start_time
        
        return AnalysisResponse(
            success=True,
            analysis_id=analysis_id,
            result=result_dict,
            processing_time=processing_time
        )
        
    except Exception as e:
        processing_time = time.time() - start_time
        return AnalysisResponse(
            success=False,
            analysis_id=analysis_id,
            error=str(e),
            processing_time=processing_time
        )


@app.post("/generate", response_model=GenerationResponse)
async def generate_kolam(request: GenerationRequest):
    """
    Generate a new Kolam pattern based on parameters.
    
    Args:
        request: Generation parameters
    
    Returns:
        GenerationResponse with generated pattern
    """
    pattern_id = str(uuid.uuid4())
    
    try:
        # Set up generator with specified dimensions
        gen = KolamGenerator(request.width, request.height)
        
        # Generate pattern
        pattern_image = gen.generate_kolam(
            pattern_type=request.pattern_type,
            symmetry=request.symmetry
        )
        
        # Convert to base64
        image_base64 = image_to_base64(pattern_image)
        
        # Metadata
        metadata = {
            "pattern_type": request.pattern_type,
            "dimensions": [request.width, request.height],
            "symmetry": request.symmetry,
            "generated_at": datetime.now().isoformat()
        }
        
        # Cache generated pattern
        generated_patterns[pattern_id] = {
            "image": pattern_image,
            "metadata": metadata
        }
        
        return GenerationResponse(
            success=True,
            pattern_id=pattern_id,
            image_data=image_base64,
            metadata=metadata
        )
        
    except Exception as e:
        return GenerationResponse(
            success=False,
            pattern_id=pattern_id,
            error=str(e)
        )


@app.post("/batch-analyze")
async def batch_analyze(request: BatchAnalysisRequest, background_tasks: BackgroundTasks):
    """
    Analyze multiple Kolam patterns in batch.
    
    Args:
        request: Batch analysis request with multiple images
    
    Returns:
        List of analysis results
    """
    results = []
    
    for i, image_data in enumerate(request.images):
        try:
            # Convert base64 to image
            image = base64_to_image(image_data)
            
            # Save temporary file
            temp_path = save_temp_image(image)
            background_tasks.add_task(cleanup_temp_file, temp_path)
            
            # Analyze
            result = analyzer.analyze_pattern(temp_path)
            result_dict = asdict(result)
            
            # Parse cultural context
            if result_dict['cultural_context']:
                result_dict['cultural_context'] = json.loads(result_dict['cultural_context'])
            
            results.append({
                "index": i,
                "success": True,
                "result": result_dict
            })
            
        except Exception as e:
            results.append({
                "index": i,
                "success": False,
                "error": str(e)
            })
    
    return {"results": results}


@app.get("/analyze/{analysis_id}")
async def get_analysis(analysis_id: str):
    """
    Retrieve cached analysis result.
    
    Args:
        analysis_id: ID of the analysis
    
    Returns:
        Cached analysis result
    """
    if analysis_id not in analysis_cache:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return {
        "success": True,
        "analysis_id": analysis_id,
        "result": analysis_cache[analysis_id]
    }


@app.get("/generate/{pattern_id}")
async def get_generated_pattern(pattern_id: str):
    """
    Retrieve generated pattern.
    
    Args:
        pattern_id: ID of the generated pattern
    
    Returns:
        Generated pattern data
    """
    if pattern_id not in generated_patterns:
        raise HTTPException(status_code=404, detail="Pattern not found")
    
    pattern_data = generated_patterns[pattern_id]
    
    return {
        "success": True,
        "pattern_id": pattern_id,
        "image_data": image_to_base64(pattern_data["image"]),
        "metadata": pattern_data["metadata"]
    }


@app.get("/patterns")
async def list_available_patterns():
    """
    List all available pattern types.
    
    Returns:
        List of pattern types with descriptions
    """
    patterns = {
        "simple_square": {
            "name": "Simple Square",
            "description": "Basic square grid pattern",
            "difficulty": "Beginner",
            "cultural_context": "Daily practice pattern"
        },
        "flower_petals": {
            "name": "Flower Petals",
            "description": "Floral motif with petal patterns",
            "difficulty": "Intermediate", 
            "cultural_context": "Festival celebrations"
        },
        "mandala": {
            "name": "Mandala",
            "description": "Circular mandala pattern",
            "difficulty": "Advanced",
            "cultural_context": "Religious ceremonies"
        },
        "spiral": {
            "name": "Spiral",
            "description": "Spiral-based design",
            "difficulty": "Intermediate",
            "cultural_context": "Mathematical exploration"
        },
        "geometric": {
            "name": "Geometric",
            "description": "Complex geometric pattern",
            "difficulty": "Advanced",
            "cultural_context": "Artistic mastery"
        }
    }
    
    return {"patterns": patterns}


@app.get("/statistics")
async def get_statistics():
    """
    Get API usage statistics.
    
    Returns:
        Usage statistics
    """
    return {
        "total_analyses": len(analysis_cache),
        "total_generated": len(generated_patterns),
        "cache_size": {
            "analyses": len(analysis_cache),
            "patterns": len(generated_patterns)
        },
        "uptime": time.time(),
        "status": "operational"
    }


@app.post("/compare")
async def compare_patterns(
    background_tasks: BackgroundTasks,
    image1: str,  # Base64 encoded
    image2: str   # Base64 encoded
):
    """
    Compare two Kolam patterns.
    
    Args:
        image1: First pattern (base64)
        image2: Second pattern (base64)
    
    Returns:
        Comparison results
    """
    try:
        # Convert images
        img1 = base64_to_image(image1)
        img2 = base64_to_image(image2)
        
        # Save temp files
        temp1 = save_temp_image(img1)
        temp2 = save_temp_image(img2)
        
        background_tasks.add_task(cleanup_temp_file, temp1)
        background_tasks.add_task(cleanup_temp_file, temp2)
        
        # Analyze both
        result1 = analyzer.analyze_pattern(temp1)
        result2 = analyzer.analyze_pattern(temp2)
        
        # Calculate similarity
        similarity_score = calculate_pattern_similarity(result1, result2)
        
        return {
            "success": True,
            "similarity_score": similarity_score,
            "pattern1": asdict(result1),
            "pattern2": asdict(result2),
            "comparison": {
                "grid_type_match": result1.grid_type == result2.grid_type,
                "symmetry_overlap": len(set(result1.symmetries['rotational']) & set(result2.symmetries['rotational'])),
                "confidence_difference": abs(result1.confidence_score - result2.confidence_score)
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def calculate_pattern_similarity(result1: AnalysisResult, result2: AnalysisResult) -> float:
    """Calculate similarity score between two analysis results."""
    similarity = 0.0
    
    # Grid type similarity
    if result1.grid_type == result2.grid_type:
        similarity += 0.3
    
    # Symmetry similarity
    rot_overlap = len(set(result1.symmetries['rotational']) & set(result2.symmetries['rotational']))
    ref_overlap = len(set(result1.symmetries['reflectional']) & set(result2.symmetries['reflectional']))
    
    total_symmetries = len(result1.symmetries['rotational']) + len(result1.symmetries['reflectional'])
    if total_symmetries > 0:
        similarity += 0.4 * (rot_overlap + ref_overlap) / total_symmetries
    
    # Confidence similarity
    conf_diff = abs(result1.confidence_score - result2.confidence_score)
    similarity += 0.3 * (1.0 - conf_diff)
    
    return min(1.0, similarity)


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"success": False, "error": "Endpoint not found"}
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    
    print("Starting Kolam Analysis Platform API Server...")
    print("API Documentation: http://localhost:8000/docs")
    print("Interactive API: http://localhost:8000/redoc")
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

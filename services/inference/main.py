"""
WoundWatch AI Inference Service
Computer vision service for wound analysis
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uvicorn
from inference_engine import WoundAnalyzer

app = FastAPI(
    title="WoundWatch Inference Service",
    description="AI-powered wound analysis inference service",
    version="1.0.0"
)

# Initialize analyzer
analyzer = WoundAnalyzer()


class InferenceRequest(BaseModel):
    submission_id: int
    image_uri: str
    metadata: Optional[Dict[str, Any]] = None


class InferenceResponse(BaseModel):
    submission_id: int
    redness_score: Optional[float] = None
    dehiscence_score: Optional[float] = None
    necrosis_score: Optional[float] = None
    exudate_score: Optional[float] = None
    confidence: float
    overlay_uri: Optional[str] = None
    model_version: str
    features: Optional[Dict[str, Any]] = None


@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "healthy",
        "service": "WoundWatch Inference Service",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "model_loaded": analyzer.model_loaded,
        "version": "1.0.0"
    }


@app.post("/infer", response_model=InferenceResponse)
async def infer(request: InferenceRequest):
    """Run wound analysis inference"""
    try:
        result = analyzer.analyze_wound(request.image_uri, request.metadata)
        
        return InferenceResponse(
            submission_id=request.submission_id,
            redness_score=result.get("redness_score"),
            dehiscence_score=result.get("dehiscence_score"),
            necrosis_score=result.get("necrosis_score"),
            exudate_score=result.get("exudate_score"),
            confidence=result.get("confidence", 0.5),
            overlay_uri=result.get("overlay_uri"),
            model_version=result.get("model_version", "1.0"),
            features=result.get("features")
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Inference error: {str(e)}"
        )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)

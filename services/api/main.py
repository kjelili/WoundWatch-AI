"""
WoundWatch API - Main FastAPI application
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import uvicorn

from fastapi import UploadFile, File, Form
from database import get_db, engine, Base
from models import User, Episode, Submission, InferenceResult, RiskScore, Alert
from schemas import (
    UserCreate, UserResponse, EpisodeCreate, EpisodeResponse,
    SubmissionCreate, SubmissionResponse, InferenceResultResponse,
    RiskScoreResponse, AlertResponse
)
from auth import get_current_user, create_access_token, verify_password, get_password_hash
from config import settings
from storage import storage
import httpx

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WoundWatch API",
    description="AI-Powered Post-Operative Infection Tracker API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "WoundWatch API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "version": "1.0.0"
    }


# Auth endpoints
@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        role=user_data.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@app.post("/auth/login")
async def login(user_data: UserCreate, db: Session = Depends(get_db)):
    """Login and get access token"""
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(user)
    }


# Episode endpoints
@app.post("/episodes", response_model=EpisodeResponse, status_code=status.HTTP_201_CREATED)
async def create_episode(
    episode_data: EpisodeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new wound episode"""
    db_episode = Episode(
        patient_id=episode_data.patient_id,
        procedure_type=episode_data.procedure_type,
        surgery_date=episode_data.surgery_date,
        surgeon_id=current_user.id if current_user.role == "surgeon" else episode_data.surgeon_id,
        risk_factors=episode_data.risk_factors
    )
    db.add(db_episode)
    db.commit()
    db.refresh(db_episode)
    return db_episode


@app.get("/episodes", response_model=list[EpisodeResponse])
async def list_episodes(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List episodes (filtered by user role)"""
    query = db.query(Episode)
    
    # Patients can only see their own episodes
    if current_user.role == "patient":
        query = query.filter(Episode.patient_id == current_user.id)
    
    episodes = query.offset(skip).limit(limit).all()
    return episodes


@app.get("/episodes/{episode_id}", response_model=EpisodeResponse)
async def get_episode(
    episode_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific episode"""
    episode = db.query(Episode).filter(Episode.id == episode_id).first()
    if not episode:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Episode not found"
        )
    
    # Check access permissions
    if current_user.role == "patient" and episode.patient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return episode


# Submission endpoints
@app.post("/episodes/{episode_id}/submissions", response_model=SubmissionResponse, status_code=status.HTTP_201_CREATED)
async def create_submission(
    episode_id: int,
    image: UploadFile = File(...),
    temperature: float = Form(None),
    pain_score: int = Form(None),
    discharge_text: str = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new wound submission with image"""
    # Verify episode exists and user has access
    episode = db.query(Episode).filter(Episode.id == episode_id).first()
    if not episode:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Episode not found"
        )
    
    if current_user.role == "patient" and episode.patient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Upload image to storage
    image_uri = storage.upload_image(image.file, filename=image.filename)
    
    # Create submission record
    db_submission = Submission(
        episode_id=episode_id,
        image_uri=image_uri,
        temperature=temperature,
        pain_score=pain_score,
        discharge_text=discharge_text,
        status="pending"
    )
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)
    
    # Trigger async inference (in production, use Celery)
    # For now, we'll call inference service directly
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.INFER_URL}/infer",
                json={"submission_id": db_submission.id, "image_uri": image_uri}
            )
            if response.status_code == 200:
                result = response.json()
                # Store inference result
                db_inference = InferenceResult(
                    submission_id=db_submission.id,
                    redness_score=result.get("redness_score"),
                    dehiscence_score=result.get("dehiscence_score"),
                    necrosis_score=result.get("necrosis_score"),
                    exudate_score=result.get("exudate_score"),
                    confidence=result.get("confidence", 0.5),
                    overlay_uri=result.get("overlay_uri"),
                    model_version=result.get("model_version", "1.0"),
                    features=result.get("features")
                )
                db.add(db_inference)
                
                # Calculate risk score
                risk_score = calculate_risk_score(db_submission, db_inference)
                db_risk = RiskScore(
                    submission_id=db_submission.id,
                    score=risk_score["score"],
                    tier=risk_score["tier"],
                    reason_codes=risk_score["reason_codes"]
                )
                db.add(db_risk)
                
                # Create alert if needed
                if risk_score["tier"] in ["amber", "red"]:
                    db_alert = Alert(
                        episode_id=episode_id,
                        tier=risk_score["tier"],
                        message=risk_score.get("message")
                    )
                    db.add(db_alert)
                
                db_submission.status = "processed"
                db.commit()
    except Exception as e:
        print(f"Error processing inference: {e}")
        db_submission.status = "error"
        db.commit()
    
    return db_submission


@app.get("/submissions/{submission_id}", response_model=SubmissionResponse)
async def get_submission(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific submission"""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    # Check access
    episode = submission.episode
    if current_user.role == "patient" and episode.patient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return submission


@app.get("/submissions/{submission_id}/results", response_model=InferenceResultResponse)
async def get_inference_results(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get inference results for a submission"""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    # Check access
    episode = submission.episode
    if current_user.role == "patient" and episode.patient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    result = db.query(InferenceResult).filter(InferenceResult.submission_id == submission_id).first()
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inference results not found"
        )
    
    return result


@app.get("/alerts", response_model=list[AlertResponse])
async def list_alerts(
    tier: str = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List alerts (clinicians only)"""
    if current_user.role == "patient":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Patients cannot view alerts"
        )
    
    query = db.query(Alert)
    if tier:
        query = query.filter(Alert.tier == tier)
    
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
    return alerts


def calculate_risk_score(submission: Submission, inference: InferenceResult) -> dict:
    """Calculate risk score based on inference results and symptoms"""
    score = 0
    reasons = []
    
    # Redness scoring (0-30 points)
    if inference.redness_score:
        redness_points = int(inference.redness_score * 30)
        score += redness_points
        if redness_points > 15:
            reasons.append("elevated_redness")
    
    # Dehiscence scoring (0-25 points)
    if inference.dehiscence_score:
        dehiscence_points = int(inference.dehiscence_score * 25)
        score += dehiscence_points
        if dehiscence_points > 10:
            reasons.append("wound_separation")
    
    # Necrosis scoring (0-25 points)
    if inference.necrosis_score:
        necrosis_points = int(inference.necrosis_score * 25)
        score += necrosis_points
        if necrosis_points > 10:
            reasons.append("tissue_necrosis")
    
    # Pain score (0-10 points)
    if submission.pain_score:
        if submission.pain_score >= 7:
            score += 10
            reasons.append("severe_pain")
        elif submission.pain_score >= 4:
            score += 5
            reasons.append("moderate_pain")
    
    # Temperature (0-10 points)
    if submission.temperature:
        if submission.temperature >= 38.5:
            score += 10
            reasons.append("high_fever")
        elif submission.temperature >= 37.5:
            score += 5
            reasons.append("elevated_temp")
    
    # Determine tier
    if score >= 70:
        tier = "red"
        message = "High infection risk - immediate review required"
    elif score >= 40:
        tier = "amber"
        message = "Moderate risk - review recommended"
    else:
        tier = "green"
        message = "Low risk - normal healing"
    
    return {
        "score": min(score, 100),
        "tier": tier,
        "reason_codes": reasons,
        "message": message
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

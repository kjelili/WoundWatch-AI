"""
Celery worker for background tasks
"""
from celery import Celery
import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import settings
from models import Submission, InferenceResult, RiskScore, Alert, Episode

# Initialize Celery
celery_app = Celery(
    'woundwatch_worker',
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Database setup
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@celery_app.task
def process_inference(submission_id: int, image_uri: str):
    """Process wound image inference asynchronously"""
    db = SessionLocal()
    try:
        # Call inference service (synchronous)
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                f"{settings.INFER_URL}/infer",
                json={"submission_id": submission_id, "image_uri": image_uri}
            )
            
            if response.status_code != 200:
                raise Exception(f"Inference service error: {response.status_code}")
            
            result = response.json()
            
            # Store inference result
            db_inference = InferenceResult(
                submission_id=submission_id,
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
            
            # Get submission for risk calculation
            submission = db.query(Submission).filter(Submission.id == submission_id).first()
            if submission:
                # Calculate risk score
                risk_score = calculate_risk_score(submission, db_inference)
                db_risk = RiskScore(
                    submission_id=submission_id,
                    score=risk_score["score"],
                    tier=risk_score["tier"],
                    reason_codes=risk_score["reason_codes"]
                )
                db.add(db_risk)
                
                # Create alert if needed
                if risk_score["tier"] in ["amber", "red"]:
                    db_alert = Alert(
                        episode_id=submission.episode_id,
                        tier=risk_score["tier"],
                        message=risk_score.get("message")
                    )
                    db.add(db_alert)
                
                # Update submission status
                submission.status = "processed"
            
            db.commit()
            
            # Send notifications if alert created
            if risk_score["tier"] in ["amber", "red"]:
                send_alert_notification.delay(submission.episode_id, risk_score["tier"])
            
    except Exception as e:
        # Update submission status to error
        submission = db.query(Submission).filter(Submission.id == submission_id).first()
        if submission:
            submission.status = "error"
            db.commit()
        raise e
    finally:
        db.close()


@celery_app.task
def send_alert_notification(episode_id: int, tier: str):
    """Send alert notification to clinicians"""
    # In production, integrate with email/SMS/push notification services
    print(f"Alert notification: Episode {episode_id}, Tier: {tier}")
    # TODO: Implement actual notification sending


@celery_app.task
def send_reminder(patient_id: int, episode_id: int):
    """Send daily check-in reminder to patient"""
    # In production, send push notification via FCM/APNS
    print(f"Reminder: Patient {patient_id}, Episode {episode_id}")
    # TODO: Implement actual reminder sending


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

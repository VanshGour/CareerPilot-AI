"""Routes for saving, listing, and deleting resumes and viewing analysis history."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import auth as auth_utils
import models
import schemas
from database import get_db

router = APIRouter(tags=["Resumes & History"])


@router.get("/resumes", response_model=List[schemas.ResumeOut])
def get_user_resumes(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """Return all saved resumes owned by the authenticated user in reverse chronological order."""
    return (
        db.query(models.Resume)
        .filter(models.Resume.user_id == current_user.id)
        .order_by(models.Resume.created_at.desc())
        .all()
    )


@router.post("/resumes/save", response_model=schemas.ResumeOut)
def save_resume(
    resume_in: schemas.ResumeCreate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """Persist a new resume draft or parsed PDF text record for the authenticated user."""
    new_resume = models.Resume(
        user_id=current_user.id,
        title=resume_in.title or "My Resume",
        file_name=resume_in.file_name,
        raw_text=resume_in.raw_text,
        builder_data=resume_in.builder_data,
    )
    db.add(new_resume)
    db.commit()
    db.refresh(new_resume)
    return new_resume


@router.delete("/resumes/{resume_id}")
def delete_resume(
    resume_id: int,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a saved resume owned by the authenticated user."""
    resume = (
        db.query(models.Resume)
        .filter(models.Resume.id == resume_id, models.Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    db.delete(resume)
    db.commit()
    return {"success": True, "message": "Resume deleted successfully."}


@router.get("/analysis/history", response_model=List[schemas.AnalysisReportOut])
def get_analysis_history(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """Return historical resume diagnostic, ATS check, and skill-gap reports for the user."""
    return (
        db.query(models.AnalysisReport)
        .filter(models.AnalysisReport.user_id == current_user.id)
        .order_by(models.AnalysisReport.created_at.desc())
        .all()
    )

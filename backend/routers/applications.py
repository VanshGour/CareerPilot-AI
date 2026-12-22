"""CRUD routes for the candidate job application pipeline tracker."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import auth as auth_utils
import models
import schemas
from database import get_db

router = APIRouter(prefix="/applications", tags=["Job Applications"])


@router.get("", response_model=List[schemas.JobApplicationOut])
def get_applications(
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """List all tracked job applications for the authenticated user, newest first."""
    return (
        db.query(models.JobApplication)
        .filter(models.JobApplication.user_id == current_user.id)
        .order_by(models.JobApplication.created_at.desc())
        .all()
    )


@router.post("", response_model=schemas.JobApplicationOut, status_code=status.HTTP_201_CREATED)
def create_application(
    app_in: schemas.JobApplicationCreate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new job application pipeline entry for the authenticated user."""
    new_app = models.JobApplication(
        user_id=current_user.id,
        company=app_in.company.strip(),
        role=app_in.role.strip(),
        status=app_in.status or "Applied",
        location=app_in.location,
        salary_range=app_in.salary_range,
        job_url=app_in.job_url,
        job_description=app_in.job_description,
        applied_date=app_in.applied_date,
        next_interview_date=app_in.next_interview_date,
        notes=app_in.notes,
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app


@router.put("/{app_id}", response_model=schemas.JobApplicationOut)
def update_application(
    app_id: int,
    app_update: schemas.JobApplicationUpdate,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """Partially update fields such as pipeline status or interview date on a job application."""
    app_item = (
        db.query(models.JobApplication)
        .filter(models.JobApplication.id == app_id, models.JobApplication.user_id == current_user.id)
        .first()
    )
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found.")

    update_data = app_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(app_item, field, value)

    db.commit()
    db.refresh(app_item)
    return app_item


@router.delete("/{app_id}")
def delete_application(
    app_id: int,
    current_user: models.User = Depends(auth_utils.get_current_user),
    db: Session = Depends(get_db),
):
    """Remove a tracked job application owned by the authenticated user."""
    app_item = (
        db.query(models.JobApplication)
        .filter(models.JobApplication.id == app_id, models.JobApplication.user_id == current_user.id)
        .first()
    )
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found.")

    db.delete(app_item)
    db.commit()
    return {"success": True, "message": "Application deleted successfully."}

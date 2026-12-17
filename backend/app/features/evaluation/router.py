from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.core.security import UserContext, require_admin
from .models import EvaluationRun
from .schemas import EvaluationItemRead, EvaluationRunRead
from .service import list_items, run_evaluation

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


@router.get("/dataset", response_model=list[EvaluationItemRead])
def get_dataset(db: Session = Depends(get_db), _admin: UserContext = Depends(require_admin)):
    return list_items(db)


@router.get("/runs", response_model=list[EvaluationRunRead])
def get_runs(db: Session = Depends(get_db), _admin: UserContext = Depends(require_admin)):
    return list(db.scalars(select(EvaluationRun).options(selectinload(EvaluationRun.results)).order_by(EvaluationRun.created_at.desc())).all())


@router.get("/runs/{run_id}", response_model=EvaluationRunRead)
def get_run(run_id: str, db: Session = Depends(get_db), _admin: UserContext = Depends(require_admin)):
    run = db.scalar(select(EvaluationRun).options(selectinload(EvaluationRun.results)).where(EvaluationRun.id == run_id))
    if not run:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return run


@router.post("/runs", response_model=EvaluationRunRead, status_code=status.HTTP_201_CREATED)
def create_run(db: Session = Depends(get_db), _admin: UserContext = Depends(require_admin)):
    try:
        return run_evaluation(db)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


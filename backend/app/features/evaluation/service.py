import json
import time
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.features.chat.client import get_azure_client
from app.features.rag.service import grounded_messages, retrieve
from .models import EvaluationItem, EvaluationResult, EvaluationRun


def _score(result: object, name: str) -> float | None:
    value = getattr(result, name, None) if not isinstance(result, dict) else result.get(name)
    if value is None and isinstance(result, dict):
        value = result.get(f"gpt_{name}")
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _evaluators():
    try:
        from azure.ai.evaluation import GroundednessEvaluator, RelevanceEvaluator, RetrievalEvaluator, SimilarityEvaluator
    except ImportError as exc:
        raise RuntimeError("Install azure-ai-evaluation before running evaluations.") from exc
    settings = get_settings()
    if not settings.azure_openai_endpoint or not settings.azure_openai_api_key or not settings.azure_openai_deployment:
        raise RuntimeError("Configure AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and AZURE_OPENAI_DEPLOYMENT before running evaluations.")
    model_config = {"azure_endpoint": settings.azure_openai_endpoint, "api_key": settings.azure_openai_api_key, "azure_deployment": settings.azure_openai_deployment}
    return {
        "groundedness": GroundednessEvaluator(model_config=model_config),
        "relevance": RelevanceEvaluator(model_config=model_config),
        "similarity": SimilarityEvaluator(model_config=model_config),
        "retrieval": RetrievalEvaluator(model_config=model_config),
    }


def list_items(db: Session) -> list[EvaluationItem]:
    return list(db.scalars(select(EvaluationItem).where(EvaluationItem.active.is_(True)).order_by(EvaluationItem.id)).all())


def run_evaluation(db: Session) -> EvaluationRun:
    settings = get_settings()
    if not settings.evaluation_enabled:
        raise RuntimeError("Evaluation is disabled. Set EVALUATION_ENABLED=true.")
    items = list_items(db)
    if not items:
        raise RuntimeError("No active evaluation items are configured.")
    evaluators = _evaluators()
    run = EvaluationRun(item_count=len(items), status="running")
    db.add(run)
    db.commit()
    db.refresh(run)
    scores: dict[str, list[float]] = {key: [] for key in ("groundedness", "relevance", "similarity", "retrieval", "citation")}
    try:
        for item in items:
            try:
                rag = retrieve(item.question)
                citations = rag.citations
                context = rag.context
                response = get_azure_client().chat.completions.create(model=settings.azure_openai_deployment, messages=grounded_messages(item.question, context), stream=False)
                answer = response.choices[0].message.content or ""
                grounded = evaluators["groundedness"](query=item.question, response=answer, context=context)
                relevance = evaluators["relevance"](query=item.question, response=answer)
                similarity = evaluators["similarity"](query=item.question, response=answer, ground_truth=item.reference_answer)
                retrieval = evaluators["retrieval"](query=item.question, context=context)
                source_names = {str(c.get("filename")) for c in citations}
                citation_accuracy = sum(source in source_names for source in item.expected_sources) / len(item.expected_sources) if item.expected_sources else 0.0
                values = {"groundedness": _score(grounded, "groundedness"), "relevance": _score(relevance, "relevance"), "similarity": _score(similarity, "similarity"), "retrieval": _score(retrieval, "retrieval"), "citation": citation_accuracy}
                for key, value in values.items():
                    if value is not None: scores[key].append(value)
                result = EvaluationResult(run_id=run.id, item_id=item.id, response=answer, citations_json=json.dumps(citations), groundedness_score=values["groundedness"], relevance_score=values["relevance"], answer_quality_score=values["similarity"], retrieval_score=values["retrieval"], citation_accuracy=citation_accuracy, retrieval_hit=bool(citations))
            except Exception as exc:
                result = EvaluationResult(run_id=run.id, item_id=item.id, error=str(exc), retrieval_hit=False)
            db.add(result)
            db.commit()
        run.status = "completed"
        run.groundedness_score = sum(scores["groundedness"]) / len(scores["groundedness"]) if scores["groundedness"] else None
        run.relevance_score = sum(scores["relevance"]) / len(scores["relevance"]) if scores["relevance"] else None
        run.answer_quality_score = sum(scores["similarity"]) / len(scores["similarity"]) if scores["similarity"] else None
        run.retrieval_score = sum(scores["retrieval"]) / len(scores["retrieval"]) if scores["retrieval"] else None
        run.citation_accuracy = sum(scores["citation"]) / len(scores["citation"]) if scores["citation"] else None
    except Exception as exc:
        run.status = "failed"
        run.error = str(exc)
    run.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(run)
    return run


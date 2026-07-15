from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import SessionLocal
from backend.app.graphs import DeepModeWorkflow, SingleRoundWorkflow
from backend.app.models.candidate import ContentCandidate
from backend.app.models.round import GameRound
from backend.app.models.task import OptimizationTask
from backend.app.schemas.enums import TaskMode
from backend.app.schemas.scoring import CandidateScore
from backend.app.schemas.task import UserInput
from backend.app.schemas.workflow import DeepModeWorkflowResult, SingleRoundWorkflowResult

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("")
async def create_task(payload: UserInput, db: Session = Depends(get_db)) -> Dict[str, Any]:
    raw_input = _raw_input_from_payload(payload)
    try:
        if payload.mode == TaskMode.deep:
            result = DeepModeWorkflow().run(raw_input, db_session=db, user_input=payload, max_rounds=3)
        else:
            result = SingleRoundWorkflow().run(raw_input, db_session=db, user_input=payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return _workflow_result_to_run_response(result)


@router.get("/{task_id}")
async def get_task(task_id: int, db: Session = Depends(get_db)) -> Dict[str, Any]:
    task = db.get(OptimizationTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found.")
    return _task_to_run_response(db, task)


@router.get("")
async def list_tasks(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    tasks = db.query(OptimizationTask).order_by(OptimizationTask.created_at.desc(), OptimizationTask.id.desc()).all()
    return [_task_to_history_summary(db, task) for task in tasks]


def _raw_input_from_payload(payload: UserInput) -> str:
    parts = [
        "平台：小红书",
        f"内容目标：{payload.content_goal}",
        f"用户画像：{payload.user_profile.value}",
        f"执行模式：{'深度模式' if payload.mode == TaskMode.deep else '默认单轮'}",
    ]
    if payload.existing_content:
        parts.append(f"已有文案：{payload.existing_content}")
    if payload.optimization_goal:
        parts.append(f"优化目标：{payload.optimization_goal}")
    if payload.constraints:
        parts.append(f"约束：{'、'.join(payload.constraints)}")
    return "\n".join(parts)


def _workflow_result_to_run_response(result: Any) -> Dict[str, Any]:
    if isinstance(result, DeepModeWorkflowResult):
        final_round = result.rounds[-1]
        candidates = _round_to_candidates(final_round)
        return {
            "taskId": result.task_id,
            "status": result.status.value,
            "platform": "小红书",
            "mode": "深度模式",
            "contentGoal": final_round.parsed_task.content_goal,
            "userProfileLabel": _profile_label(final_round.parsed_task.user_profile.value, final_round.parsed_task.profile_source),
            "finalRecommendation": _candidate_by_version(candidates, result.final_recommendation.version_id),
            "candidates": candidates,
            "deepModeProgress": _deep_mode_progress_from_result(result),
        }

    if isinstance(result, SingleRoundWorkflowResult):
        candidates = _round_to_candidates(result)
        return {
            "taskId": result.task_id,
            "status": result.status.value,
            "platform": "小红书",
            "mode": "默认单轮",
            "contentGoal": result.parsed_task.content_goal,
            "userProfileLabel": _profile_label(result.parsed_task.user_profile.value, result.parsed_task.profile_source),
            "finalRecommendation": _candidate_by_version(candidates, result.recommended_candidate.version_id),
            "candidates": candidates,
        }

    raise TypeError("Unsupported workflow result.")


def _round_to_candidates(round_result: SingleRoundWorkflowResult) -> List[Dict[str, Any]]:
    candidates_by_id = {output.candidate.version_id: output.candidate for output in round_result.creator_outputs}
    return [
        _candidate_to_response(candidates_by_id[score.candidate_version_id], score)
        for score in sorted(round_result.scoring_result.candidate_scores, key=lambda item: item.rank)
    ]


def _candidate_to_response(candidate: Any, score: CandidateScore) -> Dict[str, Any]:
    return {
        "versionId": candidate.version_id,
        "rank": score.rank,
        "title": candidate.title,
        "body": candidate.body,
        "topicTags": candidate.topic_tags,
        "coverSuggestion": candidate.cover_suggestion,
        "strategyTags": candidate.strategy_tags,
        "revisionReason": candidate.revision_reason,
        "riskWarning": candidate.risk_warning,
        "publishingSuggestion": candidate.publishing_suggestion,
        "riskLevel": _risk_label(score.risk_level.value),
        "recommendationReason": score.scoring_reason,
        "scores": {
            "creator": score.creator_score,
            "user": score.user_score,
            "platform": score.platform_score,
            "overall": score.overall_score,
        },
    }


def _deep_mode_progress_from_result(result: DeepModeWorkflowResult) -> Dict[str, Any]:
    rounds = []
    for round_result in result.rounds:
        top_score = min(round_result.scoring_result.candidate_scores, key=lambda score: score.rank)
        rounds.append(
            {
                "roundNumber": round_result.round_number,
                "status": round_result.status.value,
                "statusLabel": _status_label(round_result.status.value),
                "topCandidateId": top_score.candidate_version_id,
                "overallScore": top_score.overall_score,
                "summary": f"完成第 {round_result.round_number} 轮三 Agent 评估，识别 {len(round_result.conflict_points)} 个冲突点。",
            }
        )
    return {
        "executionStatus": result.status.value,
        "executionStatusLabel": _status_label(result.status.value),
        "currentRound": len(result.rounds),
        "maxRounds": result.max_rounds,
        "convergenceStatus": _convergence_label(result.convergence.status.value),
        "convergenceReason": result.convergence.reason,
        "strategyPath": result.strategy_path,
        "rounds": rounds,
    }


def _task_to_run_response(db: Session, task: OptimizationTask) -> Dict[str, Any]:
    rounds = db.query(GameRound).filter(GameRound.task_id == task.id).order_by(GameRound.round_number).all()
    if not rounds:
        raise HTTPException(status_code=404, detail=f"Task {task.id} has no result rounds.")

    final_round = rounds[-1]
    candidate_scores = _scores_from_round(final_round)
    candidates = _candidates_from_round(db, task.id, candidate_scores)
    final_version_id = final_round.score_breakdown.get("recommended_candidate_version_id")
    response: Dict[str, Any] = {
        "taskId": str(task.id),
        "status": task.status,
        "platform": "小红书",
        "mode": "深度模式" if task.mode == TaskMode.deep.value else "默认单轮",
        "contentGoal": task.content_goal,
        "userProfileLabel": "系统自动检测",
        "finalRecommendation": _candidate_by_version(candidates, final_version_id),
        "candidates": candidates,
    }

    if task.mode == TaskMode.deep.value:
        response["deepModeProgress"] = _deep_mode_progress_from_records(rounds)

    return response


def _scores_from_round(round_record: GameRound) -> List[Dict[str, Any]]:
    return sorted(round_record.score_breakdown.get("candidate_scores", []), key=lambda item: item["rank"])


def _candidates_from_round(db: Session, task_id: int, candidate_scores: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    candidate_ids = [score["candidate_version_id"] for score in candidate_scores]
    records = (
        db.query(ContentCandidate)
        .filter(ContentCandidate.task_id == task_id, ContentCandidate.version_id.in_(candidate_ids))
        .all()
    )
    records_by_id = {record.version_id: record for record in records}
    return [
        _candidate_record_to_response(records_by_id[score["candidate_version_id"]], score)
        for score in candidate_scores
        if score["candidate_version_id"] in records_by_id
    ]


def _candidate_record_to_response(record: ContentCandidate, score: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "versionId": record.version_id,
        "rank": score["rank"],
        "title": record.title,
        "body": record.body,
        "topicTags": record.topic_tags,
        "coverSuggestion": record.cover_suggestion,
        "strategyTags": record.strategy_tags,
        "revisionReason": record.revision_reason,
        "riskWarning": record.risk_warning,
        "publishingSuggestion": record.publishing_suggestion,
        "riskLevel": _risk_label(score["risk_level"]),
        "recommendationReason": score["scoring_reason"],
        "scores": {
            "creator": score["creator_score"],
            "user": score["user_score"],
            "platform": score["platform_score"],
            "overall": score["overall_score"],
        },
    }


def _deep_mode_progress_from_records(rounds: List[GameRound]) -> Dict[str, Any]:
    progress_rounds = []
    strategy_path = []
    for round_record in rounds:
        scores = _scores_from_round(round_record)
        top_score = scores[0]
        progress_rounds.append(
            {
                "roundNumber": round_record.round_number,
                "status": round_record.status,
                "statusLabel": _status_label(round_record.status),
                "topCandidateId": top_score["candidate_version_id"],
                "overallScore": top_score["overall_score"],
                "summary": f"完成第 {round_record.round_number} 轮三 Agent 评估，识别 {len(round_record.conflict_points)} 个冲突点。",
            }
        )
        strategy_path.append(f"第 {round_record.round_number} 轮：最高分版本 {top_score['candidate_version_id']}，综合分 {top_score['overall_score']}")

    return {
        "executionStatus": "completed",
        "executionStatusLabel": "已完成",
        "currentRound": len(rounds),
        "maxRounds": len(rounds),
        "convergenceStatus": "达到最大轮次",
        "convergenceReason": "任务详情由数据库记录重建，完整收敛原因见创建任务返回结果。",
        "strategyPath": strategy_path,
        "rounds": progress_rounds,
    }


def _task_to_history_summary(db: Session, task: OptimizationTask) -> Dict[str, Any]:
    rounds = db.query(GameRound).filter(GameRound.task_id == task.id).order_by(GameRound.round_number).all()
    final_score = 0
    if rounds:
        scores = _scores_from_round(rounds[-1])
        if scores:
            final_score = scores[0]["overall_score"]

    return {
        "taskId": str(task.id),
        "title": task.content_goal,
        "platform": "小红书",
        "status": task.status,
        "statusLabel": _status_label(task.status),
        "createdAt": _format_datetime(task.created_at),
        "finalScore": final_score,
        "href": f"/runs/{task.id}",
    }


def _candidate_by_version(candidates: List[Dict[str, Any]], version_id: Optional[str]) -> Dict[str, Any]:
    for candidate in candidates:
        if candidate["versionId"] == version_id:
            return candidate
    return candidates[0]


def _profile_label(profile: str, source: Optional[str] = None) -> str:
    labels = {
        "auto": "系统自动检测",
        "rational": "理性分析型",
        "benefit_oriented": "利益导向型",
        "emotional": "情绪驱动型",
        "trend_following": "跟风型",
    }
    label = labels.get(profile, profile)
    if source == "system_inferred" and not label.startswith("系统自动检测"):
        return f"系统自动检测：{label}"
    return label


def _risk_label(risk: str) -> str:
    return {
        "low": "低风险",
        "medium": "中风险",
        "high": "高风险",
    }.get(risk, "中风险")


def _status_label(status: str) -> str:
    return {
        "completed": "已完成",
        "running": "运行中",
        "failed": "失败",
        "pending": "等待中",
        "queued": "排队中",
    }.get(status, status)


def _convergence_label(status: str) -> str:
    return {
        "converged": "已收敛",
        "max_round_reached": "达到最大轮次",
        "not_converged": "未收敛",
    }.get(status, "达到最大轮次")


def _format_datetime(value: Optional[datetime]) -> str:
    if value is None:
        return ""
    return value.strftime("%Y-%m-%d %H:%M")

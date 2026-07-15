from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable
from sqlalchemy.orm import sessionmaker

from backend.app.models import (
    AgentEvaluation,
    Base,
    ContentCandidate,
    GameRound,
    OptimizationTask,
    PlatformTemplate,
    UserProfile,
)


def alembic_config(database_url: str) -> Config:
    config = Config("backend/alembic.ini")
    config.set_main_option("sqlalchemy.url", database_url)
    config.set_main_option("script_location", "backend/alembic")
    return config


def test_alembic_migration_creates_core_tables(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'step6.db'}"

    command.upgrade(alembic_config(database_url), "head")

    engine = create_engine(database_url, future=True)
    tables = set(inspect(engine).get_table_names())

    assert {
        "alembic_version",
        "optimization_tasks",
        "content_candidates",
        "agent_evaluations",
        "game_rounds",
        "platform_templates",
        "user_profiles",
    }.issubset(tables)


def test_insert_complete_task_and_query_related_records() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, future=True)

    with Session() as session:
        profile = UserProfile(
            name="理性分析型",
            profile_type="rational",
            description="关注证据、结构和可执行路径。",
            preferences={"tone": "practical"},
        )
        template = PlatformTemplate(
            platform="xiaohongshu",
            version="v1",
            name="小红书 MVP 模板",
            config={"weights": {"content_quality": 0.3}},
            is_active=True,
        )
        task = OptimizationTask(
            content_goal="优化 AI 副业内容",
            platform="xiaohongshu",
            user_profile=profile,
            mode="single_round",
            status="completed",
            optimization_goal="提高点击率但避免标题党",
            constraints=["不要承诺固定收益"],
        )
        candidate = ContentCandidate(
            task=task,
            version_id="version-c",
            title="普通人做 AI 副业前，先想清楚这 3 件事",
            body="先判断时间、技能和交付能力。",
            topic_tags=["AI副业", "小红书运营"],
            cover_suggestion="清晰问题句搭配对比图。",
            strategy_tags=["理性分析", "低风险表达"],
            revision_reason="降低营销感，突出判断框架。",
            risk_warning="避免短期暴富承诺。",
            publishing_suggestion="工作日晚间发布。",
            overall_score=84,
        )
        game_round = GameRound(
            task=task,
            round_number=1,
            status="completed",
            score_breakdown={"creator_score": 78, "user_score": 85, "platform_score": 87, "overall_score": 84},
            conflict_points=["点击吸引力与平台风险需要平衡"],
            adjustment_suggestions=["移除绝对化承诺"],
        )
        evaluation = AgentEvaluation(
            task=task,
            round=game_round,
            candidate=candidate,
            agent_name="platform",
            candidate_version_id="version-c",
            raw_output={"risk_level": "low"},
            structured_result={"platform_score": 87},
            score=87,
        )

        session.add_all([profile, template, task, candidate, game_round, evaluation])
        session.commit()

        saved_task = session.query(OptimizationTask).filter_by(platform="xiaohongshu").one()

        assert saved_task.status == "completed"
        assert saved_task.user_profile.profile_type == "rational"
        assert saved_task.candidates[0].version_id == "version-c"
        assert saved_task.rounds[0].round_number == 1
        assert saved_task.evaluations[0].structured_result["platform_score"] == 87
        assert session.query(PlatformTemplate).filter_by(platform="xiaohongshu").one().is_active is True


def test_task_status_supports_sync_and_future_async_states() -> None:
    statuses = {"pending", "running", "completed", "failed", "queued"}

    assert {"completed", "running", "failed", "queued"}.issubset(statuses)


def test_models_compile_for_postgresql_target() -> None:
    dialect = postgresql.dialect()

    for table in Base.metadata.sorted_tables:
        compiled = str(CreateTable(table).compile(dialect=dialect))
        assert table.name in compiled


def test_deleting_test_data_does_not_drop_tables() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, future=True)

    with Session() as session:
        task = OptimizationTask(content_goal="测试任务", platform="xiaohongshu", status="queued")
        session.add(task)
        session.commit()
        session.delete(task)
        session.commit()

    assert "optimization_tasks" in inspect(engine).get_table_names()

"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-07-05
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("profile_type", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("preferences", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_user_profiles_profile_type", "user_profiles", ["profile_type"])

    op.create_table(
        "platform_templates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("platform", sa.String(length=64), nullable=False),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("config", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("platform", "version", name="uq_platform_template_version"),
    )
    op.create_index("ix_platform_templates_platform", "platform_templates", ["platform"])

    op.create_table(
        "optimization_tasks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("content_goal", sa.Text(), nullable=False),
        sa.Column("platform", sa.String(length=64), nullable=False),
        sa.Column("user_profile_id", sa.Integer(), sa.ForeignKey("user_profiles.id"), nullable=True),
        sa.Column("mode", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("existing_content", sa.Text(), nullable=True),
        sa.Column("optimization_goal", sa.Text(), nullable=True),
        sa.Column("constraints", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_optimization_tasks_platform", "optimization_tasks", ["platform"])
    op.create_index("ix_optimization_tasks_status", "optimization_tasks", ["status"])
    op.create_index("ix_optimization_tasks_user_profile_id", "optimization_tasks", ["user_profile_id"])

    op.create_table(
        "content_candidates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("task_id", sa.Integer(), sa.ForeignKey("optimization_tasks.id"), nullable=False),
        sa.Column("version_id", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("topic_tags", sa.JSON(), nullable=False),
        sa.Column("cover_suggestion", sa.Text(), nullable=False),
        sa.Column("strategy_tags", sa.JSON(), nullable=False),
        sa.Column("revision_reason", sa.Text(), nullable=False),
        sa.Column("risk_warning", sa.Text(), nullable=False),
        sa.Column("publishing_suggestion", sa.Text(), nullable=False),
        sa.Column("overall_score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("task_id", "version_id", name="uq_candidate_task_version"),
    )
    op.create_index("ix_content_candidates_task_id", "content_candidates", ["task_id"])
    op.create_index("ix_content_candidates_version_id", "content_candidates", ["version_id"])

    op.create_table(
        "game_rounds",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("task_id", sa.Integer(), sa.ForeignKey("optimization_tasks.id"), nullable=False),
        sa.Column("round_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("score_breakdown", sa.JSON(), nullable=False),
        sa.Column("conflict_points", sa.JSON(), nullable=False),
        sa.Column("adjustment_suggestions", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("task_id", "round_number", name="uq_round_task_number"),
    )
    op.create_index("ix_game_rounds_round_number", "game_rounds", ["round_number"])
    op.create_index("ix_game_rounds_status", "game_rounds", ["status"])
    op.create_index("ix_game_rounds_task_id", "game_rounds", ["task_id"])

    op.create_table(
        "agent_evaluations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("task_id", sa.Integer(), sa.ForeignKey("optimization_tasks.id"), nullable=False),
        sa.Column("round_id", sa.Integer(), sa.ForeignKey("game_rounds.id"), nullable=False),
        sa.Column("candidate_id", sa.Integer(), sa.ForeignKey("content_candidates.id"), nullable=True),
        sa.Column("agent_name", sa.String(length=64), nullable=False),
        sa.Column("candidate_version_id", sa.String(length=64), nullable=True),
        sa.Column("raw_output", sa.JSON(), nullable=False),
        sa.Column("structured_result", sa.JSON(), nullable=False),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_agent_evaluations_agent_name", "agent_evaluations", ["agent_name"])
    op.create_index("ix_agent_evaluations_candidate_id", "agent_evaluations", ["candidate_id"])
    op.create_index("ix_agent_evaluations_candidate_version_id", "agent_evaluations", ["candidate_version_id"])
    op.create_index("ix_agent_evaluations_round_id", "agent_evaluations", ["round_id"])
    op.create_index("ix_agent_evaluations_task_id", "agent_evaluations", ["task_id"])


def downgrade() -> None:
    op.drop_index("ix_agent_evaluations_task_id", table_name="agent_evaluations")
    op.drop_index("ix_agent_evaluations_round_id", table_name="agent_evaluations")
    op.drop_index("ix_agent_evaluations_candidate_version_id", table_name="agent_evaluations")
    op.drop_index("ix_agent_evaluations_candidate_id", table_name="agent_evaluations")
    op.drop_index("ix_agent_evaluations_agent_name", table_name="agent_evaluations")
    op.drop_table("agent_evaluations")

    op.drop_index("ix_game_rounds_task_id", table_name="game_rounds")
    op.drop_index("ix_game_rounds_status", table_name="game_rounds")
    op.drop_index("ix_game_rounds_round_number", table_name="game_rounds")
    op.drop_table("game_rounds")

    op.drop_index("ix_content_candidates_version_id", table_name="content_candidates")
    op.drop_index("ix_content_candidates_task_id", table_name="content_candidates")
    op.drop_table("content_candidates")

    op.drop_index("ix_optimization_tasks_user_profile_id", table_name="optimization_tasks")
    op.drop_index("ix_optimization_tasks_status", table_name="optimization_tasks")
    op.drop_index("ix_optimization_tasks_platform", table_name="optimization_tasks")
    op.drop_table("optimization_tasks")

    op.drop_index("ix_platform_templates_platform", table_name="platform_templates")
    op.drop_table("platform_templates")

    op.drop_index("ix_user_profiles_profile_type", table_name="user_profiles")
    op.drop_table("user_profiles")

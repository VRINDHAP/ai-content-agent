"""initial_database_schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-08-01 23:59:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create Users Table
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "role",
            sa.Enum("ADMIN", "EDITOR", name="user_role_enum"),
            nullable=False,
            server_default="EDITOR"
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    # 2. Create NewsSources Table
    op.create_table(
        "news_sources",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False, unique=True),
        sa.Column("base_url", sa.String(length=512), nullable=False),
        sa.Column("rss_url", sa.String(length=512), nullable=True),
        sa.Column("source_type", sa.String(length=50), nullable=False, server_default="RSS"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    # 3. Create News Table
    op.create_table(
        "news",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "news_source_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("news_sources.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("url", sa.String(length=1024), nullable=False, unique=True),
        sa.Column("author", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("importance_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column(
            "status",
            sa.Enum("NEW", "GENERATED", "APPROVED", "REJECTED", "PUBLISHED", name="news_status_enum"),
            nullable=False,
            server_default="NEW"
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    # 4. Create GeneratedContents Table
    op.create_table(
        "generated_contents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "news_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("news.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column("instagram_caption", sa.Text(), nullable=False),
        sa.Column("whatsapp_message", sa.Text(), nullable=False),
        sa.Column("hashtags", sa.Text(), nullable=False),
        sa.Column("image_prompt", sa.Text(), nullable=False),
        sa.Column("carousel_content", sa.Text(), nullable=False),
        sa.Column("generation_status", sa.String(length=50), nullable=False, server_default="PENDING"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    # 5. Create Approvals Table
    op.create_table(
        "approvals",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "generated_content_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("generated_contents.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column(
            "approved_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True
        ),
        sa.Column(
            "status",
            sa.Enum("PENDING", "APPROVED", "REJECTED", name="approval_status_enum"),
            nullable=False,
            server_default="PENDING"
        ),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
    )

    # 6. Create PublishHistory Table
    op.create_table(
        "publish_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "generated_content_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("generated_contents.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column(
            "platform",
            sa.Enum("INSTAGRAM", "WHATSAPP", name="publish_platform_enum"),
            nullable=False
        ),
        sa.Column(
            "published_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("post_url", sa.String(length=1024), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="SUCCESS"),
    )


def downgrade() -> None:
    op.drop_table("publish_history")
    op.drop_table("approvals")
    op.drop_table("generated_contents")
    op.drop_table("news")
    op.drop_table("news_sources")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    # Drop enums
    sa.Enum(name="publish_platform_enum").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="approval_status_enum").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="news_status_enum").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="user_role_enum").drop(op.get_bind(), checkfirst=True)

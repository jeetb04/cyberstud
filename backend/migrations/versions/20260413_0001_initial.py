"""initial schema — create all tables from current ORM metadata

Revision ID: 20260413_0001
Revises:
Create Date: 2026-04-13
"""

from alembic import op

from app.database import Base
from app.models import models as _models  # noqa: F401 — ensure metadata populated


revision = "20260413_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)

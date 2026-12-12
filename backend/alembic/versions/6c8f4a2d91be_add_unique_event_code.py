"""Add persistent unique event codes and backfill existing events.

Revision ID: 6c8f4a2d91be
Revises: 0ed8e0b56adf
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "6c8f4a2d91be"
down_revision: Union[str, Sequence[str], None] = "0ed8e0b56adf"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("events", sa.Column("event_code", sa.String(length=20), nullable=True))
    events = sa.table("events", sa.column("id", sa.Integer), sa.column("event_code", sa.String(20)))
    connection = op.get_bind()
    for (event_id,) in connection.execute(sa.select(events.c.id).order_by(events.c.id)):
        connection.execute(
            events.update()
            .where(events.c.id == event_id)
            .values(event_code=f"EVT-{event_id:08d}")
        )
    op.alter_column("events", "event_code", nullable=False)
    op.create_unique_constraint("uq_events_event_code", "events", ["event_code"])


def downgrade() -> None:
    op.drop_constraint("uq_events_event_code", "events", type_="unique")
    op.drop_column("events", "event_code")

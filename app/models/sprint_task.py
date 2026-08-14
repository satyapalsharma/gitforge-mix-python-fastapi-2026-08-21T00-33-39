from sqlalchemy import ForeignKey, PrimaryKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SprintTask(Base):
    __tablename__ = "sprint_tasks"

    sprint_id: Mapped[int] = mapped_column(ForeignKey("sprints.id"), nullable=False)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id"), nullable=False)

    __table_args__ = (
        PrimaryKeyConstraint("sprint_id", "task_id", name="pk_sprint_task"),
    )

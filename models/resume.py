from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    experience: Mapped[int] = mapped_column()
    skills: Mapped[str] = mapped_column()
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )  # При удалении юзера, его Resume тоже удаляется

    def to_dict(self):

        return {
            "id": self.id,
            "user_id": self.user_id,
            "skills": self.skills,
            "experience": self.experience,
        }
    # Обратная связь к пользователю:
    user: Mapped["User"] = relationship(
        "User",
        back_populates="resume",
        uselist=False,  # означает, что у Resume есть ровно один User, а не список
    )

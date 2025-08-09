from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Bio(Base):
    __tablename__ = "bios"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(Text)
    last_name: Mapped[str] = mapped_column(Text)
    age: Mapped[int] = mapped_column()
    about: Mapped[str] = mapped_column(Text, default="")
    is_employer: Mapped[bool] = mapped_column()
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )  # При удалении юзера, его Bio тоже удаляется

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "about": self.about,
            "age": self.age,
            "is_employer": self.is_employer
        }
    # Обратная связь к пользователю:
    user: Mapped["User"] = relationship(
        "User",
        back_populates="bio",
        uselist=False, # означает, что у Bio есть ровно один User, а не список
    )
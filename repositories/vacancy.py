from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Vacancy


class VacancyRepository:
    @staticmethod
    async def create_vacancy(db: AsyncSession, user_id: int, title: str = "", description: str = "") -> Vacancy:
        vacancy = Vacancy(user_id=user_id, title=title, description=description)
        db.add(vacancy)
        await db.commit()
        await db.refresh(vacancy)
        return vacancy

    @staticmethod
    async def get_vacancy_by_id(db: AsyncSession, vacancy_id: str) -> str | None:
        result = await db.execute(select(Vacancy).where(Vacancy.id == vacancy_id))
        return result.scalars().first().to_dict()

    @staticmethod
    async def get_vacancy_by_user_id(db: AsyncSession, user_id: int) -> Vacancy | None:
        result = await db.execute(select(Vacancy).where(Vacancy.user_id == user_id))
        return result.scalars().first().to_dict()

    @staticmethod
    async def get_vacancy_by_tg_id(db: AsyncSession, tg_id: int) -> str | None:
        result = await db.execute(select(Vacancy).where(Vacancy.user_id == tg_id))
        return result.scalars().first().to_dict()


    @staticmethod
    async def get_all_vacancy_by_tg_id(db: AsyncSession, tg_id: int) -> list :
        result = await db.execute(select(Vacancy).where(Vacancy.user_id == tg_id))
        results = result.scalars().all()
        results_all = []
        for i in results:
            results_all.append(i.to_dict())
        return results_all


    @staticmethod
    async def update_vacancy(db: AsyncSession, vacancy_id: int, title: str = "", description: str = "", is_active : bool = True) -> Vacancy | None:
        vacancy = (await db.execute(select(Vacancy).where(Vacancy.id == vacancy_id))).scalars().first()
        if vacancy:
            vacancy.title = title
            vacancy.description = description
            vacancy.is_active = is_active
            await db.commit()
            await db.refresh(vacancy)
        return vacancy

    @staticmethod
    async def delete_vacancy(db: AsyncSession, vacancy_id: int) -> None:
        vacancy = await VacancyRepository.get_vacancy_by_id(db, vacancy_id)
        if vacancy:
            await db.delete(vacancy)
            await db.commit()
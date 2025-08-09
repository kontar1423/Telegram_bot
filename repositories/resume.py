from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Resume

class ResumeRepository:

    @staticmethod
    async def create_resume(db: AsyncSession, user_id: int, experience: int = 0, skills: str = "") -> Resume:
        resume = Resume(user_id=user_id, experience=experience, skills=skills)
        db.add(resume)
        await db.commit()
        await db.refresh(resume)
        return resume

    @staticmethod
    async def get_resume_by_id(db: AsyncSession, resume_id: int) -> Resume | None:
        result = await db.execute(select(Resume).where(Resume.id == resume_id))
        return result.scalars().first()

    @staticmethod
    async def get_resume_by_user_id(db: AsyncSession, user_id: int) -> Resume | None:
        result = await db.execute(select(Resume).where(Resume.user_id == user_id))
        return result.scalars().first()

    @staticmethod
    async def get_resume_by_tg_id(db: AsyncSession, tg_id: int) -> Sequence[Resume] | None:
        result = await db.execute(select(Resume).where(Resume.user_id == tg_id))
        return result.scalars().first()

    @staticmethod
    async def get_all_resumes_by_tg_id(db: AsyncSession, tg_id: int) -> []:
        result = await db.execute(select(Resume).where(Resume.user_id == tg_id))
        results = result.scalars().all()
        results_all = []
        for i in results:
            results_all.append(i.to_dict())
        return results_all

    @staticmethod
    async def update_resume(db: AsyncSession, resume_id: int, experience: str = "", skills: str = ""):
        resume = (await db.execute(select(Resume).where(Resume.id == resume_id))).scalars().first()
        if resume:
            resume.experience = experience
            resume.skills = skills
            await db.commit()
            await db.refresh(resume)
        return resume

    @staticmethod
    async def delete_resume(db: AsyncSession, resume_id: int) -> None:
        resume = await ResumeRepository.get_resume_by_id(db, resume_id)
        if resume:
            await db.delete(resume)
            await db.commit()

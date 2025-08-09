from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from models import Bio


class BioRepository:

    @staticmethod
    async def create_bio(db: AsyncSession, user_id: int, about: str = "", first_name: str = "", last_name: str = "", is_employer : bool = True, age: int = 1) -> Bio:
        bio = Bio(user_id=user_id, first_name=first_name, last_name=last_name, about=about, is_employer=is_employer, age = age)
        db.add(bio)
        await db.commit()
        await db.refresh(bio)
        return bio

    @staticmethod
    async def get_bio_by_id(db: AsyncSession, bio_id: str) -> str | None:
        result = await db.execute(select(Bio).where(Bio.id == bio_id))
        return result.scalars().first().to_dict()

    @staticmethod
    async def get_bio_by_tg_id(db: AsyncSession, tg_id: int) -> str | None:

        result = await db.execute(select(Bio).where(Bio.user_id == tg_id))
        bios = result.scalars().first()
        # Преобразование списка объектов Bio в список словарей
        # Возврат результата в формате JSON
        return bios.to_dict()  # Преобразование в JSON с учётом русских символов и отступами


    @staticmethod
    async def update_bio(db: AsyncSession, bio_id: str, about: str, first_name: str, last_name: str, is_employer: bool, age: int):
        bio = await db.execute(select(Bio).where(Bio.id == bio_id))
        bio = bio.scalars().first()
        if bio:
            bio.about = about
            bio.first_name = first_name
            bio.last_name = last_name
            bio.is_employer = is_employer
            bio.age = age
            await db.commit()
            await db.refresh(bio)
        return bio

    @staticmethod
    async def delete_bio(db: AsyncSession, bio_id: int) -> None:
        bio = await BioRepository.get_bio_by_id(db, bio_id)
        if bio:
            await db.delete(bio)
            await db.commit()

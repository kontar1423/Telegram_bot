from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from utils.db_connector import async_session
from repositories import ResumeRepository
from keyboards import registered_user
router = Router(name=__name__)

class FSMEditResume(StatesGroup):
    waiting_for_experience = State()
    waiting_for_skills = State()


@router.callback_query(F.data == "edit_resume")
async def update_profile(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FSMEditResume.waiting_for_experience)
    await callback.message.answer("Пожалуйста, введи количество лет, которые ты работаешь в it(Пример: 2):", reply_markup=ReplyKeyboardRemove())

@router.message(FSMEditResume.waiting_for_experience)
async def process_experience(msg: Message, state: FSMContext):
    await state.update_data(experience=msg.text)
    await state.set_state(FSMEditResume.waiting_for_skills)
    await msg.answer("Теперь введи свои умения:")

@router.message(FSMEditResume.waiting_for_skills)
async def process_skills(msg: Message, state: FSMContext, session: async_session = None):
    await state.update_data(skills=msg.text)
    data = await state.get_data()
    experience = data.get("experience")
    skills = data.get("skills")
    await state.clear()

    try:
        if session is None:
            async with async_session() as session:
                resumes = (await ResumeRepository.get_resume_by_user_id(session, msg.from_user.id)).to_dict()
                if resumes:
                    resume_id = resumes['id']
                    await ResumeRepository.update_resume(session, resume_id=resume_id, skills=skills, experience=experience)
                    await session.commit()
                    await msg.answer("Профиль успешно обновлен!", reply_markup=registered_user)
                else:
                    await msg.answer("Профиль не найден. Пожалуйста, создайте профиль.",
                                     reply_markup=ReplyKeyboardRemove())
        else:
            resumes = await ResumeRepository.get_resume_by_user_id(session, msg.from_user.id)
            if resumes:
                resume_id = resumes[0]  # Assuming the Bio object has an 'id' attribute
                await ResumeRepository.update_resume(session, resume_id=resume_id, skills=skills, experience=experience)
                await session.commit()
                await msg.answer("Профиль успешно обновлен!", reply_markup=registered_user)
            else:
                await msg.answer("Профиль не найден. Пожалуйста, создайте профиль.", reply_markup=ReplyKeyboardRemove())
    except Exception as e:
        print(f"Error updating bio: {e}")
        await msg.answer("Произошла ошибка при обновлении профиля. Попробуйте позже.", reply_markup=registered_user)
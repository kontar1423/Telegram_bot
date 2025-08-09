from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery

from keyboards import registered_user, finder_reply, resume_reply
from repositories import ResumeRepository
from utils.db_connector import async_session

router = Router(name=__name__)

class FSMCreatingResume(StatesGroup):
    waiting_for_experience = State()
    waiting_for_skills = State()


@router.callback_query(F.data == 'create_resume')
async def create_resume(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Введи количество лет, которые ты работаешь в it(Пример: 2)",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    await callback.answer()
    # Переключаем FSMRegisterUser в waiting_for_title
    await state.set_state(FSMCreatingResume.waiting_for_experience)


# Если waiting_for_name и получено новое сообщение (пользователь ввел имя)
@router.message(FSMCreatingResume.waiting_for_experience)
async def adding_experience(msg: Message, state: FSMContext):
    # Запоминаем имя в storage
    if msg.text.isdigit():
        if int(msg.text) > -1 and int(msg.text) < 100:
            await state.update_data(experience=msg.text)
        else:
            await state.set_state(FSMCreatingResume.waiting_for_experience)
            await msg.answer(
                "Введи нормальное количество лет",
                reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
            )
            return
    else:
        await state.set_state(FSMCreatingResume.waiting_for_experience)
        await msg.answer(
            "Введи нормальное количество лет",
            reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
        )
        return
    # следующий шаг - ввод возраста
    await msg.answer(
        "Введи свои умения",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    # Переключаем FSMRegisterUser в waiting_for_age
    await state.set_state(FSMCreatingResume.waiting_for_skills)

@router.message(FSMCreatingResume.waiting_for_skills)
async def process_skills(msg: Message, state: FSMContext):
    # Запоминаем имя в storage
    await state.update_data(skills=msg.text)
    data = await state.get_data()
    async with async_session() as session:
        await ResumeRepository.create_resume(
            session,
            experience=data["experience"],
            skills=data["skills"],
            user_id=msg.from_user.id,
        )
        await session.commit()
        await msg.answer("Ты успешно создал резюме! Что хочешь сделать дальше?", reply_markup=registered_user)

class FSMViewOfResume(StatesGroup):
    waiting_for_number = State()

@router.callback_query(F.data == 'view_resumes')
async def view_resume(callback: CallbackQuery, state: FSMContext):
    async with async_session() as session:
        resumes = await ResumeRepository.get_all_resumes_by_tg_id(session, callback.from_user.id)
        await state.update_data(resumes=resumes)
        a = [i for i in range(1,(len(resumes)+1))]
        await callback.message.answer(
            f"Введи id резюме, который хочешь посмотреть\
            \n{a}",
        )
        await callback.answer()
        await state.set_state(FSMViewOfResume.waiting_for_number)
@router.message(FSMViewOfResume.waiting_for_number)
async def view_of_resume(msg: Message, state: FSMContext):
    try:
        number = int(msg.text)-1
        resume = await state.get_data()
        res = resume["resumes"][number]
        await msg.answer(
            f"Мой опыт в количестве лет: {res["experience"]}\
            \nМой опыт: {res["skills"]}",
            reply_markup=resume_reply,
        )
        await msg.answer("Что вы хотите сделать?", reply_markup=finder_reply)
        await msg.answer("😊😊", reply_markup=registered_user)
    except Exception:
        await state.set_state(FSMViewOfResume.waiting_for_number)
        await msg.answer("Введи число из списка!")
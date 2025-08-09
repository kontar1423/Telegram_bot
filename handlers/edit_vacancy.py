from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from utils.db_connector import async_session
from repositories import VacancyRepository
from keyboards import registered_user

router = Router(name=__name__)

class FSMEditVacancy(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_is_active = State()


@router.callback_query(F.data == "edit_vacancy")
async def update_profile(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FSMEditVacancy.waiting_for_title)
    await callback.message.answer("Пожалуйста, введите новое название вакансии:", reply_markup=ReplyKeyboardRemove())

@router.message(FSMEditVacancy.waiting_for_title)
async def process_title(msg: Message, state: FSMContext):
    await state.update_data(title=msg.text)
    await state.set_state(FSMEditVacancy.waiting_for_description)
    await msg.answer("Теперь введите новое описание вакансии:")

@router.message(FSMEditVacancy.waiting_for_description)
async def process_description(msg: Message, state: FSMContext):
    await state.update_data(description=msg.text)
    await state.set_state(FSMEditVacancy.waiting_for_is_active)
    await msg.answer("Активна ли вакансия(Ввести Да\Нет):")

@router.message(FSMEditVacancy.waiting_for_is_active)
async def process_is_active(msg: Message, state: FSMContext, session: async_session = None):
    if not msg.text == "Да" and not msg.text == "Нет":
        await msg.answer("Введи правильный ответ")
        return
    if msg.text == "Да":
        await state.update_data(is_active=True)
    else:
        await state.update_data(is_active=False)
    data = await state.get_data()
    title = data.get("title")
    description = data.get("description")
    is_active = data.get("is_active")
    await state.clear()

    try:
        if session is None:
            async with async_session() as session:
                vacancys = await VacancyRepository.get_vacancy_by_user_id(session, msg.from_user.id)
                if vacancys:
                    vacancy_id = vacancys['id']  # Assuming the Bio object has an 'id' attribute
                    await VacancyRepository.update_vacancy(session, vacancy_id, title=title, description=description, is_active=is_active)
                    await session.commit()
                    await msg.answer("Вакансия успешно обновлена!", reply_markup=registered_user)
                else:
                    await msg.answer("Вакансия не найдена. Пожалуйста, создайте вакансию.",
                                     reply_markup=ReplyKeyboardRemove())
        else:
            vacancys = await VacancyRepository.get_vacancy_by_user_id(session, msg.from_user.id)
            if vacancys:
                vacancy_id = vacancys['id']  # Assuming the Bio object has an 'id' attribute
                await VacancyRepository.update_vacancy(session, vacancy_id, title=title, description=description, is_active=is_active)
                await session.commit()
                await msg.answer("Вакансия успешно обновлена!", reply_markup=registered_user)
            else:
                await msg.answer("Вакансия не найдена. Пожалуйста, создайте вакансию.", reply_markup=ReplyKeyboardRemove())
    except Exception as e:
        print(f"Error updating bio: {e}")
        await msg.answer("Произошла ошибка при изменении вакансии. Попробуйте позже.", reply_markup=registered_user)

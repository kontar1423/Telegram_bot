from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from keyboards import registered_user, finder_worker_reply, vacancy_reply
from repositories.vacancy import VacancyRepository
from utils.db_connector import async_session

router = Router(name=__name__)

class FSMCreatingVacancy(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()

@router.callback_query(F.data == 'create_vacancy')
async def create_vacancy(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Введи название вакансии",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    await callback.answer()
    # Переключаем FSMRegisterUser в waiting_for_title
    await state.set_state(FSMCreatingVacancy.waiting_for_title)

# Если waiting_for_name и получено новое сообщение (пользователь ввел имя)
@router.message(FSMCreatingVacancy.waiting_for_title)
async def adding_title(msg: Message, state: FSMContext):
    # Запоминаем имя в storage
    await state.update_data(title=msg.text)
    # следующий шаг - ввод возраста
    await msg.answer(
        "Введи описание вакансии",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    # Переключаем FSMRegisterUser в waiting_for_age
    await state.set_state(FSMCreatingVacancy.waiting_for_description)

@router.message(FSMCreatingVacancy.waiting_for_description)
async def process_description(msg: Message, state: FSMContext):
    # Запоминаем имя в storage
    await state.update_data(description=msg.text)
    data = await state.get_data()
    async with async_session() as session:
        await VacancyRepository.create_vacancy(
            session,
            title=data["title"],
            description=data["description"],
            user_id=msg.from_user.id,
        )
        await session.commit()
        await msg.answer("Ты успешно создал вакансию! Что хочешь сделать дальше?", reply_markup=registered_user)

class FSMViewOfVacancy(StatesGroup):
    waiting_for_number = State()

@router.callback_query(F.data == 'view_vacancy')
async def view_vacancy(callback: CallbackQuery, state: FSMContext):
    async with async_session() as session:
        vacancies = await VacancyRepository.get_all_vacancy_by_tg_id(session, callback.from_user.id)
        await state.update_data(vacancies=vacancies)
        a = [i for i in range(1, len(vacancies)+1)]
        await callback.message.answer(
            f"Введи номер вакансии, которую хочешь посмотреть \
            \n{a}",
        )
        await callback.answer()
        await state.set_state(FSMViewOfVacancy.waiting_for_number)
@router.message(FSMViewOfVacancy.waiting_for_number)
async def view_of_vacancy(msg: Message, state: FSMContext):
    try:
        number = int(msg.text) - 1
        vacancy = await state.get_data()
        vac = vacancy["vacancies"][number]
        await msg.answer(
            f"Название вакансии: {vac["title"]}\
                \nОписание вакансии: {vac["description"]}\
                \nАктивна ли вакансия: {vac["is_active"]}",
            reply_markup=vacancy_reply,
        )
        await msg.answer("Что вы хотите сделать?", reply_markup=finder_worker_reply)
    except Exception:
        await state.set_state(FSMViewOfVacancy.waiting_for_number)
        await msg.answer("Введи число из списка!")

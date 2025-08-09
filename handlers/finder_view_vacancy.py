from fileinput import close
from webbrowser import Error
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ParseMode
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from sqlalchemy.util import await_only
from keyboards import registered_user, finder_worker_reply, finder_reply, next_previous_page, next_page
from models import Vacancy
from repositories import UserRepository, BioRepository
from repositories.vacancy import VacancyRepository
from utils.db_connector import async_session

router = Router(name=__name__)


def to_dict(self):
    return {
        "id": self.id,
        "tg_id": self.tg_id,
        "tg_username": self.tg_username,
        "created_at": self.created_at,
    }

class FSMViewFinderVacancy(StatesGroup):
    waiting_for_number = State()

@router.callback_query(F.data == 'view_finder_vacancy')
async def view_vacancy(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Введи номер страницы которую хочешь посмотреть",
    )
    await callback.answer()
    # Переключаем FSMRegisterUser в waiting_for_title
    await state.set_state(FSMViewFinderVacancy.waiting_for_number)

# Если waiting_for_name и получено новое сообщение (пользователь ввел имя)
@router.message(FSMViewFinderVacancy.waiting_for_number)
async def viewpagevacancy(msg: Message, state: FSMContext):
    async with async_session() as session:
        if int(msg.text) - 1 == 0:
            vacancies = []
            for i in range(5*(int(msg.text)-1)+1, 5*int(msg.text)+1):
                try:
                    vacancies.append(await VacancyRepository.get_vacancy_by_id(session, i))
                except Exception:
                    pass
            if len(vacancies) == 0:
                await msg.answer(
                    f'<b>Страница: {msg.text}</b>\
                       \n\nВакансии на текущей странице не найдены', parse_mode=ParseMode.HTML,
                    reply_markup=next_page

                )
                await state.update_data(page=msg.text)
                return
            message = (f"<b>Страница: {msg.text}</b>\
                       \n\n")
            for vac in vacancies:
                author = await UserRepository.get_user_by_tg_id(session, vac["user_id"])
                username = (author.to_dict())["tg_username"]
                message += f"<b>{vac["title"]}</b>\
                    \n{vac["description"]}\
                    \nАвтор: @{username}\
                    \n\n"
            await state.update_data(page = msg.text)
            await msg.answer(
                message, parse_mode=ParseMode.HTML,
                reply_markup=next_page,
            )
        else:
            vacancies = []
            for i in range(5 * (int(msg.text) - 1) + 1, 5 * int(msg.text) + 1):
                try:
                    vacancies.append(await VacancyRepository.get_vacancy_by_id(session, i))
                except Exception:
                    pass
            if len(vacancies) == 0:
                await msg.answer(
                    f'<b>Страница: {msg.text}</b>\
                                   \n\nВакансии на текущей странице не найдены', parse_mode=ParseMode.HTML,
                    reply_markup=next_previous_page

                )
                await state.update_data(page=msg.text)
                return
            message = (f"<b>Страница: {msg.text}</b>\
                                   \n\n")
            for vac in vacancies:
                author = await UserRepository.get_user_by_tg_id(session, vac["user_id"])
                username = (author.to_dict())["tg_username"]
                message += f"<b>{vac["title"]}</b>\
                                \n{vac["description"]}\
                                \nАвтор: @{username}\
                                \n\n"
            await state.update_data(page=msg.text)
            await msg.answer(
                message, parse_mode=ParseMode.HTML,
                reply_markup=next_previous_page,
            )
@router.callback_query(F.data == 'previous_page')
async def view_vacancy(callback: CallbackQuery ,state):
    page = int((await state.get_data())["page"])-1
    await state.update_data(page=page)
    if page-1 == 0:
        async with async_session() as session:
            vacancies = []
            for i in range(5 * (int(page) - 1) + 1, 5 * int(page) + 1):
                try:
                    vacancies.append(await VacancyRepository.get_vacancy_by_id(session, i))
                except Exception:
                    pass
            if len(vacancies) == 0:
                await callback.message.edit_text(
                    f'<b>Страница: {page}</b>\
                            \n\nВакансии на текущей странице не найдены', parse_mode=ParseMode.HTML,
                    reply_markup=next_page
                )
                return
            message = (f"<b>Страница: {page}</b>\
                            \n\n")
            for vac in vacancies:
                author = await UserRepository.get_user_by_tg_id(session, vac["user_id"])
                username = (author.to_dict())["tg_username"]
                message += f"<b>{vac["title"]}</b>\
                         \n{vac["description"]}\
                         \nАвтор: @{username}\
                         \n\n"
            await state.update_data(page=page)
            await callback.message.edit_text(
                message, parse_mode=ParseMode.HTML,
                reply_markup=next_page,
            )
            await callback.answer()
    else:
        async with async_session() as session:
            vacancies = []
            for i in range(5 * (int(page) - 1) + 1, 5 * int(page) + 1):
                try:
                    vacancies.append(await VacancyRepository.get_vacancy_by_id(session, i))
                except Exception:
                    pass
            if len(vacancies) == 0:
                await callback.message.edit_text(
                    f'<b>Страница: {page}</b>\
                          \n\nВакансии на текущей странице не найдены', parse_mode=ParseMode.HTML,
                    reply_markup=next_previous_page
                )
                return
            message = (f"<b>Страница: {page}</b>\
                          \n\n")
            for vac in vacancies:
                author = await UserRepository.get_user_by_tg_id(session, vac["user_id"])
                username = (author.to_dict())["tg_username"]
                message += f"<b>{vac["title"]}</b>\
                       \n{vac["description"]}\
                       \nАвтор: @{username}\
                       \n\n"
            await state.update_data(page=page)
            await callback.message.edit_text(
                message, parse_mode=ParseMode.HTML,
                reply_markup=next_previous_page,
            )
            await callback.answer()


@router.callback_query(F.data == 'next_page')
async def view_vacancy(callback: CallbackQuery ,state):
    page = int((await state.get_data())["page"])+1
    await state.update_data(page = page)
    async with async_session() as session:
        vacancies = []
        for i in range(5 * (int(page) - 1) + 1, 5 * int(page) + 1):
            try:
                vacancies.append(await VacancyRepository.get_vacancy_by_id(session, i))
            except Exception:
                pass
        if len(vacancies) == 0:
            await callback.message.edit_text(
                f'<b>Страница: {page}</b>\
                      \n\nВакансии на текущей странице не найдены', parse_mode=ParseMode.HTML,
                reply_markup=next_previous_page
            )
            return
        message = (f"<b>Страница: {page}</b>\
                      \n\n")
        for vac in vacancies:
            author = await UserRepository.get_user_by_tg_id(session, vac["user_id"])
            username = (author.to_dict())["tg_username"]
            message += f"<b>{vac["title"]}</b>\
                   \n{vac["description"]}\
                   \nАвтор: @{username}\
                   \n\n"
        await state.update_data(page=page)
        await callback.message.edit_text(
            message, parse_mode=ParseMode.HTML,
            reply_markup=next_previous_page,
        )
        await callback.answer()


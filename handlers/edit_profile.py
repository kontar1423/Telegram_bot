from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from utils.db_connector import async_session
from repositories import BioRepository
from keyboards import registered_user

router = Router(name=__name__)

class FSMEditProfile(StatesGroup):
    waiting_for_first_name = State()  # ожидаем имя пользователя
    waiting_for_last_name = State()
    waiting_for_age = State()  # ожидаем возраст пользователя
    waiting_for_is_employer = State()
    waiting_for_about = State()

@router.callback_query(F.data == "edit_profile")
async def update_profile(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FSMEditProfile.waiting_for_first_name)
    await callback.message.answer("Пожалуйста, введите ваше новое имя:", reply_markup=ReplyKeyboardRemove())

@router.message(FSMEditProfile.waiting_for_first_name)
async def process_first_name(msg: Message, state: FSMContext):
    await state.update_data(first_name=msg.text)
    await state.set_state(FSMEditProfile.waiting_for_last_name)
    await msg.answer("Теперь введите вашу новую фамилию:")

@router.message(FSMEditProfile.waiting_for_last_name)
async def process_last_name(msg: Message, state: FSMContext):
    await state.update_data(last_name=msg.text)
    await state.set_state(FSMEditProfile.waiting_for_age)
    await msg.answer("Введите ваш новый возраст:")

@router.message(FSMEditProfile.waiting_for_age)
async def process_age(msg: Message, state: FSMContext):
    if not msg.text.isdigit():
        await msg.answer("Пожалуйста, введите возраст цифрами.")
        return

    await state.update_data(age=int(msg.text))
    await state.set_state(FSMEditProfile.waiting_for_is_employer)
    await msg.answer("Ты работодатель? Ответь Да/Нет")

@router.message(FSMEditProfile.waiting_for_is_employer)
async def process_age(msg: Message, state: FSMContext):
    if not msg.text == "Да" and not msg.text == "Нет":
        await msg.answer("Введи правильный ответ")
        return
    if msg.text == "Да":
        await state.update_data(is_employer=True)
    else:
        await state.update_data(is_employer=False)
    await state.set_state(FSMEditProfile.waiting_for_about)
    await msg.answer("Напишите немного о себе:")

@router.message(FSMEditProfile.waiting_for_about)
async def process_about(msg: Message, state: FSMContext, session: async_session = None):
    await state.update_data(about=msg.text)
    data = await state.get_data()
    first_name = data.get("first_name")
    last_name = data.get("last_name")
    age = data.get("age")
    about = data.get("about", "")
    is_employer = data.get("is_employer")
    await state.clear()

    try:
        if session is None:
            async with async_session() as session:
                bios = await BioRepository.get_bio_by_tg_id(session, msg.from_user.id)
                if bios:
                    bio_id = bios['id']  # Assuming the Bio object has an 'id' attribute
                    await BioRepository.update_bio(session, bio_id=bio_id, first_name=first_name, last_name=last_name,
                                                   about=about, is_employer=is_employer, age=age)
                    await session.commit()
                    await msg.answer("Профиль успешно обновлен!", reply_markup=registered_user)
                else:
                    await msg.answer("Профиль не найден. Пожалуйста, создайте профиль.",
                                     reply_markup=ReplyKeyboardRemove())
        else:
            bios = await BioRepository.get_bio_by_tg_id(session, msg.from_user.id)
            if bios:
                bio_id = bios[0]  # Assuming the Bio object has an 'id' attribute
                await BioRepository.update_bio(session, bio_id, about, first_name, last_name, is_employer, age)
                await session.commit()
                await msg.answer("Профиль успешно обновлен!", reply_markup=registered_user)
            else:
                await msg.answer("Профиль не найден. Пожалуйста, создайте профиль.", reply_markup=ReplyKeyboardRemove())
    except Exception as e:
        print(f"Error updating bio: {e}")
        await msg.answer("Произошла ошибка при обновлении профиля. Попробуйте позже.", reply_markup=registered_user)
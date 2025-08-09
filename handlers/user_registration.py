from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove

from keyboards import registered_user
from repositories import UserRepository, BioRepository
from utils.db_connector import async_session

router = Router(name=__name__)


class FSMRegisterUser(StatesGroup):
    waiting_for_first_name = State()  # ожидаем имя пользователя
    waiting_for_last_name = State()
    waiting_for_age = State() # ожидаем возраст пользователя
    waiting_for_is_employer = State()
    waiting_for_bio = State()  # ожидаем био пользователя

    registered = State()  # пользователь зарегистрирован

    # storage - pltcm мы будем хранить данные пользователя перед записью в БД
    # name: str
    # age: int
    # bio: str


# Ждем текст "Зарегистрироваться"
@router.message(
    F.text.lower().endswith("зарегистрироваться")
)  # так как добавили эмодзи
async def register(msg: Message, state: FSMContext):
    # Проверяем наличие регистрации в БД
    async with async_session() as session:
        user = await UserRepository.get_user_by_tg_id(session, msg.from_user.id)
        if user:
            await msg.answer("Ты уже зарегистрирован.")
            await state.set_state(FSMRegisterUser.registered)
        else:  # Если пользователь не зарегистрирован, то начинаем регистрацию
            # следующий шаг - ввод имени
            await msg.answer(
                "Как тебя зовут?",
                reply_markup=ReplyKeyboardRemove(
                    remove_keyboard=True
                ),  # убираем прошлую клавиатуру
            )
            # Переключаем FSMRegisterUser в waiting_for_name
            await state.set_state(FSMRegisterUser.waiting_for_first_name)


# Если waiting_for_name и получено новое сообщение (пользователь ввел имя)
@router.message(FSMRegisterUser.waiting_for_first_name)
async def process_first_name(msg: Message, state: FSMContext):
    # Запоминаем имя в storage
    await state.update_data(first_name=msg.text)
    # следующий шаг - ввод возраста
    await msg.answer(
        "Какая твоя фамилия?",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    # Переключаем FSMRegisterUser в waiting_for_age
    await state.set_state(FSMRegisterUser.waiting_for_last_name)

@router.message(FSMRegisterUser.waiting_for_last_name)
async def process_last_name(msg: Message, state: FSMContext):
    # Запоминаем имя в storage
    await state.update_data(last_name=msg.text)
    await msg.answer(
        "Сколько тебе лет?",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    # Переключаем FSMRegisterUser в waiting_for_age
    await state.set_state(FSMRegisterUser.waiting_for_age)

# Если waiting_for_age и получено новое сообщение (пользователь ввел возраст)
@router.message(FSMRegisterUser.waiting_for_age)
async def process_age(msg: Message, state: FSMContext):
    # Проверяем, что возраст - число от 1 до 120
    if not msg.text.isdigit() or not 0 < int(msg.text) <= 120:
        await msg.answer("Введи корректный возраст!")
        return
    # Запоминаем возраст в storage
    await state.update_data(age=int(msg.text))
    # следующий шаг - ввод биографии
    await msg.answer(
        "Ты работодатель? Ответь Да/Нет",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    # Переключаем FSMRegisterUser в waiting_for_is_employer
    await state.set_state(FSMRegisterUser.waiting_for_is_employer)
@router.message(FSMRegisterUser.waiting_for_is_employer)
async def process_age(msg: Message, state: FSMContext):
    # Проверяем, что возраст - число от 1 до 120
    if not msg.text == "Да" and not msg.text == "Нет":
        await msg.answer("Введи правильный ответ")
        return
    # Запоминаем возраст в storage
    if msg.text == "Да":
        await state.update_data(is_employer=True)
    else:
        await state.update_data(is_employer=False)
    # следующий шаг - ввод биографии
    await msg.answer(
        f"Отлично, {(await state.get_data())['first_name']}! \
        Расскажи о себе что-нибудь интересное:",
        reply_markup=ReplyKeyboardRemove(remove_keyboard=True),
    )
    # Переключаем FSMRegisterUser в waiting_for_bio
    await state.set_state(FSMRegisterUser.waiting_for_bio)
# Если waiting_for_bio и получено новое сообщение (пользователь ввел биографию)
@router.message(FSMRegisterUser.waiting_for_bio)
async def process_bio(msg: Message, state: FSMContext):
    # запоминаем биографию в storage
    await state.update_data(bio=msg.text)

    # извлекаем все данные из storage и создаем нового пользователя в БД
    data = await state.get_data()
    async with async_session() as session:
        user = await UserRepository.create_user(
            session,
            tg_username=msg.from_user.username,
            tg_id=msg.from_user.id,
        )

        await BioRepository.create_bio(
            session,
            about = data["bio"],
            first_name = data["first_name"],
            last_name=data["last_name"],
            age = data["age"],
            user_id= msg.from_user.id,
            is_employer=data["is_employer"]
        )
        await session.commit()

    await msg.answer("Ты успешно зарегистрирован!")
    await msg.answer("Привет! 👋 Я бот для поиска работы и стажировок для студентов и выпускников.\n\n"        "Я помогаю:\n"
        "- 🎓 Студентам и выпускникам: размещать резюме и находить подходящие вакансии.\n"        "- 💼 Работодателям: публиковать вакансии и находить талантливых кандидатов.\n\n"
 "Чтобы получить доступ к следующим функциям, вам требуется зарегистрироваться.\n" "Это можно сделать с помощью кнопки 📝 Зарегистрироваться в меню.\n"
        "Что вы хотите сделать?\n"        "1. Разместить резюме (для студентов/выпускников)\n"
        "2. Найти вакансии (для студентов/выпускников)\n"        "3. Разместить вакансию (для работодателей)\n\n"
        "Выберите пункт меню или введите команду:\n"        "/resume - Разместить резюме\n"
        "/vacancies - Найти вакансии\n"        "/post_vacancy - Разместить вакансию\n\n"
        "Если вам нужна помощь, используйте /help.", reply_markup=registered_user)
    # Переключаем FSMRegisterUser в registered
    await state.set_state(FSMRegisterUser.registered)


@router.message(FSMRegisterUser.registered)
async def registered(msg: Message, state: FSMContext):
    await msg.answer("Ты уже зарегистрирован.")

    await state.clear()
    await state.set_state(FSMRegisterUser.registered)

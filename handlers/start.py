from aiogram import F, Router
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import Command
from keyboards import register_kb
from keyboards.keyboards import registered_user, finder_reply,finder_worker_reply, profile_reply
from repositories import UserRepository, BioRepository
from utils.db_connector import async_session

router = Router(name=__name__)

@router.callback_query(F.data == 'cmd_start2')
async def cmd_start2(callback: CallbackQuery):
    await callback.message.answer("Что вы хотите сделать?", reply_markup=registered_user)
    await callback.answer()

@router.message(Command("start"))
async def cmd_start(msg: Message):
    async with async_session() as session:
        user = await UserRepository.get_user_by_tg_id(session, msg.from_user.id)
        if user:
            await msg.answer("Привет! 👋 Я бот для поиска работы и стажировок для студентов и выпускников.\n\n"        "Я помогаю:\n"
        "- 🎓 Студентам и выпускникам: размещать резюме и находить подходящие вакансии.\n"        "- 💼 Работодателям: публиковать вакансии и находить талантливых кандидатов.\n"
        "Что вы хотите сделать?\n"        "1. Разместить резюме (для студентов/выпускников)\n"
        "2. Найти вакансии (для студентов/выпускников)\n"        "3. Разместить вакансию (для работодателей)\n\n"
        "Выберите пункт меню или введите команду:\n"        "/employees - Чтобы разместить резюме/Найти вакансии\n"
        "/employers - Разместить вакансию/Посмотреть заявки\n\n"
        "Если вам нужна помощь, используйте /help.", reply_markup=registered_user)
        else:
            await msg.answer(
            "Привет! 👋 Я бот для поиска работы и стажировок для студентов и выпускников.\n\n"        "Я помогаю:\n"
        "- 🎓 Студентам и выпускникам: размещать резюме и находить подходящие вакансии.\n"        "- 💼 Работодателям: публиковать вакансии и находить талантливых кандидатов.\n\n"
 "Чтобы получить доступ к следующим функциям, вам требуется зарегистрироваться.\n" "Это можно сделать с помощью кнопки 📝 Зарегистрироваться в меню.\n"
        "Что вы хотите сделать?\n"        "1. Разместить резюме (для студентов/выпускников)\n"
        "2. Найти вакансии (для студентов/выпускников)\n"        "3. Разместить вакансию (для работодателей)\n\n"
        "Если вам нужна помощь, используйте /help.", reply_markup=register_kb
            )

@router.message(Command("help"))
@router.message(F.text.lower().endswith("помощь"))
async def cmd_help(msg: Message):
    async with async_session() as session:
        user = await UserRepository.get_user_by_tg_id(session, msg.from_user.id)
        if user:
            await msg.answer(
                """
  Помощь / Help  

Этот бот соединяет студентов и выпускников с работодателями, предлагающими работу и стажировки.

  Основные возможности:  

    Для студентов и выпускников:
        -Размещение резюме, чтобы вас могли найти работодатели.
        -Поиск вакансий и стажировок по различным критериям.
        
    Работодателям:
        -Публикация вакансий для привлечения талантливых кандидатов.
        -Поиск резюме студентов и выпускников.

  Команды бота:  

/start - Начать работу с ботом и увидеть главное меню.
/help - Показать это справочное сообщение.

  Как использовать бота:  

1.    Если вы студент или выпускник:  
        Начните с создания резюме. Следуйте инструкциям, чтобы ввести информацию о себе. Регулярно обновляйте свое резюме, чтобы оно оставалось актуальным.

2.    Если вы работодатель:  
        Разместите новую вакансию. Предоставьте как можно больше информации о позиции, включая описание компании, требования к кандидату и условия работы.
        Просматривайте резюме студентов и выпускников, чтобы найти подходящих кандидатов. Используйте фильтры для поиска кандидатов с определенными навыками и опытом.
        Управляйте своими вакансиями с помощью команд.

  Советы и рекомендации:  

    Укажите в резюме все свои навыки, опыт работы, образование и контактную информацию.
    При поиске вакансий используйте ключевые слова, соответствующие вашим интересам.
    Работодатели, давайте подробные описания вакансий, чтобы привлечь больше кандидатов.
    Не забывайте регулярно проверять бота на наличие новых вакансий и резюме.

  Контакты:  

Для получения дополнительной помощи или решения технических проблем, свяжитесь с нами по адресу support@gmail.com.

  Благодарим за использование нашего бота! ❤️
    """
            )
        else:
            await msg.answer(
            "Я могу зарегистрировать тебя. "
            "Для регистрации введи /start"
            )
@router.message(Command("employees"))
@router.message(F.text.lower().endswith("соискателю"))
async def finder_func(msg: Message):
    await msg.answer("Ищите работу?", reply_markup=finder_reply)

@router.message(Command("employers"))
@router.message(F.text.lower().endswith("работодателю"))
async def finder_func(msg: Message):
    await msg.answer("Ищите работника?", reply_markup=finder_worker_reply)

@router.message(Command("profile"))
@router.message(F.text.lower().endswith("профиль"))
async def profile(msg: Message):
    async with async_session() as session:
        bio = await BioRepository.get_bio_by_tg_id(session, msg.from_user.id)
        fn = bio["first_name"]
        ln = bio["last_name"]
        age = bio["age"]
        about = bio["about"]
        Who_are_you = ""
        if bio["is_employer"] == True:
            Who_are_you = "работодатель"
        else:
            Who_are_you = "соискатель"
        await msg.answer(
            f"Имя: {fn} \
        \n\nФамилия: {ln} \
        \n\nВозраст: {age} \
        \n\nО себе: {about} \
        \n\nТы: {Who_are_you}",
        reply_markup=profile_reply,
        )

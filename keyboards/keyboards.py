from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, Message


register_kb = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📝 Зарегистрироваться"),
            KeyboardButton(text="❔ Помощь"),
        ]
    ],
    resize_keyboard=True,
)  # resize_keyboard=True - кнопки будут подстраиваться под размер экрана
registered_user = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Работодателю"),
            KeyboardButton(text="Соискателю"),
        ],
        [
            KeyboardButton(text="Профиль"),
        ],
        [
            KeyboardButton(text="❔ Помощь")
        ]
    ],resize_keyboard=True
)
finder_reply = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Создать резюме",callback_data='create_resume'),
            InlineKeyboardButton(text="Посмотреть свои резюме",callback_data='view_resumes'),
        ],
        [
            InlineKeyboardButton(text="Рекомендации",callback_data='view_finder_vacancy'),
        ],
        [
            InlineKeyboardButton(text="Назад",callback_data="cmd_start2")
        ]
    ]
)
finder_worker_reply = InlineKeyboardMarkup(
    inline_keyboard=[
        [

            InlineKeyboardButton(text="Создать вакансию",callback_data="create_vacancy"),
        InlineKeyboardButton(text="Посмотреть свои вакансии",callback_data='view_vacancy')
        ],
        [
            InlineKeyboardButton(text="Назад",callback_data="cmd_start2")
        ]
    ]
)
reply_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="❔ Помощь")]], resize_keyboard=True
)
next_previous_page = InlineKeyboardMarkup(
    inline_keyboard = [
    [
        InlineKeyboardButton(text="Предыдущая страница", callback_data="previous_page"),
        InlineKeyboardButton(text="Следующая страница", callback_data="next_page"),
    ]
    ]
)
profile_reply = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Изменить информацию", callback_data="edit_profile"),
        ],
    ]
)

vacancy_reply = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Изменить информацию", callback_data="edit_vacancy"),
        ],
    ]
)

resume_reply = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Изменить информацию", callback_data="edit_resume"),
        ],
    ]
)
next_previous_page = InlineKeyboardMarkup(
    inline_keyboard = [
    [
        InlineKeyboardButton(text="Предыдущая страница", callback_data="previous_page"),
        InlineKeyboardButton(text="Следующая страница", callback_data="next_page"),
    ]
    ]
)
next_page = InlineKeyboardMarkup(
    inline_keyboard = [
    [
        InlineKeyboardButton(text="Следующая страница", callback_data="next_page"),
    ]
    ]
)
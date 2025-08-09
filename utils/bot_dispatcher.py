from aiogram import Dispatcher

import handlers as h


def create_dispatcher():
    dp = Dispatcher()
    dp.include_router(h.start)
    dp.include_router(h.user_registration)
    dp.include_router(h.create_resume)
    dp.include_router(h.edit_resume)
    dp.include_router(h.create_vacancy)
    dp.include_router(h.finder_view_vacancy)
    dp.include_router(h.edit_profile)
    dp.include_router(h.edit_vacancy)
    dp.include_router(h.echo)
    return dp

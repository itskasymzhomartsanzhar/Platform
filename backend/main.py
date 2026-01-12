import asyncio
import logging
from os import getenv, environ

import django

environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'
django.setup()
from aiogram import Dispatcher, Bot
from aiogram.types import BotCommandScopeAllPrivateChats
from aiogram.client.bot import DefaultBotProperties
from aiogram.enums import ParseMode

from django.shortcuts import get_object_or_404
from rest_framework import status  # type: ignore
from aiogram.types import LabeledPrice
from asgiref.sync import sync_to_async

from aiogram.utils.deep_linking import decode_payload
from aiogram import Router, F
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import LabeledPrice, PreCheckoutQuery, SuccessfulPayment, ContentType
from aiogram.utils.i18n import gettext as _
from aiogram import Bot
from aiogram.methods.get_user_profile_photos import GetUserProfilePhotos
from aiogram.client.bot import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import Message, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton,WebAppInfo
from asgiref.sync import sync_to_async
import django.contrib
from django.db.models import Sum
from aiogram.types import URLInputFile

from datetime import datetime
from os import getenv, environ
from random import randint


user_router = Router()

@user_router.message(CommandStart(deep_link=True))
async def handler(message: Message, command: CommandObject):
    args = command.args
    payload = decode_payload(args)
    if payload == "createweb":
        from api.models import User, TelegramAuthCode
        from django.utils import timezone
        from datetime import timedelta
        import random
        import string

        telegram_id = message.from_user.id
        user_first_name = message.from_user.first_name or "Пользователь"

        # Проверяем, существует ли пользователь
        user = await sync_to_async(User.objects.filter(telegram_id=telegram_id).first)()

        # Деактивируем все старые неиспользованные коды для этого Telegram ID
        await sync_to_async(
            TelegramAuthCode.objects.filter(
                telegram_id=telegram_id,
                is_used=False
            ).update
        )(is_used=True)

        # Генерируем уникальный 6-значный код
        while True:
            code = ''.join(random.choices(string.digits, k=6))
            exists = await sync_to_async(
                TelegramAuthCode.objects.filter(code=code, is_used=False).exists
            )()
            if not exists:
                break

        # Создаем код в БД (действителен 5 минут)
        expires_at = timezone.now() + timedelta(minutes=5)
        await sync_to_async(TelegramAuthCode.objects.create)(
            telegram_id=telegram_id,
            code=code,
            user=user,  # Может быть None для новых пользователей
            expires_at=expires_at
        )

        # Формируем сообщение в зависимости от того, зарегистрирован ли пользователь
        if user:
            message_text = (
                f"🔐 <b>Ваш код для входа на сайт:</b>\n\n"
                f"<pre><code>{code}</code></pre>\n\n"
                f"⏱ Код действителен <b>5 минут</b>\n"
                f"📝 Введите этот код на сайте для входа\n\n"
                f"⚠️ <b>Никому не передавайте этот код!</b>"
            )
        else:
            message_text = (
                f"🔐 <b>Ваш код для регистрации/входа:</b>\n\n"
                f"<pre><code>{code}</code></pre>\n\n"
                f"⏱ Код действителен <b>5 минут</b>\n"
                f"📝 Используйте этот код на сайте для регистрации или входа\n\n"
                f"⚠️ <b>Никому не передавайте этот код!</b>"
            )

        # Отправляем код пользователю
        await message.answer(message_text, parse_mode="HTML")

        status = "зарегистрированного" if user else "нового"
        print(f"[Bot] Deep link - Код {code} сгенерирован для {status} пользователя {user_first_name} (TG:{telegram_id})")


@user_router.message(Command("login"))
async def login_command(message: Message):
    """Команда /login для генерации кода входа/регистрации"""
    from api.models import User, TelegramAuthCode
    from django.utils import timezone
    from datetime import timedelta
    import random
    import string

    telegram_id = message.from_user.id
    user_first_name = message.from_user.first_name or "Пользователь"

    # Проверяем, существует ли пользователь
    user = await sync_to_async(User.objects.filter(telegram_id=telegram_id).first)()

    # Деактивируем все старые неиспользованные коды для этого Telegram ID
    await sync_to_async(
        TelegramAuthCode.objects.filter(
            telegram_id=telegram_id,
            is_used=False
        ).update
    )(is_used=True)

    # Генерируем уникальный 6-значный код
    while True:
        code = ''.join(random.choices(string.digits, k=6))
        exists = await sync_to_async(
            TelegramAuthCode.objects.filter(code=code, is_used=False).exists
        )()
        if not exists:
            break

    # Создаем код в БД (действителен 5 минут)
    expires_at = timezone.now() + timedelta(minutes=5)
    await sync_to_async(TelegramAuthCode.objects.create)(
        telegram_id=telegram_id,
        code=code,
        user=user,  # Может быть None для новых пользователей
        expires_at=expires_at
    )

    # Формируем сообщение в зависимости от того, зарегистрирован ли пользователь
    if user:
        message_text = (
            f"🔐 <b>Код для входа на сайт:</b>\n\n"
            f"<code>{code}</code>\n\n"
            f"⏱ Код действителен <b>5 минут</b>\n"
            f"📝 Введите этот код на сайте для входа\n\n"
            f"⚠️ <b>Никому не передавайте этот код!</b>"
        )
    else:
        message_text = (
            f"🔐 <b>Код для регистрации/входа:</b>\n\n"
            f"<code>{code}</code>\n\n"
            f"⏱ Код действителен <b>5 минут</b>\n"
            f"📝 Используйте этот код на сайте для регистрации или входа\n\n"
            f"⚠️ <b>Никому не передавайте этот код!</b>"
        )

    # Отправляем код пользователю
    await message.answer(message_text, parse_mode="HTML")

    status = "зарегистрированного" if user else "нового"
    print(f"[Bot] /login - Код {code} сгенерирован для {status} пользователя {user_first_name} (TG:{telegram_id})")


async def main():
    
    bot = Bot('7571723884:AAFuR1ct1yD23J3D5XOSxA5T9dv6dRDjr9M', default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_routers(user_router)

    await dp.start_polling(bot)





if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Завершение работы')





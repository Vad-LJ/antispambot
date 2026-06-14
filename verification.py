import asyncio

from aiogram import F
from aiogram import Router

from aiogram.filters import Command

from aiogram.types import (
    ChatMemberUpdated,
    CallbackQuery,
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from aiogram.enums import (
    ChatMemberStatus
)

from config import VERIFY_TIMEOUT

from storage import (
    add_verified_user
)

router = Router()

# Пользователи, ожидающие подтверждения
pending_users = {}


def verify_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Я человек",
                    callback_data="verify_user"
                )
            ]
        ]
    )


async def remove_user(
    bot,
    chat_id: int,
    user_id: int
):

    try:

        await bot.ban_chat_member(
            chat_id=chat_id,
            user_id=user_id
        )

        await bot.unban_chat_member(
            chat_id=chat_id,
            user_id=user_id
        )

    except Exception as e:

        print(
            f"[VERIFY REMOVE ERROR] {e}"
        )


async def verification_timer(
    bot,
    chat_id: int,
    user_id: int
):

    await asyncio.sleep(
        VERIFY_TIMEOUT
    )

    if user_id not in pending_users:
        return

    pending_users.pop(
        user_id,
        None
    )

    await remove_user(
        bot,
        chat_id,
        user_id
    )


@router.chat_member()
async def new_member(
    event: ChatMemberUpdated
):

    old_status = (
        event.old_chat_member.status
    )

    new_status = (
        event.new_chat_member.status
    )

    if not (
        old_status in [
            ChatMemberStatus.LEFT,
            ChatMemberStatus.KICKED
        ]
        and
        new_status
        ==
        ChatMemberStatus.MEMBER
    ):
        return

    user = (
        event.new_chat_member.user
    )

    msg = await event.bot.send_message(
        chat_id=event.chat.id,
        text=(
            f"Здравствуйте, "
            f"{user.full_name}.\n\n"
            f"Для подтверждения "
            f"нажмите кнопку "
            f"«Я человек» "
            f"или отправьте "
            f"команду /verify.\n\n"
            f"У вас есть "
            f"{VERIFY_TIMEOUT} секунд."
        ),
        reply_markup=verify_keyboard()
    )

    task = asyncio.create_task(
        verification_timer(
            event.bot,
            event.chat.id,
            user.id
        )
    )

    pending_users[user.id] = {

        "task": task,

        "message_id":
            msg.message_id,

        "chat_id":
            event.chat.id
    }


@router.callback_query(
    F.data == "verify_user"
)
async def verify_button(
    callback: CallbackQuery
):

    user_id = (
        callback.from_user.id
    )

    if user_id not in pending_users:

        await callback.answer(
            "Вы уже подтверждены."
        )

        return

    data = pending_users.pop(
        user_id
    )

    data["task"].cancel()

    await add_verified_user(
        user_id
    )

    try:

        await callback.bot.delete_message(
            chat_id=
                callback.message.chat.id,

            message_id=
                data["message_id"]
        )

    except:

        pass

    await callback.answer(
        "Подтверждение успешно."
    )

    await callback.message.answer(
        f"{callback.from_user.full_name}, "
        f"вы успешно прошли "
        f"верификацию."
    )


@router.message(
    Command("verify")
)
async def verify_command(
    message: Message
):

    user_id = (
        message.from_user.id
    )

    if user_id not in pending_users:

        await message.answer(
            "Вы уже подтверждены."
        )

        return

    data = pending_users.pop(
        user_id
    )

    data["task"].cancel()

    await add_verified_user(
        user_id
    )

    try:

        await message.bot.delete_message(
            chat_id=
                message.chat.id,

            message_id=
                data["message_id"]
        )

    except:

        pass

    await message.answer(
        "Верификация "
        "успешно пройдена."
    )
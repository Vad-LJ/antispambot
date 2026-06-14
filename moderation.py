from aiogram import Router
from aiogram import F
from aiogram.enums import ChatMemberStatus

from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from storage import (
    get_stop_words,
    is_verified,
    increment_stat,
    get_action_mode,
    is_llm_enabled
)

from llm import check_spam

router = Router()


def moderation_keyboard(
    user_id: int,
    message_id: int
):

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Удалить и забанить",
                    callback_data=(
                        f"spam_delete:"
                        f"{user_id}:"
                        f"{message_id}"
                    )
                ),
                InlineKeyboardButton(
                    text="Игнорировать",
                    callback_data=(
                        f"spam_ignore:"
                        f"{user_id}:"
                        f"{message_id}"
                    )
                )
            ]
        ]
    )


async def contains_stop_word(
    text: str
):

    words = await get_stop_words()

    text = text.lower()

    for word in words:

        if word.lower() in text:

            return True

    return False


@router.message(F.text)
async def moderate_message(
    message: Message
):

    
    if (
        message.text
        and
        message.text.startswith("/")
    ):
        return

    user_id = (
        message.from_user.id
    )

    
    if not await is_verified(
        user_id
    ):
        return

    await increment_stat(
        "messages_checked"
    )

    text = (
        message.text or ""
    )

    
    if not await contains_stop_word(
        text
    ):
        return

    spam_detected = True

    llm_enabled = (
        await is_llm_enabled()
    )

    
    if llm_enabled:

        spam_detected = (
            await check_spam(text)
        )

    if not spam_detected:
        return

    await increment_stat(
        "spam_detected"
    )

    mode = await get_action_mode()

    if mode == "delete":

        await delete_and_ban(
            message
        )

        return

    await notify_admins(
        message
    )


async def delete_and_ban(
    message: Message
):

    try:

        await message.delete()

    except Exception as e:

        print(
            f"[DELETE ERROR] {e}"
        )

    try:

        await message.bot.ban_chat_member(
            chat_id=
                message.chat.id,

            user_id=
                message.from_user.id
        )

    except Exception as e:

        print(
            f"[BAN ERROR] {e}"
        )


async def notify_admins(
    message: Message
):

    warning_text = (

        "Подозрение на спам\n\n"

        f"Пользователь: "
        f"{message.from_user.full_name}\n"

        f"ID: "
        f"{message.from_user.id}\n\n"

        "Требуется проверка "
        "администратора."
    )

    kwargs = {}

    if (
        message.message_thread_id
    ):

        kwargs[
            "message_thread_id"
        ] = (
            message.message_thread_id
        )

    await message.bot.send_message(

        chat_id=
            message.chat.id,

        text=
            warning_text,

        reply_to_message_id=
            message.message_id,

        reply_markup=
            moderation_keyboard(
                message.from_user.id,
                message.message_id
            ),

        **kwargs
    )




@router.callback_query(
    F.data.startswith("spam_delete:")
)
async def spam_delete(
    callback: CallbackQuery
):

    member = await callback.bot.get_chat_member(
        chat_id=callback.message.chat.id,
        user_id=callback.from_user.id
    )

    if member.status not in [
        ChatMemberStatus.ADMINISTRATOR,
        ChatMemberStatus.CREATOR
    ]:
        await callback.answer(
            "Только администратор может выполнять это действие.",
            show_alert=True
        )
        return

    data = callback.data.split(":")

    user_id = int(
        data[1]
    )

    try:

        await callback.bot.delete_message(
            chat_id=
                callback.message.chat.id,

            message_id=
                callback.message.reply_to_message.message_id
        )

    except:
        pass

    try:

        await callback.bot.ban_chat_member(
            chat_id=
                callback.message.chat.id,

            user_id=
                user_id
        )

    except:
        pass

    await callback.message.edit_text(
        "Пользователь "
        "заблокирован."
    )

    await callback.answer()


@router.callback_query(
    F.data.startswith("spam_ignore:")
)
async def spam_ignore(
    callback: CallbackQuery
):

    member = await callback.bot.get_chat_member(
        chat_id=callback.message.chat.id,
        user_id=callback.from_user.id
    )

    if member.status not in [
        ChatMemberStatus.ADMINISTRATOR,
        ChatMemberStatus.CREATOR
    ]:
        await callback.answer(
            "Только администратор может выполнять это действие.",
            show_alert=True
        )
        return

    await callback.message.edit_text(
        "Жалоба отклонена."
    )

    await callback.answer()
from aiogram import Router
from aiogram import F

from aiogram.filters import Command

from aiogram.types import (
    Message,
    CallbackQuery
)

from aiogram.enums import (
    ChatMemberStatus
)

from storage import (
    get_stop_words,
    add_stop_word,
    delete_stop_word,
    reset_stop_words,
    set_setting,
    get_action_mode,
    is_llm_enabled,
    get_stats
)

router = Router()




async def is_admin(message: Message):

    member = await message.bot.get_chat_member(
        chat_id=message.chat.id,
        user_id=message.from_user.id
    )

    return member.status in [
        ChatMemberStatus.ADMINISTRATOR,
        ChatMemberStatus.CREATOR
    ]


async def admin_only(message: Message):

    if not await is_admin(message):

        await message.answer(
            "Команда доступна только администраторам."
        )

        return False

    return True


def thread_kwargs(message: Message):

    if message.message_thread_id:

        return {
            "message_thread_id":
                message.message_thread_id
        }

    return {}




@router.message(Command("help"))
async def help_command(message: Message):

    text = """
 Команды бота

 Пользователи:
 
/verify  

 Администраторы:

/words  
/addword слово  
/delword слово  
/resetwords  

/llm_on 
/llm_off  
/llm_status  

/mode_delete
/mode_notify
/mode_status

/ban
/unban

/stats
"""

    await message.answer(
        text,
        **thread_kwargs(message)
    )


# -------------------------
# WORDS
# -------------------------

@router.message(Command("words"))
async def words_command(message: Message):

    if not await admin_only(message):
        return

    words = await get_stop_words()

    if not words:

        await message.answer(
            "Список пуст.",
            **thread_kwargs(message)
        )

        return

    text = "Стоп-слова:\n\n"

    text += "\n".join(
        f"• {word}"
        for word in words
    )

    await message.answer(
        text,
        **thread_kwargs(message)
    )


@router.message(Command("addword"))
async def add_word_command(message: Message):

    if not await admin_only(message):
        return

    args = message.text.split(maxsplit=1)

    if len(args) < 2:

        await message.answer(
            "Использование:\n/addword слово"
        )

        return

    word = args[1].strip().lower()

    await add_stop_word(word)

    await message.answer(
        f"Добавлено: {word}",
        **thread_kwargs(message)
    )


@router.message(Command("delword"))
async def del_word_command(message: Message):

    if not await admin_only(message):
        return

    args = message.text.split(maxsplit=1)

    if len(args) < 2:

        await message.answer(
            "Использование:\n/delword слово"
        )

        return

    word = args[1].strip().lower()

    await delete_stop_word(word)

    await message.answer(
        f"🗑 Удалено: {word}",
        **thread_kwargs(message)
    )


@router.message(Command("resetwords"))
async def reset_words_command(message: Message):

    if not await admin_only(message):
        return

    await reset_stop_words()

    await message.answer(
        "♻️ Список восстановлен.",
        **thread_kwargs(message)
    )




@router.message(Command("llm_on"))
async def llm_on(message: Message):

    if not await admin_only(message):
        return

    await set_setting(
        "llm_enabled",
        "1"
    )

    await message.answer(
        "LLM включена.",
        **thread_kwargs(message)
    )


@router.message(Command("llm_off"))
async def llm_off(message: Message):

    if not await admin_only(message):
        return

    await set_setting(
        "llm_enabled",
        "0"
    )

    await message.answer(
        "LLM отключена.",
        **thread_kwargs(message)
    )


@router.message(Command("llm_status"))
async def llm_status(message: Message):

    enabled = (
        await is_llm_enabled()
    )

    status = (
        "ВКЛЮЧЕНА"
        if enabled
        else "ОТКЛЮЧЕНА"
    )

    await message.answer(
        f"LLM: {status}",
        **thread_kwargs(message)
    )




@router.message(Command("mode_delete"))
async def mode_delete(message: Message):

    if not await admin_only(message):
        return

    await set_setting(
        "action_mode",
        "delete"
    )

    await message.answer(
        "Режим DELETE активирован.",
        **thread_kwargs(message)
    )


@router.message(Command("mode_notify"))
async def mode_notify(message: Message):

    if not await admin_only(message):
        return

    await set_setting(
        "action_mode",
        "notify"
    )

    await message.answer(
        "Режим NOTIFY активирован.",
        **thread_kwargs(message)
    )


@router.message(Command("mode_status"))
async def mode_status(message: Message):

    mode = await get_action_mode()

    await message.answer(
        f"Текущий режим: {mode}",
        **thread_kwargs(message)
    )




@router.message(Command("stats"))
async def stats_command(message: Message):

    if not await admin_only(message):
        return

    stats = await get_stats()

    text = f"""
 Статистика

Проверено сообщений:
{stats.get("messages_checked", 0)}

Обнаружено спама:
{stats.get("spam_detected", 0)}

Верифицировано пользователей:
{stats.get("verified_users", 0)}
"""

    await message.answer(
        text,
        **thread_kwargs(message)
    )




@router.message(Command("ban"))
async def ban_user(message: Message):

    if not await admin_only(message):
        return

    user_id = None

    if message.reply_to_message:

        user_id = (
            message.reply_to_message
            .from_user.id
        )

    else:

        args = message.text.split()

        if len(args) < 2:

            await message.answer(
                "Использование:\n"
                "/ban reply\n"
                "или\n"
                "/ban USER_ID"
            )

            return

        try:

            user_id = int(args[1])

        except:

            await message.answer(
                "Укажите ID пользователя."
            )

            return

    await message.bot.ban_chat_member(
        chat_id=message.chat.id,
        user_id=user_id
    )

    await message.answer(
        f"Пользователь "
        f"{user_id} заблокирован.",
        **thread_kwargs(message)
    )




@router.message(Command("unban"))
async def unban_user(message: Message):

    if not await admin_only(message):
        return

    args = message.text.split()

    if len(args) < 2:

        await message.answer(
            "Использование:\n"
            "/unban USER_ID"
        )

        return

    try:

        user_id = int(args[1])

    except:

        await message.answer(
            "Некорректный ID."
        )

        return

    await message.bot.unban_chat_member(
        chat_id=message.chat.id,
        user_id=user_id
    )

    await message.answer(
        f"Пользователь "
        f"{user_id} разблокирован.",
        **thread_kwargs(message)
    )
import asyncio

from openai import AsyncOpenAI

from config import (
    OPENAI_API_KEY,
    OPENAI_MODEL
)

client = AsyncOpenAI(
    api_key=OPENAI_API_KEY
)


SYSTEM_PROMPT = """
Ты система антиспам-модерации Telegram.

Твоя задача:
определить, является ли сообщение спамом,
мошенничеством,
навязчивой рекламой,
фишингом,
скамом,
или вредоносным контентом.

Ответь строго одним словом:

да
или

нет

Никаких объяснений.
"""


async def check_spam(
    text: str
) -> bool:

    try:

        response = await asyncio.wait_for(

            client.chat.completions.create(

                model=OPENAI_MODEL,

                temperature=0,

                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ]
            ),

            timeout=10
        )

        answer = (
            response
            .choices[0]
            .message.content
            .strip()
            .lower()
        )

        return answer.startswith("да")

    except Exception as e:

        print(
            f"[LLM ERROR] {e}"
        )

        return False
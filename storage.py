import aiosqlite

DB_NAME = "bot.db"

DEFAULT_WORDS = [
    "казино",
    "заработок онлайн",
    "биткоин",
    "бесплатно",
    "промокод",
    "скидки 90%",
    "переходи по ссылке",
    "инвестиции",
    "крипта",
    "займы"
]


async def init_db():

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        CREATE TABLE IF NOT EXISTS verified_users(
            user_id INTEGER PRIMARY KEY
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS stop_words(
            word TEXT PRIMARY KEY
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS settings(
            key TEXT PRIMARY KEY,
            value TEXT
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS stats(
            key TEXT PRIMARY KEY,
            value INTEGER
        )
        """)

        await db.commit()

        await initialize_defaults()


async def initialize_defaults():

    async with aiosqlite.connect(DB_NAME) as db:

        for word in DEFAULT_WORDS:

            await db.execute(
                """
                INSERT OR IGNORE INTO stop_words(word)
                VALUES(?)
                """,
                (word,)
            )

        await db.execute(
            """
            INSERT OR IGNORE INTO settings
            VALUES('llm_enabled','1')
            """
        )

        await db.execute(
            """
            INSERT OR IGNORE INTO settings
            VALUES('action_mode','delete')
            """
        )

        await db.execute(
            """
            INSERT OR IGNORE INTO stats
            VALUES('verified_users',0)
            """
        )

        await db.execute(
            """
            INSERT OR IGNORE INTO stats
            VALUES('spam_detected',0)
            """
        )

        await db.execute(
            """
            INSERT OR IGNORE INTO stats
            VALUES('messages_checked',0)
            """
        )

        await db.commit()



async def add_verified_user(user_id: int):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute(
            """
            INSERT OR IGNORE INTO verified_users
            VALUES(?)
            """,
            (user_id,)
        )

        await db.commit()

    await increment_stat("verified_users")


async def is_verified(user_id: int):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute(
            """
            SELECT user_id
            FROM verified_users
            WHERE user_id=?
            """,
            (user_id,)
        )

        row = await cursor.fetchone()

        return row is not None



async def get_stop_words():

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute(
            "SELECT word FROM stop_words"
        )

        rows = await cursor.fetchall()

        return [row[0] for row in rows]


async def add_stop_word(word: str):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute(
            """
            INSERT OR IGNORE INTO stop_words
            VALUES(?)
            """,
            (word.lower(),)
        )

        await db.commit()


async def delete_stop_word(word: str):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute(
            """
            DELETE FROM stop_words
            WHERE word=?
            """,
            (word.lower(),)
        )

        await db.commit()


async def reset_stop_words():

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute(
            "DELETE FROM stop_words"
        )

        for word in DEFAULT_WORDS:

            await db.execute(
                """
                INSERT INTO stop_words
                VALUES(?)
                """,
                (word,)
            )

        await db.commit()




async def get_setting(key: str):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute(
            """
            SELECT value
            FROM settings
            WHERE key=?
            """,
            (key,)
        )

        row = await cursor.fetchone()

        if row:
            return row[0]

        return None


async def set_setting(key: str, value: str):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute(
            """
            UPDATE settings
            SET value=?
            WHERE key=?
            """,
            (value, key)
        )

        await db.commit()


async def is_llm_enabled():

    value = await get_setting(
        "llm_enabled"
    )

    return value == "1"


async def get_action_mode():

    return await get_setting(
        "action_mode"
    )




async def increment_stat(key: str):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute(
            """
            UPDATE stats
            SET value=value+1
            WHERE key=?
            """,
            (key,)
        )

        await db.commit()


async def get_stats():

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute(
            """
            SELECT key,value
            FROM stats
            """
        )

        rows = await cursor.fetchall()

        return {
            key: value
            for key, value in rows
        }
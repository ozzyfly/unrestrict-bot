import asyncio

from telethon.sync import TelegramClient
from telethon.sessions import StringSession
import os
from dotenv import load_dotenv

load_dotenv()

API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')

client = TelegramClient(StringSession(), API_ID, API_HASH)


async def main():
    async with client:
        me = await client.get_me()
        print(f"\nYour user ID (for Saved Messages): {me.id}")
        print("\nYour session string:")
        print(StringSession.save(client.session))
        exit(0)


if __name__ == "__main__":
    asyncio.run(main())

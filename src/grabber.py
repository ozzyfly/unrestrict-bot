"""Grabs the content using a user account

This account may join the chat to be able to see the contents too
"""

import datetime

from telethon import TelegramClient, functions, types
from telethon.errors.rpcerrorlist import (
    ChannelPrivateError,
    FloodWaitError,
    UserAlreadyParticipantError,
)
from telethon.sessions import StringSession
from telethon.tl.custom.message import Message
import re
from telethon.tl.functions.messages import ImportChatInviteRequest
from telethon.tl.types import InputMessagesFilterPhotoVideo

import os
from dotenv import load_dotenv

load_dotenv()

API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
SESSION_STRING = os.getenv('SESSION_STRING')

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


async def get_public_chat_id_from_name(chat_name: str) -> int:
    return await client.get_peer_id(chat_name)


async def get_message_details(
    chat_id: str | int, message_id: str | int
) -> Message | None:
    try:
        return await client.get_messages(chat_id, ids=message_id)
    except (ValueError, ChannelPrivateError) as e:
        print(str(e))


async def join_channel_or_group(invite_link_hash: str) -> dict[str, str | bool]:
    try:
        updates = await client(ImportChatInviteRequest(invite_link_hash))
        chat_id = updates.chats[0].id
        await client.edit_folder(chat_id, 1)  # archive chat
        client(
            functions.account.UpdateNotifySettingsRequest(
                peer=chat_id,
                settings=types.InputPeerNotifySettings(
                    mute_until=datetime.datetime(2050, 12, 12)
                ),
            )
        )
        return {"error": False}
    except (UserAlreadyParticipantError, FloodWaitError) as e:
        return {"error": True, "message": str(e)}


async def get_chat_history(chat_id: str, min_id=0):
    # Resolve chat_id to an entity that Telethon accepts. Try several formats.
    entity = None
    try:
        entity = await client.get_entity(chat_id)
    except Exception:
        # Try extracting numeric id and search dialogs
        try:
            numeric = int(re.sub(r"\D", "", str(chat_id)))
        except Exception:
            numeric = None

        if numeric is not None:
            async for dialog in client.iter_dialogs(limit=1000):
                ent = dialog.entity
                ent_id = getattr(ent, "id", None)
                if ent_id is None:
                    continue
                # match either raw id or with/without -100 prefix
                if ent_id == numeric or ent_id == -numeric:
                    entity = ent
                    break

    if entity is None:
        raise ValueError(f"Cannot resolve chat entity for: {chat_id}")

    async for message in client.iter_messages(
        entity, reverse=True, filter=InputMessagesFilterPhotoVideo, min_id=min_id
    ):
        yield message

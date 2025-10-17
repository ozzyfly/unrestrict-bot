import json
import os
from asyncio import sleep

from telethon.errors.rpcbaseerrors import FloodError
from telethon.errors.rpcerrorlist import ChatForwardsRestrictedError

from src.grabber import client, get_chat_history

FROM = os.getenv("SOURCE_CHAT")
TO = os.getenv("DESTINATION_CHAT")
# Optional: start forwarding from a specific message id (inclusive).
# If set, the code will start from START_FROM_ID; to include message 2545,
# set START_FROM_ID=2545 in your .env. The iterator uses min_id (exclusive),
# so the implementation converts it to min_id = START_FROM_ID - 1 when needed.
try:
    START_FROM_ID = int(os.getenv("START_FROM_ID", "0"))
except ValueError:
    START_FROM_ID = 0

PREFIX = ""

def save_sent(sent: list):
    with open(f"{PREFIX}sent.json", "w") as f:
        json.dump(sent, f, ensure_ascii=False)


def load():
    try:
        with open(f"{PREFIX}sent.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


ALREADY_SENT: list = load()


async def forward_messages(messages):
    print(f"forwarding {len(messages)} messages")
    async def resolve_entity(peer):
        # try direct get_input_entity
        try:
            return await client.get_input_entity(peer)
        except Exception:
            pass

        # try 'me' or current user id
        try:
            me = await client.get_me()
            if str(peer) == str(me.id) or str(peer).lower() in ("me", "self"):
                return me
        except Exception:
            pass

        # try numeric match in dialogs
        try:
            numeric = int(str(peer))
        except Exception:
            numeric = None

        if numeric is not None:
            async for dialog in client.iter_dialogs(limit=1000):
                ent = dialog.entity
                ent_id = getattr(ent, "id", None)
                if ent_id is None:
                    continue
                if ent_id == numeric or ent_id == -numeric:
                    return ent

        raise ValueError(f"Cannot resolve entity for peer: {peer}")

    to_ent = None
    from_ent = None
    try:
        to_ent = await resolve_entity(TO)
    except Exception as e:
        print("Failed to resolve TO:", e)
        raise

    try:
        from_ent = await resolve_entity(FROM)
    except Exception as e:
        print("Failed to resolve FROM:", e)
        # allow forwarding using original FROM string as fallback
        from_ent = FROM

    for _ in range(2):
        try:
            await client.forward_messages(to_ent, messages, from_ent)
            ALREADY_SENT.extend(messages)
            save_sent(ALREADY_SENT)
            break
        except ChatForwardsRestrictedError as e:
            print('Forwarding restricted in source chat, falling back to download+send method')
            # fallback: download each message's media/text and re-send to destination
            for msg_id in messages:
                try:
                    msgs = await client.get_messages(from_ent, ids=msg_id)
                    if not msgs:
                        continue
                    m = msgs[0] if isinstance(msgs, list) else msgs
                    if m.media:
                        # send file (Telethon can accept message.media)
                        await client.send_file(to_ent, m.media, caption=m.text or m.message)
                    else:
                        # plain text
                        await client.send_message(to_ent, m.text or m.message or '')
                    ALREADY_SENT.append(m.id)
                    save_sent(ALREADY_SENT)
                    # small sleep to avoid flood
                    await sleep(0.3)
                except Exception as e2:
                    print('Failed to re-send message', msg_id, e2)
            break
        except FloodError as e:
            if "A wait of" in str(e):
                time = str(e).split("A wait of")[1].split(" seconds")[0].strip()
                if time.isdecimal():
                    print("Sleeping for " + time + " seconds")
                    await sleep(int(time))


async def forward_media():
    print("bot started!")
    messages = []
    # determine min_id for get_chat_history (it's exclusive)
    if len(ALREADY_SENT) > 0:
        min_id = ALREADY_SENT[-1]
    elif START_FROM_ID > 0:
        min_id = START_FROM_ID - 1
    else:
        min_id = 0

    async for message in get_chat_history(FROM, min_id):
        if len(messages) > 500:
            await forward_messages(messages)
            messages.clear()
        if message.id not in ALREADY_SENT:
            print(f"Adding message {message.id} into batch")
            messages.append(message.id)
    if len(messages) > 0:
        await forward_messages(messages)
    print("done!")

# Ultroid - UserBot
# Copyright (C) 2021-2026 TeamUltroid
#
# This file is a part of < https://github.com/KIRU-OP/ultroid/ >.
# Please read the GNU Affero General Public License in the LICENSE file.

"""
✘ Commands Available -

• `{i}singletag` (reply to a member)
    Mention the replied member once.

• `{i}aitag [topic]`
    Generate a creative tag message using LLM4Free.

• `{i}aivctag [topic]` (optionally reply to one member)
    Generate a Voice Chat announcement; mention the replied member once.

AI generation uses LLM4Free automatic provider selection and failover.
No separate AI API key is required for its free providers.
"""

import asyncio
import traceback


from . import inline_mention, ultroid_cmd


_ai_client = None


def _get_ai_client():
    global _ai_client
    if _ai_client is None:
        from llm4free.client import Client

        _ai_client = Client(print_provider_info=True, exclude=["RewindAI", "TypliAI"])
    return _ai_client


async def _generate_text(system_prompt, user_prompt):
    def _request():
        response = _get_ai_client().chat.completions.create(
            model="auto",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content.strip()

    try:
        result = await asyncio.to_thread(_request)
        return result or "AI ne koi message return nahi kiya. Dobara try karo."
    except ImportError:
        return "LLM4Free install nahi hai. Repo folder mein `pip install -r requirements.txt` chalao."
    except Exception as exc:
        traceback.print_exc()
        detail = str(exc).strip() or "No additional error details"
        return (
            f"AI provider connection failed ({type(exc).__name__}): {detail[:180]}. "
            "Please retry in a moment. The full error is in the Ultroid console log."
        )


@ultroid_cmd(pattern="singletag$", groups_only=True)
async def single_tag(event):
    reply = await event.get_reply_message()
    if not reply or not reply.sender:
        return await event.eor("Kisi member ke message par reply karke .singletag use karo.")
    if getattr(reply.sender, "bot", False) or getattr(reply.sender, "deleted", False):
        return await event.eor("Is member ko tag nahi kiya ja sakta.")
    await event.eor(inline_mention(reply.sender))


@ultroid_cmd(pattern=r"aitag(?:\s+([\s\S]+))?$", groups_only=True)
async def ai_tag(event):
    topic = event.pattern_match.group(1) or "a friendly group greeting"
    system_prompt = (
        "You write short, friendly Telegram group announcements. "
        "Do not mention or target specific people. Avoid spam, insults, "
        "pressure, or repeated calls to action. Return only the message."
    )
    message = await _generate_text(system_prompt, f"Create a creative tag message about: {topic}")
    await event.eor(message)


@ultroid_cmd(pattern=r"aivctag(?:\s+([\s\S]+))?$", groups_only=True)
async def ai_vc_tag(event):
    topic = event.pattern_match.group(1) or "a friendly invitation to join the voice chat"
    system_prompt = (
        "You write concise, friendly Telegram voice-chat announcements. "
        "Do not mass-mention users or pressure anyone to join. "
        "Return only the announcement."
    )
    reply = await event.get_reply_message()
    if not reply:
        return await event.eor(
            "Kisi ek member ke message par reply karke .aivctag use karo. "
            "AI announcement us member ke mention ke saath generate hoga."
        )

    sender = await reply.get_sender()
    if not sender or getattr(sender, "bot", False) or getattr(sender, "deleted", False):
        return await event.eor("Reply kiye gaye member ko mention nahi kar sakta.")

    message = await _generate_text(
        system_prompt,
        f"Write a voice-chat announcement for: {topic}",
    )
    mention = inline_mention(sender)
    await event.eor(f"{mention}\n\n{message}")

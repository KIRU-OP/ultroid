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
    Generate a creative tag message with Gemini AI.

• `{i}aivctag [topic]`
    Generate a Voice Chat announcement with Gemini AI.

Set GEMINI_API_KEY in the environment to enable AI commands.
"""

import asyncio
import os

import requests

from . import inline_mention, ultroid_cmd


async def _generate_text(prompt):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "GEMINI_API_KEY is not configured. Add it to your environment to use AI commands."

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )

    def _request():
        return requests.post(
            url,
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )

    try:
        response = await asyncio.to_thread(_request)
        response.raise_for_status()
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError):
        return "AI message generate nahi ho paya. API key, model aur network check karo."


@ultroid_cmd(pattern="singletag$", groups_only=True)
async def single_tag(event):
    reply = await event.get_reply_message()
    if not reply or not reply.sender:
        return await event.eor("Kisi member ke message par reply karke .singletag use karo.")
    if getattr(reply.sender, "bot", False) or getattr(reply.sender, "deleted", False):
        return await event.eor("Is member ko tag nahi kiya ja sakta.")
    await event.eor(inline_mention(reply.sender))


@ultroid_cmd(pattern="aitag(?:\s+([\s\S]+))?$", groups_only=True)
async def ai_tag(event):
    topic = event.pattern_match.group(1) or "a friendly group greeting"
    prompt = (
        "Write one short, friendly Telegram group tag message about this topic: "
        f"{topic}. Do not mention or target specific people. No spam, threats, "
        "insults, or repeated calls to action. Return only the message."
    )
    message = await _generate_text(prompt)
    await event.eor(message)


@ultroid_cmd(pattern="aivctag(?:\s+([\s\S]+))?$", groups_only=True)
async def ai_vc_tag(event):
    topic = event.pattern_match.group(1) or "a friendly invitation to join the voice chat"
    prompt = (
        "Write one concise, friendly Telegram group announcement inviting members "
        f"to a voice chat. Topic/context: {topic}. Do not mass-mention users or "
        "pressure anyone to join. Return only the announcement."
    )
    message = await _generate_text(prompt)
    await event.eor(message)

"""
VoiceChatJoiner - posts a message to a text channel whenever someone
joins (or switches / leaves) a voice channel in your Discord server.
"""
import os
from datetime import datetime, timezone

import discord
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", "0"))
ANNOUNCE_LEAVES = os.getenv("ANNOUNCE_LEAVES", "true").lower() == "true"

if not TOKEN or not LOG_CHANNEL_ID:
    raise SystemExit("Set DISCORD_TOKEN and LOG_CHANNEL_ID in your .env file.")

intents = discord.Intents.default()
intents.voice_states = True  # needed to see voice joins/leaves
intents.members = True       # needed for member display names

client = discord.Client(intents=intents)


async def get_log_channel() -> discord.abc.Messageable | None:
    channel = client.get_channel(LOG_CHANNEL_ID)
    if channel is None:
        try:
            channel = await client.fetch_channel(LOG_CHANNEL_ID)
        except discord.HTTPException as e:
            print(f"Could not find log channel {LOG_CHANNEL_ID}: {e}")
            return None
    return channel


def make_embed(member: discord.Member, description: str, colour: discord.Colour) -> discord.Embed:
    embed = discord.Embed(
        description=description,
        colour=colour,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_author(name=member.display_name, icon_url=member.display_avatar.url)
    return embed


@client.event
async def on_ready():
    print(f"Logged in as {client.user} — posting to channel {LOG_CHANNEL_ID}")


@client.event
async def on_voice_state_update(
    member: discord.Member,
    before: discord.VoiceState,
    after: discord.VoiceState,
):
    # Ignore mute/deafen/stream changes — only care about channel changes
    if before.channel == after.channel:
        return
    if member.bot:
        return

    log_channel = await get_log_channel()
    if log_channel is None:
        return

    if before.channel is None and after.channel is not None:
        embed = make_embed(
            member,
            f"🔊 {member.display_name} joined {after.channel.name}\n"
            f"{member.mention}\n"
            f"{after.channel.mention}",
            discord.Colour.green(),
        )
    elif before.channel is not None and after.channel is not None:
        embed = make_embed(
            member,
            f"🔀 {member.display_name} moved from {before.channel.name} to {after.channel.name}\n"
            f"{member.mention}\n"
            f"{before.channel.mention} → {after.channel.mention}",
            discord.Colour.blue(),
        )
    elif ANNOUNCE_LEAVES:
        embed = make_embed(
            member,
            f"🔇 {member.display_name} left {before.channel.name}\n"
            f"{member.mention}\n"
            f"{before.channel.mention}",
            discord.Colour.red(),
        )
    else:
        return

    try:
        await log_channel.send(embed=embed)
    except discord.Forbidden:
        print("Missing permission to send messages in the log channel.")


client.run(TOKEN)

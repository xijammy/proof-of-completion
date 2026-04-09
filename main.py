import os
import time
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

GUILD_ID = int(os.getenv("GUILD_ID"))

CONFIRM_CHANNEL_ID = int(os.getenv("CONFIRM_CHANNEL_ID"))
CONFIRM_MESSAGE_ID = int(os.getenv("CONFIRM_MESSAGE_ID"))
CONFIRM_LOG_CHANNEL_ID = int(os.getenv("CONFIRM_LOG_CHANNEL_ID"))
CONFIRM_ROLE_ID = int(os.getenv("CONFIRM_ROLE_ID"))

CONFIRM_EMOJI = "✅"

intents = discord.Intents.default()
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.event
async def on_raw_reaction_add(payload):
    if payload.user_id == bot.user.id:
        return
    if payload.guild_id != GUILD_ID:
        return
    if payload.channel_id != CONFIRM_CHANNEL_ID:
        return
    if payload.message_id != CONFIRM_MESSAGE_ID:
        return
    if str(payload.emoji) != CONFIRM_EMOJI:
        return

    guild = bot.get_guild(payload.guild_id)
    if guild is None:
        return

    member = guild.get_member(payload.user_id)
    if member is None:
        member = await guild.fetch_member(payload.user_id)

    role = guild.get_role(CONFIRM_ROLE_ID)
    if role is not None and role not in member.roles:
        await member.add_roles(role, reason="User confirmed post-service acceptance")

    log_channel = guild.get_channel(CONFIRM_LOG_CHANNEL_ID)
    if log_channel is not None:
        await log_channel.send(
            f"✅ {member.mention} confirmed post-service completion and acceptance\n"
            f"Time: <t:{int(time.time())}:F>"
        )

@bot.event
async def on_raw_reaction_remove(payload):
    if payload.guild_id != GUILD_ID:
        return
    if payload.channel_id != CONFIRM_CHANNEL_ID:
        return
    if payload.message_id != CONFIRM_MESSAGE_ID:
        return
    if str(payload.emoji) != CONFIRM_EMOJI:
        return

    guild = bot.get_guild(payload.guild_id)
    if guild is None:
        return

    log_channel = guild.get_channel(CONFIRM_LOG_CHANNEL_ID)
    if log_channel is not None:
        await log_channel.send(
            f"⚠️ User {payload.user_id} removed post-service confirmation reaction (role stays)\n"
            f"Time: <t:{int(time.time())}:F>"
        )

bot.run(TOKEN)

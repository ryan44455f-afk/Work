import os
import threading

import discord
from discord.ext import commands
from flask import Flask

# =========================
# CONFIGURATION
# =========================

TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = "XZ_"

# =========================
# DISCORD BOT
# =========================

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()

        print(f"Logged in as {bot.user}")
        print(f"Synced {len(synced)} slash commands.")

    except Exception as e:
        print(f"Command sync failed: {e}")


# =========================
# RENAME ALL EMOJIS
# =========================

@bot.tree.command(
    name="rename_all_emojis",
    description="Add XZ_ to every custom emoji in this server."
)
@discord.app_commands.guild_only()
@discord.app_commands.default_permissions(
    manage_emojis_and_stickers=True
)
async def rename_all_emojis(
    interaction: discord.Interaction
):

    guild = interaction.guild

    await interaction.response.defer(ephemeral=True)

    renamed = 0
    skipped = 0
    failed = 0

    for emoji in guild.emojis:

        if emoji.name.startswith(PREFIX):
            skipped += 1
            continue

        new_name = PREFIX + emoji.name

        if len(new_name) > 32:
            failed += 1
            continue

        try:
            await emoji.edit(name=new_name)
            renamed += 1

        except discord.HTTPException as e:
            print(f"Failed to rename emoji {emoji.name}: {e}")
            failed += 1

    await interaction.followup.send(
        f"**Emoji renaming complete!**\n"
        f"Renamed: {renamed}\n"
        f"Already prefixed: {skipped}\n"
        f"Failed: {failed}",
        ephemeral=True
    )


# =========================
# RENAME ALL STICKERS
# =========================

@bot.tree.command(
    name="rename_all_stickers",
    description="Add XZ_ to every custom sticker in this server."
)
@discord.app_commands.guild_only()
@discord.app_commands.default_permissions(
    manage_emojis_and_stickers=True
)
async def rename_all_stickers(
    interaction: discord.Interaction
):

    guild = interaction.guild

    await interaction.response.defer(ephemeral=True)

    renamed = 0
    skipped = 0
    failed = 0

    for sticker in guild.stickers:

        if sticker.name.startswith(PREFIX):
            skipped += 1
            continue

        new_name = PREFIX + sticker.name

        if len(new_name) > 30:
            failed += 1
            continue

        try:
            await sticker.edit(name=new_name)
            renamed += 1

        except discord.HTTPException as e:
            print(f"Failed to rename sticker {sticker.name}: {e}")
            failed += 1

    await interaction.followup.send(
        f"**Sticker renaming complete!**\n"
        f"Renamed: {renamed}\n"
        f"Already prefixed: {skipped}\n"
        f"Failed: {failed}",
        ephemeral=True
    )


# =========================
# FLASK WEB SERVER
# =========================

app = Flask(__name__)


@app.route("/")
def home():
    return "Bot is running!", 200


def run_flask():
    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port,
        use_reloader=False
    )


def keep_alive():
    thread = threading.Thread(
        target=run_flask,
        daemon=True
    )

    thread.start()


# =========================
# START BOT
# =========================

if not TOKEN:
    raise RuntimeError(
        "DISCORD_TOKEN environment variable is missing."
    )

keep_alive()

bot.run(TOKEN)

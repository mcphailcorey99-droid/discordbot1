import discord
from discord.ext import commands, tasks
import asyncio

# Intents
intents = discord.Intents.default()
intents.message_content = True  # needed for slash commands

bot = commands.Bot(command_prefix="/", intents=intents)

# Bosses with timers in seconds
BOSSES = {
    "fellfire": 18*60,
    "chillmist": 18*60,
    "starspell": 18*60,
    "spirehoof": 18*60,
    "falgren": 18*60,
    "stonefang": 5*60,
    "goretusk": 7*60+30,
    "bonehead": 7*60+30,
    "bladewing": 10*60+30,
    "redbane": 13*60+30,
    "spearhorn": 16*60+30,
    "ironscale": 15*60,
    "shivercowl": 15*60,
    "rockbelly": 15*60,
    "coppinger": 15*60,
    "eye": 28*60+30,
    "swampy": 33*60+30,
    "tree": 38*60+30,
    "chained": 43*60+30,
    "grom": 48*60+30,
    "pyrus": 58*60+30,
    "150": 58*60+30,
    "155": 1*60*60+3*60+30,
    "160": 1*60*60+8*60+30,
    "165": 1*60*60+8*60+30,
    "170": 1*60*60+13*60+30,
    "180": 1*60*60+28*60+30
}

# Track running timers {user_id: {boss_name: task}}
running_timers = {}

# Heart emojis
RED_HEART = "❤️"
YELLOW_HEART = "💛"
GREEN_HEART = "💚"

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"✅ Slash commands synced ({len(synced)} commands)")
    except Exception as e:
        print(f"❌ Failed to sync commands: {e}")

# Command to list bosses
@bot.tree.command(name="bosslist", description="Show all bosses")
async def bosslist(interaction: discord.Interaction):
    boss_names = "\n".join(BOSSES.keys())
    await interaction.response.send_message(f"Available bosses:\n{boss_names}")

# Command to start a timer
@bot.tree.command(name="start", description="Start a boss timer")
async def start(interaction: discord.Interaction, boss_name: str):
    boss_name = boss_name.lower()
    user_id = interaction.user.id

    if boss_name not in BOSSES:
        await interaction.response.send_message(f"Boss `{boss_name}` not found!")
        return

    # Initialize user dict
    if user_id not in running_timers:
        running_timers[user_id] = {}

    # Check if timer already running
    if boss_name in running_timers[user_id]:
        await interaction.response.send_message(f"You already have a timer running for `{boss_name}`!")
        return

    total_time = BOSSES[boss_name]
    warn_time = 3*60  # 3-minute warning
    channel = interaction.channel

    # Send starting message
    await interaction.response.send_message(f"{RED_HEART} Timer for `{boss_name}` started!")

    async def timer_task():
        await asyncio.sleep(max(total_time - warn_time, 0))
        await channel.send(f"{YELLOW_HEART} 3 minutes left for `{boss_name}`!")
        await asyncio.sleep(min(warn_time, total_time))
        await channel.send(f"{GREEN_HEART} Timer for `{boss_name}` finished!")

        # Remove timer
        del running_timers[user_id][boss_name]

    task = asyncio.create_task(timer_task())
    running_timers[user_id][boss_name] = task

# Command to cancel a timer
@bot.tree.command(name="cancel", description="Cancel your boss timer")
async def cancel(interaction: discord.Interaction, boss_name: str):
    boss_name = boss_name.lower()
    user_id = interaction.user.id

    if user_id in running_timers and boss_name in running_timers[user_id]:
        task = running_timers[user_id][boss_name]
        task.cancel()
        del running_timers[user_id][boss_name]
        await interaction.response.send_message(f"❌ Your timer for `{boss_name}` has been canceled.")
    else:
        await interaction.response.send_message(f"No running timer for `{boss_name}` found.")

# Run the bot using TOKEN environment variable
import os
TOKEN = os.environ.get("TOKEN")
bot.run(TOKEN)

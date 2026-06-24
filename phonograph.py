import discord
import os
import subprocess
from dotenv import load_dotenv
from discord.ext import commands, tasks
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from pathlib import Path

#Helper Methods
def load_valid_states():

    return_states = []
    
    folder = Path('phonograph/musicLibrary')

    for item in folder.iterdir():
        return_states.append(item.name[:len(item.name)-4])

    return return_states

load_dotenv("phonograph/phonograph.env")

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
DISCORD_GUILD_ID = os.getenv("DISCORD_GUILD_ID")
DISCORD_AUDIO_CHANNEL_ID = os.getenv("DISCORD_AUDIO_CHANNEL_ID")
DISCORD_BOT_CHANNEL_ID = os.getenv("DISCORD_BOT_CHANNEL_ID")

intents = discord.Intents.default()
intents.message_content = True

description = "command desc"

on_start_command = R'"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\selenum_profile"'

bot = commands.Bot(command_prefix='!', description=description, intents=intents)

valid_states = load_valid_states()

audio_state = "nothing"

options = Options()
options.add_argument("--enable-gpu")
options.add_argument("--ignore-gpu-blocklist")
options.add_argument("--enable-features=WebXR")
options.add_argument("--use-gl=angle")
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")


#Events
@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')
    audio_controller.start()
    print(f'Audio Controller Started')

#Commands
@bot.command()
async def test(ctx):
    await ctx.send("Hello World!")

@bot.command()
async def join(ctx):

    if ctx.author.voice:
        channel = ctx.author.voice.channel
        await channel.connect()
        await ctx.send(f"Joined {channel.name} and ready to play!")
    else:
        await ctx.send("Please join a channel so I can connect")

@bot.command()
async def play(ctx):

    query = "musicLibrary/" + ctx.message.content.lstrip("!play ") + ".mp3"

    source = discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(query))
    ctx.voice_client.play(source, after=lambda e: print(f'Player error: {e}') if e else None)

    await ctx.send(f'Now playing: {query[13:len(query)-4]}')

@bot.command()
async def startCombat(ctx):
    global audio_state

    channel = await bot.fetch_channel(DISCORD_AUDIO_CHANNEL_ID)

    voice_client = discord.utils.get(bot.voice_clients, guild=channel.guild)
    voice_client.stop()

    query = "phonograph/musicLibrary/river combat.mp3" 
    audio_state = "combat"

    source = discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(query))
    ctx.voice_client.play(source, after=lambda e: print(f'Player error: {e}') if e else None)

    await ctx.send(f'COMBAT has started')

@bot.command()
async def endCombat(ctx):
    global audio_state

    audio_state = "nothing"

    await ctx.send(f'COMBAT has ended')

#Tasks
@tasks.loop(seconds=5.0)
async def audio_controller():
    global audio_state
    try:
        html_content = driver.page_source
        if html_content and 'class="current-page"' in html_content:

            page = html_content[html_content.find('class="current-page"'):html_content.find('class="current-page"')+500].lower()

            #print(html_content)

            for audio_option in valid_states:
                if audio_option in page:
                    print(audio_option)
                    page = "phonograph/musicLibrary/" + audio_option.lower() + ".mp3"
            
            channel = await bot.fetch_channel(DISCORD_AUDIO_CHANNEL_ID)

            if not channel or not isinstance(channel, discord.VoiceChannel):
                return
            
            voice_client = discord.utils.get(bot.voice_clients, guild=channel.guild)

            if voice_client and page and audio_state != "combat" and page != audio_state and voice_client.is_playing():
                voice_client.stop()

                source = discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(page))
                voice_client.play(source, after=lambda e: print(f'Player error: {e}') if e else None)

                audio_state = page

                text_channel = await bot.fetch_channel(DISCORD_BOT_CHANNEL_ID)

                if text_channel:
                    await text_channel.send(f"Scene changed processed...switching up the vibe 🎵{audio_state[24:len(audio_state)-4]}🎵")

            elif voice_client and page and audio_state != "combat" and page != audio_state:
                source = discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(page))
                voice_client.play(source, after=lambda e: print(f'Player error: {e}') if e else None)

                audio_state = page

                text_channel = await bot.fetch_channel(DISCORD_BOT_CHANNEL_ID)

                if text_channel:
                    await text_channel.send(f"Scene changed processed...switching up the vibe 🎵{audio_state[24:len(audio_state)-4]}🎵")

    except NoSuchElementException:
        print("Can not locate roll20 page title")

subprocess.Popen(on_start_command)
driver = webdriver.Chrome(options=options)
bot.run(DISCORD_BOT_TOKEN)
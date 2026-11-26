import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os

discord.opus.load_opus("/opt/homebrew/opt/opus/lib/libopus.dylib")
if not discord.opus.is_loaded():
    raise RuntimeError("Opus failed to load")

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix='!', intents=intents)


@bot.event
async def on_ready():
    print("Folk is live")


@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    
    await bot.process_commands(message)


# !test
@bot.command()
async def test(ctx):
    await ctx.send("Folk is live")


# !join
@bot.command()
async def join(ctx):
    # User must be in a VC first
    if not ctx.author.voice:
        await ctx.send(f"{ctx.author.mention}, please join a voice channel first.")
        return

    channel = ctx.author.voice.channel

    # Check if bot is already in a VC
    if ctx.voice_client is not None:
        await ctx.voice_client.move_to(channel)
    else:
        await channel.connect()

    await ctx.send(f"Joined {channel}")


# !leave
@bot.command()
async def leave(ctx):
    if ctx.voice_client is not None:
        channel = ctx.voice_client.channel
        await ctx.voice_client.disconnect()
        await ctx.send(f"Left {channel}")
    else:
        await ctx.send("Folk is not in a voice channel")


# Audio file attached
# !playfile
@bot.command()
async def playfile(ctx):
    # Check that there is exactly one attachment
    if len(ctx.message.attachments) != 1:
        await ctx.send(f"{ctx.author.mention}, please attach one file to play.")
        return
    
    # User must be in a VC first
    if not ctx.author.voice:
        await ctx.send(f"{ctx.author.mention}, please join a voice channel first.")
        return

    channel = ctx.author.voice.channel

    # Check the VC that the bot is in
    if ctx.voice_client is None or ctx.voice_client.channel != channel:
        await ctx.send(f"{ctx.author.mention}, please join the same channel as Folk.")
        return

    # Check if the bot is paused
    if ctx.voice_client.is_paused():
        await ctx.send("Folk is paused: stop the audio first")
        return

    # Check if the bot is already playing audio
    if ctx.voice_client.is_playing():
        ctx.voice_client.stop()
    
    attachment = ctx.message.attachments[0]
    source = discord.FFmpegPCMAudio(attachment.url)
    ctx.voice_client.play(source)

    await ctx.send(f"Now playing: {attachment.filename}")


# !pause
@bot.command()
async def pause(ctx):
    if ctx.voice_client.is_paused():
        await ctx.send("Folk is already paused")
    elif not ctx.voice_client.is_playing():
        await ctx.send("Folk has not been playing audio")
    else:
        ctx.voice_client.pause()
        await ctx.send("Folk paused")


# !resume
@bot.command()
async def resume(ctx):
    if ctx.voice_client.is_playing():
        await ctx.send("Folk is already playing audio")
    elif not ctx.voice_client.is_paused():
        await ctx.send("Folk has not been playing audio")
    else:
        ctx.voice_client.resume()
        await ctx.send("Folk unpaused")


# !stop
@bot.command()
async def stop(ctx):
    if ctx.voice_client.is_paused():
        await ctx.send("Resume before stopping audio")
    elif not ctx.voice_client.is_playing():
        await ctx.send("Folk has not been playing audio")
    else:
        ctx.voice_client.stop()
        await ctx.send("Folk stopped")


bot.run(token, log_handler=handler, log_level=logging.DEBUG)
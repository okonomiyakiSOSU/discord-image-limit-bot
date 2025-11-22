import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
import json

# -------------------------------
# 環境変数読み込み
# -------------------------------
load_dotenv()
TOKEN = os.getenv("TOKEN")

# -------------------------------
# 設定ファイル
# -------------------------------
CONFIG_FILE = "config.json"

def load_config():
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except:
        # デフォルト値
        return {"image_limit": 3, "target_channels": []}

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)

config = load_config()
image_limit = config["image_limit"]
target_channels = config["target_channels"]  # 複数チャンネル対応

# -------------------------------
# Intents設定
# -------------------------------
intents = discord.Intents.default()
intents.message_content = True  # メッセージ内容を取得するために必要
bot = commands.Bot(command_prefix="!", intents=intents)

# -------------------------------
# BOT起動時
# -------------------------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

# -------------------------------
# メッセージ監視（画像枚数制限）
# -------------------------------
@bot.event
async def on_message(message):
    global image_limit, target_channels

    if message.author.bot:
        return

    # 複数チャンネル対応
    if target_channels and message.channel.id not in target_channels:
        await bot.process_commands(message)
        return

    if len(message.attachments) > image_limit:
        try:
            await message.delete()
            warn_msg = await message.channel.send(
                f"{message.author.mention} 1回の送信で画像は最大 {image_limit} 枚までです。"
            )
            await warn_msg.delete(delay=5)
        except discord.Forbidden:
            print(f"権限不足でメッセージ削除できません: {message.channel}")

    await bot.process_commands(message)

# -------------------------------
# コマンド
# -------------------------------
@bot.command()
async def setlimit(ctx, num: int):
    """画像上限を変更"""
    global image_limit
    image_limit = num
    config["image_limit"] = num
    save_config(config)
    await ctx.send(f"画像上限を **{num} 枚** に設定しました。")

@bot.command()
async def showlimit(ctx):
    """現在の画像上限を表示"""
    await ctx.send(f"現在の画像上限は **{image_limit} 枚** です。")

@bot.command()
async def addchannel(ctx, channel_id: int):
    """BOTが画像制限をかけるチャンネルに追加"""
    if channel_id not in target_channels:
        target_channels.append(channel_id)
        config["target_channels"] = target_channels
        save_config(config)
        await ctx.send(f"画像制限対象チャンネルに <#{channel_id}> を追加しました。")
    else:
        await ctx.send(f"<#{channel_id}> はすでに対象チャンネルです。")

@bot.command()
async def removechannel(ctx, channel_id: int):
    """BOTが画像制限をかけるチャンネルから削除"""
    if channel_id in target_channels:
        target_channels.remove(channel_id)
        config["target_channels"] = target_channels
        save_config(config)
        await ctx.send(f"<#{channel_id}> を対象チャンネルから削除しました。")
    else:
        await ctx.send(f"<#{channel_id}> は対象チャンネルではありません。")

@bot.command()
async def listchannels(ctx):
    """現在BOTが画像制限をかけるチャンネルを表示"""
    if target_channels:
        msg = "現在の画像制限対象チャンネル:\n"
        msg += "\n".join([f"<#{c}>" for c in target_channels])
        await ctx.send(msg)
    else:
        await ctx.send("現在は対象チャンネルは設定されていません。")

# -------------------------------
# BOT起動
# -------------------------------
bot.run(TOKEN)

import os
import asyncio
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()  # .env 파일에서 토큰 읽기

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"{bot.user} 로그인 완료!")


@bot.tree.command(name="say", description="봇이 대신 메시지를 보내줍니다.")
@app_commands.describe(내용="봇이 대신 보낼 메시지", 채널="메시지를 보낼 채널 (생략 시 현재 채널)")
@app_commands.default_permissions(manage_messages=True)
async def say(interaction: discord.Interaction, 내용: str, 채널: discord.TextChannel = None):
    target = 채널 or interaction.channel
    if not target.permissions_for(target.guild.me).send_messages:
        await interaction.response.send_message("❌ 권한 없음", ephemeral=True)
        return
    await interaction.response.send_message("✅ 전송 완료", ephemeral=True)
    await target.send(내용)


@bot.tree.command(name="반복", description="같은 메시지를 여러 번 전송합니다.")
@app_commands.describe(횟수="전송할 횟수 (1~10)", 내용="반복해서 보낼 메시지")
@app_commands.default_permissions(manage_messages=True)
async def repeat(interaction: discord.Interaction,
                 횟수: app_commands.Range[int, 1, 10],
                 내용: str):
    channel = interaction.channel
    if not channel.permissions_for(channel.guild.me).send_messages:
        await interaction.response.send_message("❌ 권한 없음", ephemeral=True)
        return
    await interaction.response.send_message(f"✅ {횟수}회 전송", ephemeral=True)
    await asyncio.gather(*(channel.send(내용) for _ in range(횟수)))


bot.run(os.getenv("DISCORD_TOKEN"))

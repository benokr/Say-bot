import os
import asyncio
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN 환경변수가 설정되지 않았습니다.")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    # 전역 동기화 (guild 매개변수 없음 → 모든 서버 + 사용자 설치에 적용)
    await bot.tree.sync()
    print(f"{bot.user} 로그인 완료!")


# ---------- /say ----------
@bot.tree.command(name="say", description="봇이 대신 메시지를 보내줍니다.")
@app_commands.describe(
    내용="봇이 대신 보낼 메시지",
    채널="메시지를 보낼 채널 (생략 시 현재 채널)"
)
@app_commands.allowed_installs(guilds=True, users=True)      # 서버 설치 + 사용자 설치 모두 허용
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def say(
    interaction: discord.Interaction,
    내용: str,
    채널: discord.TextChannel = None
):
    print(f"[say] 도달 - user={interaction.user}, guild={interaction.guild}")

    # 3초 제한 회피: 먼저 defer
    await interaction.response.defer(ephemeral=True)

    target = 채널 or interaction.channel

    # DM 등에서 guild.me가 None일 수 있으므로 안전하게 처리
    me = target.guild.me if target.guild else None
    if me is not None:
        perms = target.permissions_for(me)
        if not perms.send_messages:
            await interaction.followup.send(
                f"❌ {target.mention} 채널에 메시지를 보낼 권한이 없습니다.",
                ephemeral=True
            )
            return

    try:
        await target.send(내용)
        await interaction.followup.send("✅ 메시지를 전송했습니다.", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("❌ 메시지 전송 권한이 없습니다.", ephemeral=True)
    except discord.HTTPException as e:
        await interaction.followup.send(f"❌ 전송 실패: {e}", ephemeral=True)


# ---------- /반복 ----------
@bot.tree.command(name="반복", description="같은 메시지를 여러 번 전송합니다.")
@app_commands.describe(
    횟수="전송할 횟수 (1~10)",
    내용="반복해서 보낼 메시지"
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def repeat(
    interaction: discord.Interaction,
    횟수: app_commands.Range[int, 1, 10],
    내용: str
):
    print(f"[반복] 도달 - user={interaction.user}, guild={interaction.guild}, 횟수={횟수}")

    await interaction.response.defer(ephemeral=True)

    channel = interaction.channel

    me = channel.guild.me if channel.guild else None
    if me is not None:
        perms = channel.permissions_for(me)
        if not perms.send_messages:
            await interaction.followup.send(
                "❌ 이 채널에 메시지를 보낼 권한이 없습니다.", ephemeral=True
            )
            return

    try:
        await asyncio.gather(*(channel.send(내용) for _ in range(횟수)))
        await interaction.followup.send(f"✅ {횟수}회 전송 완료", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("❌ 메시지 전송 권한이 없습니다.", ephemeral=True)
    except discord.HTTPException as e:
        await interaction.followup.send(f"❌ 전송 실패: {e}", ephemeral=True)


bot.run(TOKEN)

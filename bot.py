import os
import re
import asyncio
import discord
from discord.ext import commands
from typing import Optional


from logic import FootballManager  # logic.py'den import

# -------------------------
# Bot ve manager tanımı
# -------------------------
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

manager = FootballManager("fifa.db")  # Database dosyan burada olmalı

# -------------------------
# Bütçeyi parse eden fonksiyon
# -------------------------
def parse_budget(text: str) -> Optional[float]:
    cleaned = (
        text.lower()
        .replace("milyon", "")
        .replace("million", "")
        .replace("eur", "")
        .replace("euro", "")
        .replace(",", ".")
        .strip()
    )
    match = re.search(r"\d+(?:\.\d+)?", cleaned)
    if not match:
        return None
    return float(match.group())


@bot.event
async def on_ready() -> None:
    print(f"{bot.user} aktif.")

@bot.command(name="futbol", aliases=["football"])
async def football(ctx: commands.Context) -> None:
    await ctx.send("Butceniz nedir? (milyon euro olarak yazin, ornek: 75)")

    try:
        budget_msg = await bot.wait_for(
            "message",
            timeout=90,
            check=lambda m: m.author == ctx.author and m.channel == ctx.channel,
        )
    except asyncio.TimeoutError:
        await ctx.send("Sure doldu. Tekrar !futbol yazarak yeniden baslatabilirsin.")
        return

    budget = parse_budget(budget_msg.content)
    if budget is None:
        await ctx.send("Butceyi anlayamadim. Ornek kullanim: 75 veya 75.5 milyon")
        return

    await ctx.send(
        "Nasil bir oyuncu istiyorsunuz? (ornek: genc forvet, yaratici orta saha, dusuk riskli stoper)"
    )

    try:
        request_msg = await bot.wait_for(
            "message",
            timeout=120,
            check=lambda m: m.author == ctx.author and m.channel == ctx.channel,
        )
    except asyncio.TimeoutError:
        await ctx.send("Sure doldu. Tekrar !futbol yazarak yeniden baslatabilirsin.")
        return

    players = manager.recommend_players(
        budget_million=budget,
        request_text=request_msg.content,
        limit=5
    )

    if not players:
        await ctx.send("Bu butce ve kriterlere uygun oyuncu bulamadim.")
        return

    lines = []
    for i, player in enumerate(players, start=1):
        lines.append(
            f"{i}. {player['player_name']} | {player['position']} | "
            f"Reyting: {player['overall_rating']} | Yas: {player['age']} | "
            f"Deger: {player['market_value_million_eur']}M EUR | Kulup: {player['club']}"
        )

    await ctx.send("Butcene ve istedigin profile gore oneriler:\n" + "\n".join(lines))


if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN ortam degiskeni tanimli degil.")
bot.run(token)
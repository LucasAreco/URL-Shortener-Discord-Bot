import discord as ds
import time
import httpx
from core.config import settings
from discord.ext import commands

SHORTENER_URL_ENDPOINT = settings.shortener_endpoint
REDIRECT_SERVER_ENDPOINT = settings.redirect_endpoint

http_client = httpx.AsyncClient()

class ShortenerBot(commands.Bot):
    def __init__(self):
        intents = ds.Intents.default()
        intents.message_content = True
        super().__init__(
            command_prefix='!',
            intents=intents
        )

    async def setup_hook(self):
        await self.tree.sync()
        print(f"Sync commands for {self.user}.")

bot = ShortenerBot()

@bot.tree.command(name="hola", description="El Bot te cuenta cómo utilizarlo.")
async def hello(interaction: ds.Interaction):
    message = (
            f"¡Hola {interaction.user.mention}! 👋\n\n"
            "Soy tu asistente para gestionar enlaces. Aquí tenés lo que puedo hacer:\n\n"
            "**/acortar** `url` `dias`\n"
            "> Crea un enlace corto que expira en el tiempo indicado (1-30 días).\n\n"
            "**/info** `id`\n"
            "> Obtené estadísticas de clicks y destino de una URL acortada.\n\n"
            "¿En qué puedo ayudarte hoy?"
        )

    await interaction.response.send_message(message)


@bot.tree.command(name="acortar", description="Acorta una url.")
async def shorten(interaction: ds.Interaction, url: str, expires_days: int):
    await interaction.response.defer()

    params = { 'long_url': url, 'expires_days': expires_days}

    try:
        response = await http_client.post(SHORTENER_URL_ENDPOINT, params=params)
        if response.status_code == 200:
            shortened_url = response.json().get('shorten_url')
            await interaction.followup.send(f"Che {interaction.user.mention}, tu url corta fue generada: {shortened_url}")
        elif response.status_code == 422:
                await interaction.followup.send(f"{interaction.user.mention}, los valores ingresados no son válidos.")
        else: 
            await interaction.followup.send(f"Uh! {interaction.user.mention}, no fue posible acortar la URL.")
    except Exception:
        await interaction.followup.send(f"Error de conexión.")


def create_expire_info(seconds_left: int) -> str:
    days, remaining = divmod(seconds_left, 86400)
    hours, remaining = divmod(remaining, 3600)
    minutes, _ = divmod(remaining, 60)

    return f"**Expira en {int(days)} días, {int(hours)} horas y {int(minutes)} minutos**"


@bot.tree.command(name="info", description="Muestra información sobre el link acortado.")
async def info(interaction: ds.Interaction, url_id: str):
    await interaction.response.defer()
    try:
        response = await http_client.get(REDIRECT_SERVER_ENDPOINT + url_id)
        if response.status_code == 200:
            json_response = response.json()
            long_url = json_response.get('long_url')
            clicks = json_response.get('clicks')
            seconds_left = float(json_response.get('expires_at')) - int(time.time())
            expire_info = create_expire_info(seconds_left)
            await interaction.followup.send(f"**URL:** {long_url}\n**Clicks: {clicks}**\n{expire_info}")
        else:
            await interaction.followup.send(f"Error: No encontré ese ID ({url_id}).")
    except:
        await interaction.followup.send("Error al conectar con el servidor de redirección.")


@bot.event
async def on_ready():
    print(f'{bot.user}')

if __name__ == '__main__':
    bot.run(settings.discord_token)
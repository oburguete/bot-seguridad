from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
CHAT_ID = int(os.getenv("CHAT_ID"))


# -------- FUNCIONES --------
def leer_estado():
    try:
        with open("estado.txt", "r") as f:
            return int(f.read())
    except:
        return 0


def guardar_estado(valor):
    with open("estado.txt", "w") as f:
        f.write(str(valor))


def leer_eventos():
    with open("eventos.txt", "r") as archivo:
        lineas = archivo.readlines()
    return lineas


def detectar_alertas():
    ultima_linea = leer_estado()
    eventos = leer_eventos()
    nuevas_lineas = eventos[ultima_linea:]

    alertas = []

    for linea in nuevas_lineas:
        if "ALERTA" in linea:
            alertas.append(linea.strip())

    guardar_estado(len(eventos))
    return alertas


# -------- BOT --------
async def alerta(context):
    alertas = detectar_alertas()

    if len(alertas) == 0:
        return

    for alerta in alertas:
        await context.bot.send_message(
            chat_id=6423705487,
            text="⚠️ " + alerta
        )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👁️ Hola, soy tu bot de seguridad")


async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.lower()

    if "hola" in texto:
        await update.message.reply_text("👁️ Estoy activo y vigilando")
    elif "alarma" in texto:
        await update.message.reply_text("🚨 Alerta detectada")
    else:
        await update.message.reply_text("👁️ Estoy activo y vigilando")


# -------- MAIN --------
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

app.job_queue.run_repeating(alerta, interval=60, first=10)

app.run_polling()
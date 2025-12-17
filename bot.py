# 🤖 BOT TELEGRAM - GERADOR DE DADOS FICTÍCIOS
# 👨‍💻 DEV: @ETERNDRY
# ⚠️ USO APENAS PARA TESTES / ESTUDOS

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from faker import Faker
from datetime import datetime
import random
import time

# ================= CONFIG =================
TOKEN = "8457154644:AAE77UVBTKO-hJlVHl8GUbUErvyagvFu7MQ"
COOLDOWN = 15  # segundos
fake = Faker("pt_BR")

user_cooldown = {}

AVISO_LEGAL = (
    "⚠️ *AVISO LEGAL*\n\n"
    "Todos os dados gerados por este bot são *TOTALMENTE FICTÍCIOS*.\n"
    "Uso permitido apenas para *testes, estudos e desenvolvimento*.\n"
    "❌ Proibido uso para fraudes ou atividades ilegais."
)

MENU = ReplyKeyboardMarkup(
    [["👤 Gerar Pessoa"], ["🆔 CPF", "📧 Email"], ["ℹ️ Ajuda"]], resize_keyboard=True
)

FOOTER_DEV = InlineKeyboardMarkup(
    [[InlineKeyboardButton("👨‍💻 DEV: @ETERNDRY", url="https://t.me/ETERNDRY")]]
)

# ================= FUNÇÕES BASE =================


def calculate_idade(data_nascimento):
    hoje = datetime.today()
    return (
        hoje.year
        - data_nascimento.year
        - ((hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day))
    )


def get_signo(data):
    mes, dia = data.month, data.day
    signos = [
        ((3, 21), (4, 20), "♈ Áries"),
        ((4, 21), (5, 20), "♉ Touro"),
        ((5, 21), (6, 20), "♊ Gêmeos"),
        ((6, 21), (7, 22), "♋ Câncer"),
        ((7, 23), (8, 22), "♌ Leão"),
        ((8, 23), (9, 22), "♍ Virgem"),
        ((9, 23), (10, 22), "♎ Libra"),
        ((10, 23), (11, 21), "♏ Escorpião"),
        ((11, 22), (12, 21), "♐ Sagitário"),
        ((12, 22), (1, 20), "♑ Capricórnio"),
        ((1, 21), (2, 18), "♒ Aquário"),
        ((2, 19), (3, 20), "♓ Peixes"),
    ]
    for ini, fim, nome in signos:
        if (mes == ini[0] and dia >= ini[1]) or (mes == fim[0] and dia <= fim[1]):
            return nome
    return "♓ Peixes"


def gerar_pessoa():
    nasc = fake.date_of_birth(0, 100)
    return {
        "👤 Nome": fake.name(),
        "🎂 Nascimento": nasc.strftime("%d/%m/%Y"),
        "📊 Idade": calculate_idade(nasc),
        "✨ Signo": get_signo(nasc),
        "⚧ Sexo": random.choice(["Masculino", "Feminino", "Outro"]),
        "🆔 CPF": fake.cpf(),
        "📧 Email": fake.email(),
        "📞 Telefone": fake.cellphone_number(),
        "🏠 Endereço": f"{fake.street_name()}, {fake.building_number()} - {fake.city()}/{fake.state_abbr()}",
        "💼 Profissão": fake.job(),
        "🌎 Nacionalidade": "Brasileiro",
    }


def formatar_pessoa(pessoa):
    texto = "✨ *DADOS GERADOS* ✨\n\n"
    for k, v in pessoa.items():
        texto += f"*{k}:* `{v}`\n"
    return texto


def passou_cooldown(user_id, chat_id):
    chave = f"{user_id}_{chat_id}"
    agora = time.time()
    if chave in user_cooldown and agora - user_cooldown[chave] < COOLDOWN:
        return False
    user_cooldown[chave] = agora
    return True


async def responder(update: Update, texto: str, markdown=True):
    if not update.message:
        return
    await update.message.reply_text(
        texto,
        parse_mode="Markdown" if markdown else None,
        reply_markup=FOOTER_DEV,
        reply_to_message_id=update.message.message_id,
    )


# ================= COMANDOS =================


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    nome = f"@{user.username}" if user.username else user.first_name

    texto = (
        f"👋 Olá, {nome}!\n\n"
        "🤖 *Bem-vindo ao Gerador de Dados Fictícios!*\n\n"
        "Use o menu abaixo 👇\n\n" + AVISO_LEGAL
    )

    await update.message.reply_text(texto, reply_markup=MENU, parse_mode="Markdown")


async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = (
        "ℹ️ *COMANDOS DISPONÍVEIS*\n\n"
        "👤 Gerar Pessoa — perfil completo\n"
        "🆔 CPF — gerar CPF fake\n"
        "📧 Email — gerar email fake\n\n"
        "⚠️ Uso apenas para testes"
    )
    await responder(update, texto)


async def gerar_pessoa_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    if not passou_cooldown(user_id, chat_id):
        await responder(
            update, "⏳ Aguarde alguns segundos para usar novamente.", False
        )
        return

    dados = gerar_pessoa()
    await responder(update, formatar_pessoa(dados))


async def cpf_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await responder(update, f"🆔 *CPF gerado:*\n`{fake.cpf()}`")


async def email_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await responder(update, f"📧 *Email gerado:*\n`{fake.email()}`")


# ================= MAIN =================


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", ajuda))
    app.add_handler(CommandHandler("cpf", cpf_cmd))
    app.add_handler(CommandHandler("email", email_cmd))
    app.add_handler(CommandHandler("pessoa", gerar_pessoa_cmd))

    print("🤖 Bot público rodando...")
    app.run_polling()


if __name__ == "__main__":
    main()

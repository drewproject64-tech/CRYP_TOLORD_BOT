"""Educational crypto Telegram bot. No trading, wallet access or payment processing."""
import logging
import os
import re
from decimal import Decimal, InvalidOperation, localcontext
from telegram import BotCommand, ReplyKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

NAME = "THE LORD OF CRYPTO"
USERNAME = "CRYP_TOLORD_BOT"
ABOUT = "Crypto glossary, digital asset value calculator and interactive blockchain security quiz."
DESCRIPTION = (
    "Explore cryptocurrency and blockchain concepts with THE LORD OF CRYPTO. "
    "Look up crypto terminology, calculate hypothetical digital asset values using your own inputs, "
    "and test your knowledge of wallet security. All tools work directly in Telegram. "
    "Educational use only. No trading, investment signals, or wallet connections."
)
GLOSSARY = "📚 Crypto Glossary"
CALCULATOR = "🧮 Crypto Calculator"
QUIZ = "🛡️ Crypto Security Quiz"
KEYBOARD = ReplyKeyboardMarkup([[GLOSSARY], [CALCULATOR], [QUIZ]], resize_keyboard=True, is_persistent=True)
WELCOME = (
    "Welcome to THE LORD OF CRYPTO!\n\n"
    "Explore cryptocurrency concepts, calculate digital asset values and test your blockchain security knowledge.\n\n"
    "Select a tool below to get started."
)
TERMS = {
    "bitcoin": "Bitcoin (BTC) is a decentralized digital asset transferred over a peer-to-peer network. Its price can fluctuate substantially.",
    "blockchain": "A blockchain is a shared ledger of records grouped into linked blocks. Network participants validate updates according to protocol rules.",
    "ethereum": "Ethereum is a blockchain that supports programmable smart contracts. Ether (ETH) is its native asset.",
    "wallet": "A crypto wallet manages the keys used to authorize transactions. It does not literally store coins; balances are recorded on the blockchain.",
    "private key": "A private key authorizes transactions from an associated address. Never disclose it to anyone or enter it into an unfamiliar website.",
    "seed phrase": "A recovery phrase can restore access to many wallets. Anyone who obtains it may control the wallet. Keep it private and offline.",
    "stablecoin": "A stablecoin aims to track another asset, such as the US dollar. It can lose its peg and carries issuer, collateral or protocol risks.",
    "gas fee": "A gas fee is a charge for processing an operation on some blockchains. Fees can vary with network demand.",
    "market cap": "Market capitalization is the circulating supply multiplied by the current unit price. It is not the amount of cash invested in an asset.",
    "volatility": "Volatility describes how much an asset's price changes over time. High volatility can mean large gains or losses.",
    "smart contract": "A smart contract is code deployed to a blockchain that executes according to programmed rules. Bugs and exploits can cause losses.",
    "defi": "Decentralized finance (DeFi) refers to financial applications using blockchain-based protocols. These may carry technical, liquidity and market risks.",
    "nft": "A non-fungible token (NFT) is a distinct blockchain token. Owning one does not automatically transfer copyright or other legal rights.",
    "staking": "Staking generally means committing assets to help secure a proof-of-stake network or related service. Rewards and risks vary, including potential losses.",
    "phishing": "Phishing uses deceptive messages or websites to obtain credentials or trick users into authorizing actions. Verify domains and avoid sharing secrets.",
    "transaction hash": "A transaction hash is an identifier for a blockchain transaction. It can be used to look up public transaction details on a block explorer.",
}
ALIASES = {"btc": "bitcoin", "eth": "ethereum", "gas": "gas fee", "seed": "seed phrase", "recovery phrase": "seed phrase", "market capitalization": "market cap", "txid": "transaction hash"}
QUESTIONS = [
    ("Someone claiming to be support asks for your recovery phrase. What should you do?",
     ["Share it with support", "Keep it private and stop the conversation", "Post it in a group"], "B",
     "A recovery phrase can grant control of your wallet. Legitimate support should not require it."),
    ("Before sending funds, what should you verify?",
     ["Recipient address and network", "Only the sender name", "Only the token logo"], "A",
     "An incorrect address or network can cause irreversible losses."),
    ("What does a promise of guaranteed crypto profits indicate?",
     ["Risk-free investment", "Official blockchain rule", "A potential warning sign"], "C",
     "Crypto prices fluctuate and returns are not guaranteed."),
    ("How should you open an unfamiliar wallet connection link?",
     ["Approve every request", "Verify the website and inspect permissions first", "Share your private key"], "B",
     "Check the domain and permissions; malicious approvals can put assets at risk."),
    ("Which practice helps protect a recovery phrase?",
     ["Store it securely offline", "Send it to a stranger", "Post it on social media"], "A",
     "Keep recovery information private and securely backed up offline."),
]
logger = logging.getLogger(__name__)


def lookup_term(text: str):
    key = " ".join(text.lower().split())
    return TERMS.get(ALIASES.get(key, key))


def calculate_value(text: str) -> str:
    parts = text.split()
    if len(parts) != 2:
        raise ValueError("Send exactly two numbers: quantity and unit price.")
    try:
        if any(len(part) > 40 or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?|\.[0-9]+", part) for part in parts):
            raise ValueError("Use plain non-negative decimal numbers, for example: 0.25 40000.")
        numbers = [Decimal(part) for part in parts]
        if any(not n.is_finite() or n < 0 or n > Decimal("1e18") or n.as_tuple().exponent < -12 for n in numbers):
            raise ValueError("Use non-negative finite numbers up to 10^18, with at most 12 decimal places.")
        with localcontext() as ctx:
            ctx.prec = 80
            total = numbers[0] * numbers[1]
            result = format(total, "f")
            return result.rstrip("0").rstrip(".") if "." in result else result
    except InvalidOperation:
        raise ValueError("Enter valid decimal numbers, for example: 0.25 40000.") from None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.effective_message.reply_text(WELCOME, reply_markup=KEYBOARD)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Choose one of the three tools. In the glossary, type a term; in the calculator, send quantity and unit price; in the quiz, reply A, B or C. "
        "Use /start to reset. Never send passwords, private keys or recovery phrases.", reply_markup=KEYBOARD
    )


async def show_question(message, data):
    index = data["index"]
    prompt, choices, _, _ = QUESTIONS[index]
    options = "\n".join(f"{letter}. {choice}" for letter, choice in zip("ABC", choices))
    await message.reply_text(f"Question {index + 1}/{len(QUESTIONS)}\n{prompt}\n\n{options}\n\nReply A, B or C.", reply_markup=KEYBOARD)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    text = message.text.strip()
    data = context.user_data
    if text == GLOSSARY:
        data.clear()
        data["mode"] = "glossary"
        await message.reply_text("Type a term to look it up. Available terms:\n\n" + ", ".join(TERMS) +
                                 "\n\nExample: Bitcoin. Do not send private wallet information.", reply_markup=KEYBOARD)
    elif text == CALCULATOR:
        data.clear()
        data["mode"] = "calculator"
        await message.reply_text("Enter quantity and unit price separated by a space.\nExample: 0.25 40000\n\n"
                                 "The result is in the same currency as your unit price. No live prices or fees are included.", reply_markup=KEYBOARD)
    elif text == QUIZ:
        data.clear()
        data.update(mode="quiz", index=0, score=0)
        await show_question(message, data)
    elif data.get("mode") == "glossary":
        definition = lookup_term(text)
        await message.reply_text(definition or "Term not found. Try one of these:\n" + ", ".join(TERMS), reply_markup=KEYBOARD)
    elif data.get("mode") == "calculator":
        try:
            value = calculate_value(text)
        except ValueError as exc:
            await message.reply_text(str(exc), reply_markup=KEYBOARD)
        else:
            await message.reply_text(f"Calculated value: {value}\n\nBased on your inputs only; excludes fees and price changes. Send another quantity and unit price to calculate again.", reply_markup=KEYBOARD)
    elif data.get("mode") == "quiz":
        answer = text.upper()
        if answer not in ("A", "B", "C"):
            await message.reply_text("Please reply A, B or C.", reply_markup=KEYBOARD)
            return
        _, _, correct, explanation = QUESTIONS[data["index"]]
        data["score"] += int(answer == correct)
        await message.reply_text(("Correct! " if answer == correct else f"Correct answer: {correct}. ") + explanation)
        data["index"] += 1
        if data["index"] == len(QUESTIONS):
            score = data["score"]
            data.clear()
            await message.reply_text(f"Quiz complete! Your score: {score}/{len(QUESTIONS)}. Select a tool to continue or take the quiz again.", reply_markup=KEYBOARD)
        else:
            await show_question(message, data)
    else:
        await message.reply_text("Select one of the three tools below.", reply_markup=KEYBOARD)


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text("Use /start or /help, or select a tool below.", reply_markup=KEYBOARD)


async def post_init(application: Application):
    bot = application.bot
    me = await bot.get_me()
    if (me.username or "").lower() != USERNAME.lower():
        raise RuntimeError("BOT_TOKEN belongs to a different bot. Check your environment configuration.")
    if (await bot.get_my_name()).name != NAME:
        await bot.set_my_name(NAME)
    if (await bot.get_my_short_description()).short_description != ABOUT:
        await bot.set_my_short_description(ABOUT)
    if (await bot.get_my_description()).description != DESCRIPTION:
        await bot.set_my_description(DESCRIPTION)
    await bot.set_my_commands([BotCommand("start", "Open the tools"), BotCommand("help", "How to use the bot")])
    logger.info("Bot profile and commands configured.")


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.warning("Bot handler error: %s", type(context.error).__name__)


def main():
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Set BOT_TOKEN in the environment before starting.")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    app = Application.builder().token(token).post_init(post_init).build()
    private = filters.ChatType.PRIVATE
    app.add_handler(CommandHandler("start", start, filters=private))
    app.add_handler(CommandHandler("help", help_command, filters=private))
    app.add_handler(MessageHandler(private & filters.TEXT & ~filters.COMMAND, on_text))
    app.add_handler(MessageHandler(private, unknown))
    app.add_error_handler(on_error)
    app.run_polling(allowed_updates=["message"], drop_pending_updates=False)


if __name__ == "__main__":
    main()

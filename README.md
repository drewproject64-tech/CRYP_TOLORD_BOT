# THE LORD OF CRYPTO

Telegram: [@CRYP_TOLORD_BOT](https://t.me/CRYP_TOLORD_BOT)

An educational crypto utility with exactly three primary buttons:
- Crypto Glossary: 16 original definitions and common aliases.
- Crypto Calculator: user-entered quantity multiplied by a user-entered unit price; no live data or financial advice.
- Crypto Security Quiz: five interactive questions, explanations and final score.

## Local setup

Use Python 3.12. Install dependencies with `pip install -r requirements.txt`. Set the `BOT_TOKEN` environment variable using the token from @BotFather. Run `python bot.py`. The example environment file is documentation only; export the variable in your shell or set it in the hosting dashboard. Run `python -m unittest -v` for unit tests.

On startup, the code verifies the bot username and synchronizes its default display name, short description (About), full description and commands. The username itself is managed in BotFather. Set a genuine matching profile picture using BotFather before advertising.

## Render deployment

The included render.yaml defines a paid Starter background worker (check current pricing before provisioning). Alternatively create a Python background worker connected to this repository, set build command `pip install -r requirements.txt`, start command `python bot.py`, and configure `BOT_TOKEN` as a secret environment variable. Only run one polling instance with the token. No port is needed for a background worker. No database is required; quiz state is temporary and resets on restart.

## Advertising checklist

- Deploy and verify /start, /help and all three tools on mobile and desktop.
- Add a relevant profile picture; confirm About and Description appear in Telegram.
- Advertise the actual tools, keep the destination consistent and available throughout the campaign.
- Do not add guaranteed returns, misleading claims, hidden redirects, or replace content to evade review.
- Review the [official Telegram Ads guidelines](https://ads.telegram.org/guidelines). Approval is at Telegram's discretion.

Suggested ad text: Explore crypto terminology, calculate digital asset values and test your blockchain security knowledge with three interactive tools.

No wallet connections, transactions, private-key collection, investment signals, paid offers or external redirects are implemented. Do not send secrets to the bot.

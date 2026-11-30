# VoiceChatJoiner

A small Discord bot that posts a message in a text channel whenever someone joins, moves between, or leaves a voice channel.

## Setup

1. Create an application at https://discord.com/developers/applications, add a bot, copy its token, and enable **Server Members Intent** on the Bot tab.
2. Invite the bot with the `bot` scope and the **View Channels**, **Send Messages** and **Embed Links** permissions.
3. Copy `.env.example` to `.env` and fill in `DISCORD_TOKEN` and `LOG_CHANNEL_ID` (right-click a channel with Developer Mode on → Copy Channel ID).
4. Install and run:

   ```
   python -m venv .venv
   .venv\Scripts\pip install -r requirements.txt
   .venv\Scripts\python bot.py
   ```

Set `ANNOUNCE_LEAVES=false` in `.env` to only announce joins and moves.

# dc-chat 💬

A Discord auto-chat script that sends **random messages to a specified
channel at random intervals**: set a channel, a delay range, and a list of
messages — the script picks one at random, sends it, waits a random delay,
and repeats until you stop it with `Ctrl+C`.

> **⚠️ Disclaimer:** This script automates a *user* account (self-bot).
> Automating user accounts is against Discord's Terms of Service and can
> get the account **banned**. Use it only on accounts and servers where you
> accept that risk, and respect each server's rules. See *Notes* below.

## Features

- **Random message selection** — picks a random non-empty line from
  `messages.txt` for every send (blank lines are ignored)
- **Customizable delay range** — random interval between your minimum and
  maximum delay (in seconds), re-rolled after every message
- **Token via environment variable** — `DISCORD_TOKEN` is preferred;
  `token.txt` is kept only as a local, gitignored fallback
- **Rate-limit aware** — on HTTP `429` it reads Discord's `retry_after`
  and waits instead of spamming; on `401`/`403`/`404` it stops with a
  clear reason instead of looping forever
- **Input validation** — non-numeric channel IDs / delays are re-asked
  instead of crashing, and a max delay below the min is auto-corrected
- **Colored, timestamped logs** — banner + `[timestamp] [STATUS]` log
  lines via colorama / pyfiglet

## Requirements

- Python **3.10+**
- A Discord user token (see *Disclaimer* above)
- The channel ID of the target channel (Discord Settings → Advanced →
  Developer Mode ON, then right-click the channel → **Copy Channel ID**)

## Setup

1. **Clone and create a virtualenv:**

   ```bash
   git clone https://github.com/wxyz47/dc-chat.git
   cd dc-chat

   python3 -m venv venv
   venv/bin/pip install -r requirements.txt
   ```

2. **Provide the token** (never commit it):

   ```bash
   export DISCORD_TOKEN=your_discord_token_here
   ```

   …or, for local use only, copy the fallback file and fill it in:

   ```bash
   echo 'your_discord_token_here' > token.txt && chmod 600 token.txt
   ```

   See `.env.example` for all supported environment variables.

3. **Create your message list:**

   ```bash
   cp messages.example.txt messages.txt
   # then edit messages.txt — one message per line
   ```

## Usage

```bash
venv/bin/python main.py
```

You will be prompted for:

| Prompt | What it means |
| --- | --- |
| `Enter Channel ID` | Discord channel ID where messages will be sent |
| `Set Minimum Message Send Delay (seconds)` | Shortest wait between messages |
| `Set Maximum Message Send Delay (seconds)` | Longest wait between messages |

All three can also be set via environment (`CHANNEL_ID`, `DELAY_MIN`,
`DELAY_MAX` — see `.env.example`) to skip the prompts. After a 3-second
countdown the script starts sending. Stop it anytime with `Ctrl+C`.

…or run it under the supervisor loop:

```bash
./start.sh        # auto-restarts on exit, logs to dc-chat.log
```

…or with systemd:

```ini
# ~/.config/systemd/user/dc-chat.service
[Unit]
Description=dc-chat Discord auto chat
After=network-online.target

[Service]
WorkingDirectory=/path/to/dc-chat
Environment=DISCORD_TOKEN=your_discord_token_here
ExecStart=/path/to/dc-chat/venv/bin/python main.py
Restart=always

[Install]
WantedBy=default.target
```

```bash
systemctl --user enable --now dc-chat
```

## Configuration

| File / variable | Purpose |
| --- | --- |
| `DISCORD_TOKEN` (env) | Your Discord token — **preferred** way to provide it |
| `token.txt` | Local fallback for the token (gitignored, never commit it) |
| `messages.txt` | Messages to send, one per line (gitignored; copy from `messages.example.txt`) |
| `CHANNEL_ID`, `DELAY_MIN`, `DELAY_MAX` (env) | Optional — skip the interactive prompts |

State and secret files (`token.txt`, `messages.txt`, `.env`) are
gitignored, as are `venv/` and `*.log`.

## How it works

```
messages.txt ──► random non-empty line ──► POST /api/v10/channels/{id}/messages
                                                │
              random delay (min–max s) ◄────────┘
                        │
                        └──► repeat until Ctrl+C

429 response ──► wait retry_after, then retry the send
401 / 403 / 404 ──► log the reason and stop
```

## Notes on Discord's rules & rate limits

- **Self-bots violate Discord's Terms of Service.** Automating a user
  token — as opposed to a bot token via the official Bot API — may result
  in a warning or a permanent account ban. This project is provided for
  educational purposes; the risk is yours.
- **Respect rate limits.** Very short delays will trigger `429`s and can
  flag the account. Sensible ranges (e.g. 60–180 s) are far safer than a
  few seconds.
- **Respect server rules.** Many servers prohibit auto-chat / farming
  activity and will kick or ban for it, regardless of Discord's own rules.
- **Keep your token private.** Anyone with your token has full access to
  your account. If it ever leaks, change your Discord password
  immediately (that resets the token).

## Author

GitHub: [@wxyz47](https://github.com/wxyz47)

## License

MIT — see [LICENSE](LICENSE).

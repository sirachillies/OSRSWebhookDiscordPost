# OSRS News → Discord

Posts new [Old School RuneScape news](https://secure.runescape.com/m=news/archive?oldschool=1) to a Discord channel automatically, as embed cards with the title, summary, image and category.

It runs for free on GitHub Actions, so you don't need a server or a computer that stays on. It checks the official OSRS RSS feed every 15 minutes and posts anything new through a Discord webhook.

## How it works

- `osrs_news.py` reads the [OSRS news RSS feed](https://secure.runescape.com/m=news/latest_news.rss?oldschool=true) and posts any article it hasn't posted before to your webhook.
- `.github/workflows/osrs-news.yml` runs the script on a schedule and commits `seen.json` (the list of already-posted articles) back to the repo, so nothing is posted twice.
- Your webhook URL is stored as an encrypted GitHub Actions secret. It never appears in the code, and logs mask it.

## Set it up for your own server

### 1. Create a Discord webhook
In Discord, open the channel's settings (**Edit Channel**) → **Integrations** → **Webhooks** → **New Webhook**, then click **Copy Webhook URL**.

Treat this URL like a password. Anyone who has it can post in that channel.

### 2. Fork this repo
Click **Fork** at the top of this page.

### 3. Delete `seen.json` (if it exists)
In your fork, open `seen.json` and delete it (the trash can icon, then **Commit changes**). Then on its first run, the bot posts the latest article to your channel so you can see it's working.

### 4. Add your webhook as a secret
In your fork, go to **Settings** → **Secrets and variables** → **Actions** → **New repository secret**.

- **Name:** `WEBHOOK_URL`
- **Secret:** your Discord webhook URL

### 5. Let the workflow save its progress
Go to **Settings** → **Actions** → **General** → **Workflow permissions**, select **Read and write permissions**, and click **Save**.

### 6. Enable and test the workflow
GitHub turns off scheduled workflows in forks until you enable them yourself:

1. Open the **Actions** tab and click **I understand my workflows, go ahead and enable them**.
2. Select **OSRS News to Discord** → **Run workflow**.

Within about a minute, the latest OSRS article should appear in your channel. After that, the workflow runs on its own.

## Customizing

| What | Where |
|---|---|
| How often it checks | `cron` line in `.github/workflows/osrs-news.yml` (`*/15` = every 15 min) |
| Bot name shown in Discord | `"username"` in `osrs_news.py` |
| Embed colours per category | `COLORS` in `osrs_news.py` |
| Summary length | `[:400]` in `osrs_news.py` |

You can also set the bot's avatar in Discord's webhook settings.

## Notes

- **Keep your fork public** if you want unlimited free Actions minutes. A private repo has a monthly limit of free minutes that frequent checks can use up. Your webhook stays secret either way.
- GitHub may run scheduled workflows a few minutes late.
- GitHub turns off scheduled workflows in public repos after 60 days without activity. New articles cause commits, so this normally doesn't happen. If it does, re-enable the workflow from the **Actions** tab.
- **If your webhook URL leaks,** delete the webhook in Discord, create a new one, and update the `WEBHOOK_URL` secret.

## Running locally (optional)

```bash
pip install feedparser requests
WEBHOOK_URL="https://discord.com/api/webhooks/..." python osrs_news.py
```

## Disclaimer

This is a fan-made project and is not affiliated with or endorsed by Jagex. Old School RuneScape and RuneScape are trademarks of Jagex Ltd. News content belongs to Jagex. This bot only posts headlines, short summaries and links back to the official site.

## License

[MIT](LICENSE)

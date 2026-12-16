# iguanaalts.com

A static site for GitHub Pages. It has one page for each search term people use (3 character/3 letter, 4 letter and clean names, Minecon and other capes, fresh accounts), plus guides.

## Stock (automatic)

Stock comes from the `#stock` channel in your Discord server. Every hour, the GitHub workflow `.github/workflows/sync-stock.yml`:

1. reads the stock embeds in the channel (`sync_stock.py`),
2. updates `_src/stock.json` and rebuilds the pages (`build.py`),
3. commits and pushes, but only if the stock actually changed. GitHub Pages then republishes the site.

To update the site, just update the embeds in `#stock`. To sync straight away, go to the repo's **Actions** tab → **Sync stock from Discord** → **Run workflow**.

How the embeds are read:
- The embed title decides the page: "3 Characters" and "3 Letters" go to the 3 Char / 3 Letter page (3 Letters names get the note "Letters only"), "4 Letters" to 4 Letter, "Clean Names" to Clean Names. A title containing "Minecon" goes to Minecon Capes, and one containing "Cape" goes to Other Capes.
- Each item is one line: `name — $price`.
- When a name leaves the embed it disappears from the site on the next sync.
- If Discord can't be reached, or no stock embeds are found, the sync stops and the site keeps the last stock.

Fresh accounts have no stock list: that page sends buyers to the Discord to order. Their price and the crossed-out old price are under `fresh` in `_src/config.json`. The stats (accounts sold, USD handled, Trustpilot score) are in `_src/config.json`. The Trustpilot score and reviews (`_src/reviews.json`) are copied by hand; the Discord vouches update by themselves.

### One-time setup for the sync

1. **Create a bot.** Go to https://discord.com/developers/applications → **New Application** → **Bot**:
   - click **Reset Token** and copy the token (keep it secret; never commit it),
   - turn on **Message Content Intent** (without it Discord hides embeds from bots).

   If the Igu List bot is your own application, you can use its token instead and skip step 2.
2. **Add it to your server.** In the same app go to **OAuth2 → URL Generator**, tick scope `bot` and permissions **View Channels** and **Read Message History**, open the generated link and add the bot to Screxou's server. It must be able to see `#stock`.
3. **Give GitHub the token.** In the GitHub repo: **Settings → Secrets and variables → Actions → New repository secret**, name `DISCORD_BOT_TOKEN`, value = the token.
4. **Allow the workflow to push.** **Settings → Actions → General → Workflow permissions** → **Read and write permissions** → Save.
5. **Test it.** **Actions** tab → **Sync stock from Discord** → **Run workflow**. A green run means it worked. If it's red, open the run: the error says what's wrong (bad token, bot can't see the channel, intent off).

To run a sync on your own computer instead (PowerShell):
```
$env:DISCORD_BOT_TOKEN = "your-token"; python sync_stock.py; python build.py
```

## Stock (manual)

You can still add stock for lists your channel doesn't have an embed for (for example `minecon` or `other_capes`) straight in `_src/stock.json`:
```json
"minecon": [
  { "name": "Abc", "price": "$1,200", "status": "available", "cape": "Minecon 2013" }
]
```
Then run `python build.py`, commit and push. Lists that come from Discord (`three_char`, `four_letter`, `clean`) are overwritten on the next sync, so change those in Discord.

## Cape codes (Other Capes)

Other Capes lists cape codes, one entry per cape, named the way NameMC names it:
```json
"other_capes": [
  { "name": "Purple Heart", "price": "$12", "status": "available" }
]
```
A "Capes" post in the stock channel works too: one cape per line, like `Purple Heart - $12`.

Each card shows the cape's picture, and the 3D preview puts the cape on the player. For a new cape, save its texture
(the 64x32 PNG from the cape's NameMC page) as `_src/capes/purple-heart-texture.png` (the name in lowercase, spaces as `-`),
then run `python _src/tools/make_capes.py` and `python build.py`. A cape without a picture still lists, with a Buy link.

## Editing text

- Page text: `_src/pages/*.html`
- FAQ questions: `_src/faq.json`
- The Discord links and the stats: `_src/config.json`
- Page titles and descriptions (what shows in Google): the `PAGES` list at the top of `build.py`

Always run `python build.py` after editing. Folders starting with `_` or `.` are not published by GitHub Pages.

## Previewing locally

```
python -m http.server 8080
```
Then open http://localhost:8080.

## One-time setup after the first deploy

1. **HTTPS:** in GitHub, go to repo Settings → Pages, set the custom domain to `iguanaalts.com` and tick **Enforce HTTPS** once it's available.
2. **www:** at your domain registrar, add a `CNAME` record: `www` → `<your-github-username>.github.io`.
3. **Google Search Console:** add `iguanaalts.com` at https://search.google.com/search-console, verify it (DNS TXT record), go to Sitemaps and submit `sitemap.xml`, then use URL Inspection → Request indexing on the homepage and each product page.

## Iguana+ page

- Text: `_src/pages/plus.html`. Questions: `_src/faq.json`, key `plus`.
- Price: `_src/config.json`, key `plus`. `queue_fee` is in coins and `coin_price_usd` turns it into dollars. It isn't synced with the bot, so change it here when you change it there.
- Claim cards: `_src/snipes.json`, front card first. Four show at a time and the deck cycles through the rest. The skins are in `assets/images/mc/snipes/`.


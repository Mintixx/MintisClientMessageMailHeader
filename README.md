# Mintis content

This repository holds everything the **Mintis launcher** shows that is not part of the program itself: news, mail and
partner servers. The launcher downloads these files every time it loads them, so **editing a file here changes every
launcher. No rebuild needed.**

The repo must stay **public**: the launcher reads it without a token.

## How it connects

```
  you edit a file here ──push──▶  GitHub  ──raw.githubusercontent.com──▶  Mintis launcher
  (this repo)                                                                    ▲
                                                                                 │ updates
  you push a tag like v2.1.0 ──▶ MintisDataBase repo ──▶ GitHub Release ─────────┘
  (launcher source)               (Actions builds installers)
```

Launcher versions and content are independent: content changes go live immediately, launcher updates go through a release
(see the README in the MintisDataBase repo).

## Files

| File | What it controls | Rules |
|---|---|---|
| `MintisNews.json` | News cards (Home and News page) | up to 100 posts. May be completely empty for "no posts" |
| `MintisMail.json` | Mail menu (envelope icon) | up to 100 messages. Must not be empty; use `[]` for none |
| `Patneredserver.json` | Partner servers on the Servers page | **at most 4**, unique hosts |
| `schema/*.schema.json` | The exact rules for each file above | do not edit unless the launcher changes |
| `scripts/validate.py` | Checks the files against the schemas | see "Check your edit" |

> The file names (including the spelling `Patneredserver.json`) are what already-installed launchers download.
> **Do not rename or move them**, or old launchers will stop seeing your content.

Images go in this repo too. Write the path in the post (`"image": "images/update.png"`), or a full
`https://raw.githubusercontent.com/...` link. Images from any other website are rejected.

### News: `MintisNews.json`

Required: `title`, `tag`, and the text. Give the text either as one `message`, **or** as `line_1`, `line_2`, ... (one per
paragraph), never both.

```json
{
  "id": "winter-event-2026",
  "title": "Winter event is live",
  "tag": "EVENT",
  "summary": "Short preview shown on the card (max 240 characters).",
  "line_1": "First paragraph.",
  "line_2": "Second paragraph.",
  "image": "images/winter-event.png",
  "skinImage": "skinmc.png",
  "background": "#123456"
}
```

Add it as another item of the list (comma between items). Optional fields: `id`, `summary`, `image`, `skinImage`, `background`.
Keep `id` unique and never reuse one.

### Mail: `MintisMail.json`

Required: a subject (`title`) and a text (`message`).

```json
{
  "id": "maintenance-2026-12",
  "title": "Maintenance tonight",
  "message": "Servers restart at 22:00 CET.",
  "from": "Mintis Team",
  "sentAt": "2026-12-01",
  "head": "Notch",
  "image": "images/maintenance.png",
  "pinned": true
}
```

`head` is a Minecraft username, a UUID, or `active` (the player who is signed in). `pinned: true` keeps it at the top.
`subject` and `body` are accepted instead of `title` and `message`.

### Partner servers: `Patneredserver.json`

All four fields are required. The order here is the display order.

```json
{
  "name": "Hypixel",
  "host": "mc.hypixel.net",
  "tag": "Minigames",
  "color": "#FFAA00"
}
```

`tag` must be one of `Minigames`, `PvP`, `MMORPG`, `Anarchy`, `Survival`. `host` is only the address (optionally `:port`),
without `https://`. `color` is six hex digits.

## Check your edit

Every push and pull request runs the **Validate content** workflow (Actions tab). A red cross shows which file and field is wrong.
To check before pushing:

```bash
pip install jsonschema
python3 scripts/validate.py
```

A yellow warning about a missing image means the file is not in this repo yet; the launcher would show a broken image.

## Undo a bad content change

On GitHub open **Commits**, click the bad commit, then **Revert**, and merge. Launchers pick the old content up again the
next time they load it. If a launcher cannot reach the feed at all, it shows the last copy it saved.

## Test a change before it goes live

1. Make a branch, edit the file there and push it. Run `python3 scripts/validate.py` locally or watch the workflow.
2. To see it inside the launcher, in the launcher repo temporarily change `CONTENT_REPO.branch` in `shared/config.ts` to your
   branch name, run `npm run dev`, and change it back afterwards.

## Troubleshooting

- **The launcher shows no news.** Open `https://raw.githubusercontent.com/Mintixx/MintisClientMessageMailHeader/refs/heads/main/MintisNews.json`
  in a browser. 404 means the repo is private or the file was renamed. If it loads, run the validator. One bad field makes
  the launcher reject the whole file.
- **A change does not appear.** Use the file's `main` branch (the launcher reads `main`). GitHub's raw links can take a minute
  to refresh. Restart the launcher.
- **An image is missing.** Check the path and capitals (`Image.PNG` is not `image.png`), and that the file is committed.
- **Update not detected / checksum mismatch.** Those belong to launcher releases. See the README in the MintisDataBase repo.

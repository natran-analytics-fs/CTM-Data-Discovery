# CTM Contact-List Wiper

A tiny, dependency-free Python tool that **removes every contact from a CallTrackingMetrics
contact list** while keeping the list itself (same ID). You then upload the replacement
contacts via **CSV in the CTM UI**.

It uses the CTM REST API endpoint:
`DELETE /api/v1/accounts/{account_id}/lists/{list_id}/remove_all_contacts`

## Setup

No installs needed (uses the Python standard library). Credentials live in **`secrets.env`**
in this folder — the script and the launcher read it automatically:

```
export CTM_ACCESS_KEY=your_access_key
export CTM_SECRET_KEY=your_secret_key
export CTM_ACCOUNT_ID=448519
```

To change a key, edit the value in `secrets.env`. Get keys from the CTM UI:
**Settings → Account Settings**. Auth is HTTP Basic.

> **Keep `secrets.env` private.** It is git-ignored, but this folder is named "…Shared" —
> if it syncs to anyone else, regenerate the secret key in CTM. Environment variables of the
> same name override the file if you prefer not to use it.

## Easiest: double-click

Double-click **`Wipe CTM Contacts.command`** in Finder. It opens Terminal and walks you
through it: paste the List ID → see the list's name/details → confirm yes/no → done.

- The **first time**, it asks for your API keys once and offers to save them to
  `~/.ctm/credentials` (readable only by you) so you never re-enter them.
- After that, the first thing it asks for is the **List ID**.

> If macOS blocks it the first time ("unidentified developer"), right-click the file →
> **Open** → **Open**. You only need to do that once.

## Or from the command line

```bash
# 1. (optional) find the List ID:
python3 wipe_list.py --show-lists

# 2. wipe a list — paste the CLS... ID when prompted, or pass it as an argument:
python3 wipe_list.py
python3 wipe_list.py CLS96B439815AF3EDF34EE793442D6C85DB5B35762CE441FE27
```

By default it will:
1. Validate the list and show its **name and contact count**.
2. Ask you to **type `yes`** to confirm.
3. Wipe all contacts, then verify the list is empty.

No backup is taken by default (it would page through the entire list and is slow for big
lists). Add `--backup` to save a JSON copy to `./backups/` first.

### Flags

| Flag | Effect |
|---|---|
| `--show-lists` | Print all lists (id + name) and exit |
| `--dry-run` | Show what would happen; change nothing |
| `--yes` | Skip the y/n confirmation |
| `--backup` | Save all contacts to a JSON file before wiping (slow for big lists) |

## After wiping

Upload the new contacts in the **CTM UI**: open the contact list → import the CSV.
(The API has no bulk-CSV endpoint — only one-contact-at-a-time `add_contact` — so the UI
importer is the simplest path for a fresh CSV.)

## Notes

- **Destructive & live.** This deletes real contacts on account `448519`. The backup is your
  undo: re-add from `backups/…json` if needed.
- Rate limit is 10 req/sec; the backup paging self-throttles.
- The list ID and its triggers/dialers/SMS associations are preserved — only the contacts go.

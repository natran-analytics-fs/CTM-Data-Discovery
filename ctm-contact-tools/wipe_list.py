#!/usr/bin/env python3
"""
wipe_list.py — Remove ALL contacts from a CallTrackingMetrics (CTM) contact list.

What it does (in order):
  1. Looks up the list to validate the ID and show its name + contact count.
  2. Asks you to confirm (y/n).
  3. Calls  DELETE /lists/{id}/remove_all_contacts  — wipes contacts, KEEPS the list (same ID).
  4. Verifies the list is now empty.
  (Use --backup to first save a JSON copy of all contacts; off by default because it
   pages through the whole list and is slow for big lists.)

You then upload the new contacts via CSV in the CTM UI.

Auth is HTTP Basic and is read from the environment — keys are NEVER stored in this file:
    export CTM_ACCESS_KEY=your_access_key
    export CTM_SECRET_KEY=your_secret_key
    export CTM_ACCOUNT_ID=448519        # optional, defaults to 448519

Usage:
    python3 wipe_list.py                  # prompts you to paste the List ID
    python3 wipe_list.py CLS....          # pass the List ID as an argument
    python3 wipe_list.py --show-lists     # print all lists (id + name) so you can find the ID
    python3 wipe_list.py CLS.... --dry-run   # show what would happen, change nothing
    python3 wipe_list.py CLS.... --yes       # skip the y/n confirmation
    python3 wipe_list.py CLS.... --backup    # save a JSON backup first (slow for big lists)
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

HOST = os.environ.get("CTM_API_HOST", "api.calltrackingmetrics.com")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(SCRIPT_DIR, "backups")
RATE_DELAY = 0.12  # ~8 req/sec, safely under CTM's 10 req/sec limit

# Credentials: the environment wins; otherwise we read a local secrets file.
ACCESS = os.environ.get("CTM_ACCESS_KEY")
SECRET = os.environ.get("CTM_SECRET_KEY")
ACCOUNT_ID = os.environ.get("CTM_ACCOUNT_ID")


def _load_secrets_file():
    """Fill ACCESS/SECRET/ACCOUNT_ID from a local secrets file if not set in env."""
    global ACCESS, SECRET, ACCOUNT_ID
    candidates = [
        os.path.join(SCRIPT_DIR, "secrets.env"),
        os.path.join(SCRIPT_DIR, ".env"),
        os.path.join(SCRIPT_DIR, "secret.md"),
        os.path.expanduser("~/.ctm/credentials"),
    ]
    aliases = {
        "CTM_ACCESS_KEY": "ACCESS", "ACCESS_KEY": "ACCESS", "ACCESS KEY": "ACCESS",
        "CTM_SECRET_KEY": "SECRET", "SECRET_KEY": "SECRET", "SECRET KEY": "SECRET",
        "CTM_ACCOUNT_ID": "ACCT", "ACCOUNT_ID": "ACCT", "ACCOUNT ID": "ACCT",
    }
    found = {}
    for path in candidates:
        if not os.path.isfile(path):
            continue
        try:
            with open(path) as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if line[:7].lower() == "export ":
                        line = line[7:]
                    if "=" in line:
                        k, v = line.split("=", 1)
                    elif ":" in line:
                        k, v = line.split(":", 1)
                    else:
                        continue
                    key = aliases.get(k.strip().upper())
                    v = v.strip().strip('"').strip("'")
                    if key and v and key not in found:
                        found[key] = v
        except OSError:
            continue
        if found:
            break  # first file that yields anything wins
    if ACCESS is None and "ACCESS" in found:
        ACCESS = found["ACCESS"]
    if SECRET is None and "SECRET" in found:
        SECRET = found["SECRET"]
    if ACCOUNT_ID is None and "ACCT" in found:
        ACCOUNT_ID = found["ACCT"]


_load_secrets_file()
ACCOUNT_ID = ACCOUNT_ID or "448519"
BASE = f"https://{HOST}/api/v1/accounts/{ACCOUNT_ID}"


def die(msg, code=1):
    print(f"\nERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def require_keys():
    if not ACCESS or not SECRET:
        die("Missing API keys. Put them in secrets.env next to this script:\n"
            f"    {os.path.join(SCRIPT_DIR, 'secrets.env')}\n"
            "  containing:\n"
            "    CTM_ACCESS_KEY=your_access_key\n"
            "    CTM_SECRET_KEY=your_secret_key\n"
            "  (environment variables of the same name also work).", code=2)


def api(method, path, query=None):
    """Make an authenticated request. Returns (status_code, parsed_json_or_None, raw_bytes)."""
    url = f"{BASE}/{path.lstrip('/')}"
    if query:
        url += "?" + urllib.parse.urlencode(query)
    token = base64.b64encode(f"{ACCESS}:{SECRET}".encode()).decode()
    req = urllib.request.Request(url, method=method)
    req.add_header("Authorization", f"Basic {token}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw, status = resp.read(), resp.status
    except urllib.error.HTTPError as e:
        raw, status = e.read(), e.code
    except urllib.error.URLError as e:
        die(f"Network failure calling {method} {url}: {e}", code=2)
    data = None
    if raw:
        try:
            data = json.loads(raw.decode())
        except Exception:
            data = None
    return status, data, raw


def get_list(list_id):
    status, data, raw = api("GET", f"lists/{list_id}")
    if status == 404:
        die(f"No contact list found with ID '{list_id}' on account {ACCOUNT_ID}.")
    if status >= 400 or not data:
        die(f"Could not fetch list {list_id} (HTTP {status}): {raw[:300]!r}")
    return data.get("list", data) if isinstance(data, dict) else data


def list_name_of(obj):
    if not isinstance(obj, dict):
        return "(unknown)"
    return obj.get("name") or obj.get("contact_list", {}).get("name") or "(unnamed)"


def count_from_list_obj(obj):
    if not isinstance(obj, dict):
        return None
    for k in ("contact_count", "contacts_count", "total_contacts",
              "number_of_contacts", "contacts_size", "size", "count"):
        v = obj.get(k)
        if isinstance(v, int):
            return v
    return None


def get_all_contacts(list_id, per_page=250):
    """Page through every contact in the list."""
    contacts, page = [], 1
    while True:
        status, data, raw = api("GET", f"lists/{list_id}/contacts",
                                query={"page": page, "per_page": per_page})
        if status >= 400 or not isinstance(data, dict):
            die(f"Could not fetch contacts (HTTP {status}): {raw[:300]!r}")
        batch = data.get("contacts") or data.get("objects") or []
        contacts.extend(batch)
        total_pages = data.get("total_pages")
        if not batch or (total_pages and page >= int(total_pages)):
            break
        page += 1
        time.sleep(RATE_DELAY)
    return contacts


def show_lists():
    rows, page = [], 1
    while True:
        status, data, raw = api("GET", "lists", query={"page": page})
        if status >= 400 or not isinstance(data, dict):
            die(f"Could not fetch lists (HTTP {status}): {raw[:300]!r}")
        batch = data.get("contact_lists") or data.get("lists") or data.get("objects") or []
        rows.extend(batch)
        total_pages = data.get("total_pages")
        if not batch or (total_pages and page >= int(total_pages)):
            break
        page += 1
        time.sleep(RATE_DELAY)
    if not rows:
        print("No contact lists found on this account.")
        return
    print(f"\nContact lists on account {ACCOUNT_ID} ({len(rows)} total):\n")
    for li in rows:
        cnt = count_from_list_obj(li)
        cnt = f"[{cnt} contacts]" if cnt is not None else ""
        print(f"  {li.get('name', '(unnamed)')}   {cnt}")
        print(f"      {li.get('id', '?')}")
    print()


def main():
    ap = argparse.ArgumentParser(
        description="Wipe ALL contacts from a CTM contact list (keeps the list itself).")
    ap.add_argument("list_id", nargs="?",
                    help="The contact list ID (CLS...). If omitted, you'll be prompted.")
    ap.add_argument("--show-lists", action="store_true",
                    help="Print all contact lists (id + name) and exit.")
    ap.add_argument("--yes", action="store_true",
                    help="Skip the typed-name confirmation.")
    ap.add_argument("--backup", action="store_true",
                    help="Save all contacts to a JSON file before wiping (slow for big lists).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Show what would happen; make no changes.")
    args = ap.parse_args()

    require_keys()
    print(f"Account: {ACCOUNT_ID}   Host: {HOST}")

    if args.show_lists:
        show_lists()
        return

    list_id = args.list_id or input("\nPaste the List ID (CLS...): ").strip()
    if not list_id:
        die("No List ID provided.")

    obj = get_list(list_id)
    name = list_name_of(obj)
    print("\n--- List details ---")
    print(f"  Name:        {name}")
    print(f"  ID:          {list_id}")
    desc = obj.get("description") if isinstance(obj, dict) else None
    if desc:
        print(f"  Description: {desc}")
    pre_count = count_from_list_obj(obj)
    if pre_count is not None:
        print(f"  Contacts:    {pre_count}")
    print("--------------------")

    # ---- Count (fast: straight from the list detail, no paging) ----
    count = count_from_list_obj(obj)

    # ---- Optional backup (OFF by default; slow for big lists) ----
    if args.backup:
        print("Backing up all contacts first (this can take a while for big lists)...")
        contacts = get_all_contacts(list_id)
        count = len(contacts)
        os.makedirs(BACKUP_DIR, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(BACKUP_DIR, f"contacts_{list_id}_{ts}.json")
        with open(path, "w") as f:
            json.dump({"list_id": list_id, "name": name, "account_id": ACCOUNT_ID,
                       "backed_up_at": ts, "count": count, "contacts": contacts},
                      f, indent=2)
        print(f"Backed up {count} contact(s) -> {path}")

    if count == 0:
        print("\nThis list already has 0 contacts. Nothing to wipe.")
        return

    n = count if count is not None else "all"
    if args.dry_run:
        print(f"\n[DRY RUN] Would DELETE {n} contact(s) from '{name}'. No changes made.")
        return

    # ---- Confirm ----
    if not args.yes:
        print(f"\n  This will permanently remove {n} contact(s) from '{name}'.")
        print("  The list itself is kept (same ID).")
        answer = input("  Remove ALL contacts from this list? Type 'yes' to confirm: ").strip().lower()
        if answer not in ("yes", "y"):
            print("\nNot confirmed. Nothing was changed.")
            return

    # ---- Wipe ----
    status, data, raw = api("DELETE", f"lists/{list_id}/remove_all_contacts")
    if status >= 400:
        die(f"Wipe failed (HTTP {status}): {raw[:300]!r}")
    print(f"Wipe request sent (HTTP {status}).")

    # ---- Verify (fast: re-read the list's contact count, no paging) ----
    time.sleep(1)
    remaining = count_from_list_obj(get_list(list_id))
    if remaining == 0:
        print(f"\nDone. '{name}' now has 0 contacts.")
        print("Next: upload the new contacts via CSV in the CTM UI.")
    elif remaining is None:
        print("\nWipe request sent. Could not read the updated count — verify in the CTM UI.")
    else:
        print(f"\nNote: list still reports {remaining} contact(s) "
              "(may take a moment to update). Re-check in the CTM UI.")


if __name__ == "__main__":
    main()

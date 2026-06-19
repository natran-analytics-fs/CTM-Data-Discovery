#!/bin/bash
#
# Wipe CTM Contacts.command
# Double-click this file to open Terminal and wipe all contacts from a CTM contact list.
# Flow:  paste List ID  ->  see list name/details  ->  confirm yes/no  ->  deleted  ->  done.
#
# API keys are read from the environment, or from ~/.ctm/credentials (created on first run).
# They are never stored inside this file.

# Run from this script's own folder so it finds wipe_list.py next to it.
cd "$(dirname "$0")" || { echo "Could not change to script folder."; exit 1; }

clear
echo "==================================================="
echo "        CTM  -  Wipe All Contacts From a List"
echo "==================================================="
echo

# --- Need python3 ---
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is not installed."
  echo "Install Apple's command line tools, then try again:"
  echo "    xcode-select --install"
  echo
  read -r -n 1 -s -p "Press any key to close..."
  echo
  exit 1
fi

# --- Load API keys (local secrets.env first, then saved ~/.ctm/credentials) ---
CRED_FILE="$HOME/.ctm/credentials"
if [ -z "$CTM_ACCESS_KEY" ] || [ -z "$CTM_SECRET_KEY" ]; then
  [ -f "./secrets.env" ] && . "./secrets.env"
fi
if [ -z "$CTM_ACCESS_KEY" ] || [ -z "$CTM_SECRET_KEY" ]; then
  [ -f "$CRED_FILE" ] && . "$CRED_FILE"
fi

if [ -z "$CTM_ACCESS_KEY" ] || [ -z "$CTM_SECRET_KEY" ]; then
  echo "One-time setup: enter your CTM API keys."
  echo "(Find them in CTM:  Settings > Account Settings.)"
  echo
  read -r -p "  Access Key: " CTM_ACCESS_KEY
  read -r -s -p "  Secret Key: " CTM_SECRET_KEY
  echo
  echo
  read -r -p "Save these so you don't re-enter next time? [y/N]: " SAVE
  if [[ "$SAVE" =~ ^[Yy] ]]; then
    mkdir -p "$HOME/.ctm"
    printf 'export CTM_ACCESS_KEY=%q\nexport CTM_SECRET_KEY=%q\n' \
      "$CTM_ACCESS_KEY" "$CTM_SECRET_KEY" > "$CRED_FILE"
    chmod 600 "$CRED_FILE"
    echo "Saved to $CRED_FILE (only you can read it)."
  fi
  echo
fi
export CTM_ACCESS_KEY CTM_SECRET_KEY
[ -n "$CTM_ACCOUNT_ID" ] && export CTM_ACCOUNT_ID

# --- Run the tool (prompts for the List ID, shows details, confirms, deletes) ---
python3 ./wipe_list.py
STATUS=$?

echo
echo "---------------------------------------------------"
[ $STATUS -ne 0 ] && echo "Finished with errors (exit code $STATUS)."
read -r -n 1 -s -p "Press any key to close this window..."
echo

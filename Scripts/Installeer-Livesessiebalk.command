#!/bin/bash
cd "$(dirname "$0")" || exit 1
python3 update_live_session_banner.py
printf '\nDruk op Enter om te sluiten.'
read -r

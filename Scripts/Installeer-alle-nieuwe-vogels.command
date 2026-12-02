#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
trap 'read -r -p "Druk op Enter om te sluiten."' EXIT
printf 'Birder: alle negen reeksen importeren (180 soorten, 360 beelden).\nGeen beeldgeneratie of API-sleutel. Bestaande illustraties blijven behouden.\n'
python3 -m venv .illustration-import-venv || exit 1
if ! .illustration-import-venv/bin/python -c 'from PIL import Image' 2>/dev/null; then
    .illustration-import-venv/bin/python -m pip install 'Pillow>=10,<13' || exit 1
fi
printf '\n1. Alle reeksen installeren\n2. Onderbroken import terugdraaien\n3. Alleen controleren of alle bestanden aanwezig zijn\n'
read -r -p 'Keuze [1]: ' keuze
case "$keuze" in
    ''|1) .illustration-import-venv/bin/python Scripts/import_all_chat_series.py ;;
    2) .illustration-import-venv/bin/python Scripts/import_all_chat_series.py --recover ;;
    3) .illustration-import-venv/bin/python Scripts/import_all_chat_series.py --check-only ;;
    *) printf 'Ongeldige keuze. Niets gewijzigd.\n'; exit 1 ;;
esac

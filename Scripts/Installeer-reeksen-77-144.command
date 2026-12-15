#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
trap 'read -r -p "Druk op Enter om te sluiten."' EXIT
printf 'Birder: illustraties uit reeksen 77–144 toevoegen (reeks 144: deel 1).\nBestaande illustraties blijven behouden.\n'
python3 -m venv .illustration-import-venv || exit 1
if ! .illustration-import-venv/bin/python -c 'from PIL import Image' 2>/dev/null; then
    .illustration-import-venv/bin/python -m pip install 'Pillow>=10,<13' || exit 1
fi
printf '\n1. Ontbrekende illustraties installeren\n2. Onderbroken import terugdraaien\n3. Alleen bestanden controleren\n'
read -r -p 'Keuze [1]: ' keuze
case "$keuze" in
    ''|1) .illustration-import-venv/bin/python Scripts/import_chat_series_77_144.py ;;
    2) .illustration-import-venv/bin/python Scripts/import_chat_series_77_144.py --recover ;;
    3) .illustration-import-venv/bin/python Scripts/import_chat_series_77_144.py --check-only ;;
    *) printf 'Ongeldige keuze. Niets gewijzigd.\n'; exit 1 ;;
esac

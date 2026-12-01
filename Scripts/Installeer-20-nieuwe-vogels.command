#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
trap 'read -r -p "Druk op Enter om te sluiten."' EXIT
printf 'Birder: de 40 goedgekeurde illustraties importeren. Geen beeldgeneratie.\n'
python3 -m venv .illustration-import-venv || exit 1
if ! .illustration-import-venv/bin/python -c 'from PIL import Image' 2>/dev/null; then
    .illustration-import-venv/bin/python -m pip install 'Pillow>=10,<13' || exit 1
fi
printf '1. Illustraties toevoegen\n2. Onderbroken import terugdraaien\n'
read -r -p 'Keuze [1]: ' keuze
case "$keuze" in
    ''|1) .illustration-import-venv/bin/python Scripts/import_chat_illustrations.py ;;
    2) .illustration-import-venv/bin/python Scripts/import_chat_illustrations.py --recover ;;
    *) printf 'Ongeldige keuze. Niets gewijzigd.\n'; exit 1 ;;
esac

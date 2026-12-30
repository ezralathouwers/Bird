#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
trap 'read -r -p "Druk op Enter om te sluiten."' EXIT
printf 'Birder: Overzichten v12.1 buildherstel installeren over v12.\n1. Update installeren\n2. Onderbroken update terugdraaien\n'
read -r -p 'Keuze [1]: ' keuze
case "$keuze" in
 ''|1) python3 Scripts/install_recaps_v121_fix.py ;;
 2) python3 Scripts/install_recaps_v121_fix.py --recover ;;
 *) printf 'Ongeldige keuze.\n'; exit 1 ;;
esac

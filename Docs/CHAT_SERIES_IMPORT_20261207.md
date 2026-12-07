# Alle gedownloade illustraties installeren — t/m reeks 76

1. Zet alle gedownloade illustratie-ZIPs samen in één map, bijvoorbeeld
   `Birder illustraties`. Uitgepakte reeksen mogen ook in die map staan.
2. Pak de nieuwe `Birder-illustraties-reeksen-1-76-import.zip` uit.
3. Open `Scripts/Installeer-reeksen-1-76.command` en kies **1**.
4. Kies je **huidige volledige app-projectmap**, waarin
   `BirdingCompanion.xcodeproj` staat. Kies daarna de map met je illustraties.
5. Wacht op **Klaar**. Open datzelfde project in Xcode en bouw de app opnieuw
   voor je iPhone. Verwijder de bestaande app niet.

Deze nieuwe installer omvat reeksen 1–76, de eerste 20 vogels (Muskuseend en
verder), en de gecorrigeerde Alagoaspauwies: 1674 beelden voor 837 soorten.
De oude negen-reekseninstaller blijft ongewijzigd beschikbaar; gebruik hier
de nieuwe versie. Reeds geïnstalleerde rollen worden overgeslagen en hoeven
niet opnieuw aanwezig te zijn in je downloadmap.

Er worden alleen ontbrekende rollen toegevoegd. Bestaande illustraties,
ook lokaal aangepaste of onvolledige rollen, worden behouden. Deze installer
vervangt dus geen bestaande afgekeurde versie; meld dat afzonderlijk voor
een gerichte correctie. Alleen de gecorrigeerde Alagoaspauwies-bronhashes
komen in aanmerking bij een nog ontbrekende rol.

Voor installatie worden alle benodigde PNGs gecontroleerd op hun exacte
geregistreerde SHA-256-hash, soort-ID, afmetingen en transparantie. Een
ontbrekend bestand stopt de import vóór wijzigingen; de foutmelding noemt
de soort en reeks. Gebruik de bestaande downloadlinks in deze chat voor
eventuele ontbrekende pakketten. Geen automatische downloads of generatie.

De import gebruikt de bestaande vergrendelde, gefaseerde transactie met
herstelkopie van het manifest in `.artwork-api/repair-import-backups`.
Bij een onderbroken import: kies **2**, daarna opnieuw **1**. Opnieuw
uitvoeren behoudt eerder geïnstalleerde beelden. De opdracht tot installatie
geldt als bulkacceptatie van deze exacte bronhashes; individuele
anatomie-/plumagecontrole wordt niet geclaimd. Bronmetadata blijft ongewijzigd.

Je hoeft geen `PrivateBirdLifeRanges`, resources of andere mappen te kopiëren.
Broncode, signing, privékaarten en waarnemingen worden niet gewijzigd.
Python 3 en Pillow zijn nodig; de launcher installeert Pillow zo nodig eenmalig
in zijn eigen virtuele omgeving. De illustratie-import zelf werkt offline.

Verificatie: importtests met tijdelijke appmappen voor bestaande beelden,
herhaald uitvoeren, ontbrekende bronnen, oude duplicaten en herstel bij een
onderbreking; inventariscontrole van alle 1674 rollen en ZIP-integriteit.
Native Xcode-build/toestelcontrole is in deze Linux-omgeving niet uitgevoerd.

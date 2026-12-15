# Illustraties installeren — reeksen 77–144

1. Zet je gedownloade illustratie-ZIPs in één verzamelmap. Submappen en
   uitgepakte reeksen zijn toegestaan; je hoeft de PNGs niet samen te voegen.
2. Pak `Birder-illustraties-reeksen-77-144-import.zip` uit.
3. Open `Scripts/Installeer-reeksen-77-144.command` en kies **1**.
4. Kies je **huidige volledige app-projectmap**, waarin
   `BirdingCompanion.xcodeproj` staat. Kies daarna je verzamelmap met illustraties.
5. Wacht op **Klaar**. Open datzelfde project in Xcode, selecteer je iPhone
   en kies **Product > Run (⌘R)**. Alleen Build (⌘B) installeert geen appupdate.
   Verwijder je bestaande app niet.

Dit kleine installatiepakket bevat de importer en de exacte lijst van 1340
beelden voor 670 soorten; de PNGs zelf komen uit je al gedownloade reeksen.
Alle 68 downloadlinks staan in `Download-reeksen-77-144.html`.
Gebruik de volledige ZIPs voor reeksen 80, 101 en 108; hun oudere deelpakketten
zijn daarin opgenomen. Reeks 100 heeft 18 beelden; Bolles laurierduif is
overgeslagen. Reeks 144 bevat voorlopig alleen de bruinkraaggierzwaluw,
standaard en dynamisch. De 18 nog niet gemaakte beelden worden niet verwacht.

De importer voegt uitsluitend ontbrekende rollen toe. Bestaande illustraties,
ook eerdere of lokaal aangepaste versies, blijven behouden en hoeven niet meer
in de downloadmap te staan. Dat bewaart ook eerdere versies van de blonde ruiter.
Dit pakket vervangt geen bestaande afgekeurde illustratie. De installer voor
reeksen 1–76 blijft beschikbaar en wordt niet gewijzigd.

Vooraf worden alle benodigde PNGs gecontroleerd op hun exacte geregistreerde
SHA-256, soort-ID, formaat, afmetingen en transparantie. Een ontbrekend of
gewijzigd bestand stopt de import vóór installatie en noemt de soort en reeks.
Oude en nieuwe downloads mogen samen staan: de exacte versie wordt gezocht.
Zoeken gebeurt maximaal vijf mapniveaus diep, zonder symlinks te volgen.
Er worden geen ZIP-bestanden naar willekeurige paden uitgepakt.

De bestaande vergrendelde, gefaseerde import bewaart een herstelkopie van het
manifest in `.artwork-api/repair-import-backups`. Mislukte transacties worden
teruggedraaid. Na een onderbroken import: kies **2**, daarna opnieuw **1**.
Opnieuw uitvoeren slaat eerder geïnstalleerde rollen over.

Deze installatieopdracht geldt als bulkacceptatie van uitsluitend deze exacte
bronhashes. Onafhankelijke anatomie-/plumagecontrole wordt niet geclaimd;
de individuele reviewvelden blijven onwaar. De oorspronkelijke kandidaatmetadata
en alle illustratiepakketten blijven behouden.

Je hoeft geen `PrivateBirdLifeRanges`, resources of andere mappen over te
zetten. Broncode, signing, privékaarten en waarnemingen worden niet gewijzigd.
Python 3 en Pillow zijn nodig; de launcher installeert Pillow zo nodig eenmalig
in een eigen virtuele omgeving. De illustratie-import zelf werkt offline.

Gecontroleerd: 11 importtests geslaagd, inclusief bestaande/aangepaste beelden,
gemengde submappen, ontbrekende bronnen, oudere duplicaten, herhaald uitvoeren
en herstel na een onderbreking. Alle 1340 originele PNGs zijn met de importer
geverifieerd op exacte hash, afmetingen en transparantie. Het uitgepakte
installatiepakket is afzonderlijk gebruikt om twee echte beelden in een
tijdelijke appmap te installeren en opnieuw uit te voeren. ZIP-integriteit,
Python-syntax en de shell-launcher zijn gecontroleerd. Een native Xcode-/iPhone-test
is in deze Linux-omgeving niet uitgevoerd.

# Natuurverbanden v3

1. Pak `Birder-Natuurverbanden-v3-update-20261224.zip` uit.
2. Open `Scripts/Installeer-Natuurverbanden-v3.command`, kies **1** en selecteer je
   bestaande projectmap met `BirdingCompanion.xcodeproj`.
3. Open datzelfde project in Xcode en installeer op je iPhone met **Product > Run (⌘R)**.

Dit is een cumulatieve update voor de vorige natuurversies en de ondersteunde
appversie van vóór Natuurverbanden. Illustraties uit v1/v2 zitten in het pakket;
er worden geen nieuwe illustraties gegenereerd. Het script controleert eerst alle
bestanden en bestaande bronversies, maakt een herstelkopie en kan een onderbroken
installatie terugdraaien. Afwijkende lokale broncode wordt niet overschreven.
Bestaande vogels, waarnemingen, gezien-statussen, private kaarten en ondertekening
blijven behouden. Installeer geen oudere natuurupdate over deze versie heen.

## Vormgeving

- Ontdek heeft een eikelicoon met één vaste lijndikte.
- Natuurverbanden heeft een ronde zoekknop op dezelfde positie als Ontdek. Het veld
  verschijnt pas na tikken; sluiten herstelt de volledige lijst.
- Plantresultaten gebruiken dezelfde 64pt illustraties, 16pt serifnamen, 12pt
  ondertitels, 6pt verticale padding en 22pt statusbadges als vogelresultaten.
  Deze rij is ook gedeeld met natuurverbanden op de vogelpagina.
- Het overzicht behoudt de oorspronkelijke afbeeldingsgrootte. De volledige plant
  staat 50pt hoger en de takstudie 200pt hoger. Bij onvoldoende ruimte wordt de
  verschuiving begrensd aan de bovenrand om de illustratie niet af te snijden.
- Informatie: grotere Latijnse naam, categorie, intro, losse herkenningskaartjes
  inclusief verwarringskenmerken, en twee seizoenskolommen met gespatte kapitalen.
  Bij toegankelijkheidstekst worden de kolommen onder elkaar geplaatst.
- De verspreiding staat als tekst onderaan, zonder titel. De globale beschrijvingen
  zijn gidsinformatie, geen waarnemingslocaties. Er zijn geen geverifieerde
  botanische verspreidingspolygonen gebundeld: daarom wordt geen schijnnauwkeurige
  kaart getekend. De bestaande bronlinks blijven op Bronnen & licenties.
- Vogels heeft serifnamen, gespatte relatielabels, scheidingslijnen en pijlen op
  de hoogte van de titel. De overbodige introductie vervalt.
- Op de vogelpagina staan lijnen vóór en tussen de planten, niet na de laatste.
  De informatie vervaagt zacht boven het landschap zolang er nog meer te scrollen
  is; aan het einde verdwijnt de fade zodat de laatste tekst leesbaar blijft.

## Controle

De installatie is gecontroleerd met geïsoleerde projectkopieën voor v2, v1 en de
versie van vóór Natuurverbanden, inclusief herhaalde installatie, afwijkende lokale
broncode, behouden eigenaarsbestanden en herstel bij een onderbreking. De Swift-
syntaxis, projectstructuur, ZIP-inhoud, hashes en transparante illustraties zijn
statisch gecontroleerd. Xcode en een iOS-runtime ontbreken in deze Linuxomgeving;
native compilatie en de uiteindelijke plaatsing op iPhone blijven te controleren.

Uitgevoerde controles:

- `python Scripts/test_nature_v3_update.py`: 8 tests geslaagd.
- `python Scripts/build_nature_v3_update_bundle.py`: 71 payloadbestanden, ZIP-CRC
  geldig; 30 illustraties behouden met overeenkomende SHA-256 en echte alpha.
- Uitgepakte ZIP via `install_nature_v3_update.py --project <testproject>`:
  5 bestanden bijgewerkt over v2; tweede installatie wijzigt 0 bestanden.
- Tree-sitter Swift-parser voor de vier gewijzigde Swiftbestanden: geen syntaxfouten.
- OpenStep-parser voor `project.pbxproj`: geldige structuur.
- `bash -n Scripts/Installeer-Natuurverbanden-v3.command` en `git diff --check`: geslaagd.

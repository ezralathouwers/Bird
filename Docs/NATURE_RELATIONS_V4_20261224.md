# Natuurverbanden v4

1. Pak `Birder-Natuurverbanden-v4-update-20261224.zip` uit.
2. Open `Scripts/Installeer-Natuurverbanden-v4.command`, kies **1**, en selecteer je
   bestaande projectmap met `BirdingCompanion.xcodeproj`.
3. Open datzelfde project in Xcode en kies **Product > Run (⌘R)** voor je iPhone.

Dit is een cumulatieve update voor de vorige natuurversies en de ondersteunde
appversie van vóór Natuurverbanden. Het pakket bevat alle natuurillustraties.
Het controleert eerst bronversies en bestanden, bewaart herstelkopieën en kan een
onderbroken installatie terugdraaien. Afwijkende lokale broncode wordt niet
overschreven. Bestaande vogelillustraties, waarnemingen, gezien-statussen, private
kaarten en ondertekening blijven behouden. Oudere natuurinstallers niet nadien
opnieuw uitvoeren over deze versie.

## Gedrag

De overzichtsslider van bomen en struiken loopt in beide richtingen door via een
native UIPageViewController. Eén beschikbare afbeelding geeft geen swipe. De
volledige plant behoudt zijn positie; de takstudie staat nu 100pt lager dan in v3
(100pt boven de oorspronkelijke positie in plaats van 200pt). De bovenrand blijft
begrensd zodat lange afbeeldingen niet aan de paginarand worden afgesneden.

De natuurgids toont drie 44pt ronde categorieknoppen: blad met nerven voor bomen
en struiken, insect voor voeding, en landschap voor leefomgevingen. Alle lijnen
gebruiken dezelfde 0,7pt stroke. De vorige titel en regionale gezien-teller vervallen.
Zoeken blijft via de ronde knop rechtsboven beschikbaar en zoekt binnen de gekozen
categorie. Van categorie wisselen wist de vorige zoekterm.

Bomen en struiken hebben nog steeds detailpagina's en een bewaarde gezien-status.
Voeding en leefomgevingen zijn informatieve rijen, zonder detailpagina of seen-status.
De leefomgevingen en hun illustraties komen rechtstreeks uit de bestaande
HabitatSceneCatalog. Op de vogelpagina staan naast plantverbanden concrete
voedselverbanden en de bestaande brongekoppelde primaire/secundaire leefomgevingen.
Concept-habitatkoppelingen worden niet als bevestigde gidsinformatie gebruikt.
Voedselkoppelingen zijn een beknopte selectie voor de genoemde soorten, geen
volledige wereldwijde dieetdatabank en geen voorspelling van lokale aanwezigheid.

## Uitbreiding

Tien nieuwe bomen/struiken: hazelaar, haagbeuk, hulst, hondsroos, gewone braam,
gewone es, gewone esdoorn, veldesdoorn, grove den en fijnspar. Gewone braam is
expliciet een groep van nauw verwante soorten. Er zijn nu twintig plantitems.

Tien voedseltypes: insecten en rupsen, spinnen, regenwormen, slakken, zaden,
noten en eikels, bessen en fruit, vis, kleine zoogdieren en waterongewervelden.
De bronlinks blijven op Bronnen & licenties; er staan geen bronblokken in de gidsrijen.

Voor elk nieuw plantitem is één originele transparante botanische atlas gemaakt
met de ChatGPT-beeldgenerator: blad/naalden, volledige plant en tak met vruchten
of kegels. Het app-renderen selecteert de drie onafhankelijke atlasregio's. Dit
houdt de oorspronkelijke PNG intact en voorkomt drie kopieën van hetzelfde
bestand. De bestaande dertig originele plant-PNG's blijven bytegelijk behouden.
De nieuwe tien originelen hebben SHA-256, atlasregio's en alpha-informatie in
NatureArtworkProvenance.json. Technische en visuele compositiecontrole is uitgevoerd;
independentBotanicalReview blijft eerlijk false. Het is geen externe botanische
certificering. Geen foto's of externe illustraties overgenomen.

## Verificatie en beperking

De installer wordt getest over v3, v2, v1 en de ondersteunde pre-natuurversie,
met herhaalde installatie, onbekende broncode, herstel bij onderbreking en behoud
van eigenaarsbestanden. Daarnaast worden gids-ID's, voedselkoppelingen, twintig
plantitems, zestig beschikbare illustratierollen, alpha en de atlasgrenzen
gecontroleerd. Het Xcode-project moet de nieuwe NatureFoods.json precies eenmaal
als app-resource bevatten. Swift-syntaxis en projectstructuur worden statisch
gecontroleerd. Native tests voor zoeken, voedselkoppelingen, atlasgrenzen en het
cyclische pagineren zijn toegevoegd, maar hier niet uitgevoerd: Xcode en een
iOS-runtime ontbreken op deze Linuxmachine. Test uiteindelijke plaatsing en
swipes op iPhone.


Uitgevoerde controles:

- `python Scripts/test_nature_v4_update.py`: 10 tests geslaagd; installatie over
  v3/v2/v1/pre-natuur wijzigt respectievelijk 27/29/70/94 bestanden. Herhaling: 0.
- `python Scripts/build_nature_v4_update_bundle.py`: 93 payloadbestanden, geldige
  ZIP-CRC en overeenkomende SHA-256 voor alle payloadbestanden.
- Tree-sitter Swift-parser voor NatureViews, NatureElement, HabitatScene en
  Phase1Tests: geen syntaxfouten. Dit is geen native typecontrole of iOS-build.
- OpenStep-parser van het Xcode-project: geldige structuur, nieuwe voedselresource
  correct geregistreerd. De projectbijwerking is idempotent.
- `bash -n Scripts/Installeer-Natuurverbanden-v4.command`, Python bytecodecontrole
  van installer/builder/helper/tests, en `git diff --check`: geslaagd.

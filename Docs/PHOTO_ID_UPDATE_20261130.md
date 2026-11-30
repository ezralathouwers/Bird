# Foto ID verbeteren — 30 november 2026

De eigenaar meldt nul suggesties bij duidelijke foto's van Zwarte kraai en Grijs
paapje, met de melding “Geen herkenningssuggesties gevonden”. Beide zijn gedekt:
Corvus corone (BN02619) en Saxicola ferreus (BN09056) hebben elk één referentierij
in de bestaande, hash-gecontroleerde BioCLIP-lijst. De foto's zelf zijn niet
ontvangen; hun exacte scores en herkenningsuitkomst zijn hier niet gereproduceerd.

## In je huidige app installeren

1. Pak `Birder-FotoID-update-20261130.zip` uit.
2. Open `Scripts/Installeer-Veldupdate.command`, kies **1** en selecteer je
   **huidige volledige app-projectmap** met je illustraties en privékaarten.
3. Open hetzelfde project in Xcode, bouw opnieuw en installeer over de bestaande
   iPhone-app. Verwijder de app niet.
4. Test dezelfde twee foto's opnieuw. Gebruik zo nodig **Uitsnede aanpassen** en
   houd de hele vogel met een kleine rand eromheen in beeld.

Dit is een broncode-update met herstelkopieën. Illustraties, kaartbestanden,
waarnemingen, signing en app-identiteit blijven behouden. Foto's worden nog
steeds lokaal verwerkt; er is geen nieuwe dienst, API-sleutel of abonnement.
De bestaande geverifieerde modelcache blijft bruikbaar. Alleen als het model
nog niet lokaal aanwezig is, is de gebruikelijke eerste download nodig.

## Aangepakte oorzaken

- De RGB-voorbewerking kopieert de rasterrijen zonder de extra verticale
  UIKit-coördinatenspiegeling. EXIF-oriëntatie wordt nog steeds bij het decoderen
  toegepast. Transparante delen krijgen een witte ondergrond; RGB-kanalen en
  CLIP mean/std blijven dezelfde. De vierkwadrantentest moet op Apple-runtime
  bevestigen dat boven/onder en links/rechts intact blijven.
- De oude selectie vereiste cosine >=0,25 én minstens 0,025 voorsprong op elke
  afwijzingsklasse. Daardoor kon een bijna gelijke concurrent alle resultaten
  verwijderen. De nieuwe voorlopige selectie gebruikt minimum 0,20 en laat
  nabije concurrenten toe, met een expliciete onzekerheidsmelding.
- Niet-ondersteunde vogelrijen worden onderscheiden van zoogdieren en de vijf
  achtergrondklassen via de taxonomie in het reeds geverifieerde referentiepakket.
  Die worden dus niet meer op één hoop behandeld. Een niet-vogel die meer dan
  0,03 voorligt of een niet-ondersteunde vogel die meer dan 0,04 voorligt blijft
  reden om af te zien van die suggestie. Deze verschillen zijn cosinescores,
  geen kanspercentages. Ook een zeer zwakke beste vogel blijft afgewezen.
- Maximaal vijf unieke soorten binnen 0,08 van de beste passende vogel; elke
  suggestie voldoet ook afzonderlijk aan de minimum-/concurrentgrenzen. Er is
  geen geografische uitsluiting: locatie blijft uitsluitend de resultaatgroepen
  waarschijnlijk/onwaarschijnlijk/onbekend bepalen.
- Als de normale uitsnede geen resultaten geeft, probeert de dienst één keer
  een 1,25x ingezoomde middenuitsnede. Elke analyse gebruikt eigen scores en
  dezelfde selectie; scores van verschillende uitsneden worden niet opgeteld.
  Een gewone succesvolle analyse wordt niet vervangen door een andere uitsnede.
- **Uitsnede aanpassen** gebruikt de oorspronkelijke foto, zodat een te krappe
  uitsnede weer ruimer gemaakt kan worden. Tijdens analyse is die knop uitgeschakeld.
- Ongeldige afbeeldingsdata worden vóór modeldownload of compilatie afgewezen.

Lage scores of een kleine marge geven **Onzekere suggestie**, plus een korte
uitleg als alle suggesties onzeker zijn. Er worden geen observaties automatisch
toegevoegd. De gebruiker moet de soort altijd zelf controleren en bevestigen.

## Verificatie en grenzen

De gepinde referentiepack is opnieuw gedownload en op de bestaande SHA256
gecontroleerd: 10.869 vogelrijen, 4.457 zoogdierrijen en vijf achtergrondrijen.
De gepinde Core ML-modelkaart bevestigt 224px RGB met CLIP-normalisatie en een
768-dimensionale embedding. Modelgewichten en de labelmapping zijn niet veranderd.

XCTest-regressies zijn toegevoegd/aangepast voor nabije concurrenten, duidelijke
afwijzing, onzekere suggesties tot aan het schermmodel, de twee gemelde soorten,
maximaal vijf resultaten, RGB-kwadranten en transparante achtergronden. Deze
native tests en Core ML-inferentie zijn hier **niet uitgevoerd**: er is geen
Xcode/Apple-runtime. Er wordt geen gemeten nauwkeurigheidswinst geclaimd. De
drempels blijven voorlopige heuristieken die met echte foto's moeten worden getoetst.

Wel uitvoerbaar: Swift-syntaxcontrole, integriteit van het updatepakket en de
offline installatieregressies met behoud van lokale assets, signing en herhaalbaarheid.
Bij een hard onderbroken update kies je optie **2** om terug te draaien.

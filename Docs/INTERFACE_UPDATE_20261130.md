# Foto ID, locatiekeuze en sessieformulieren — 30 november 2026

Laatste thumbnailcorrectie: de leefomgevingskeuzelijst toont de illustraties
zonder het beige achtergrondvak. Randverbonden witte/ivoren papierpixels worden
alleen voor deze thumbnails transparant weergegeven, met een aparte cachevariant.
Ingesloten witte details en bestaande alpha blijven behouden. De bronatlassen,
manifesthashes en overige leefomgevingsweergaven blijven intact. Geen nieuwe
beelden of hergeneratie nodig. Een native pixelregressie is toegevoegd; die en
de visuele alphaweergave vereisen nog Xcode/iPhone-controle.

1. Pak `Birder-Interface-update-20261130.zip` uit.
2. Open `Scripts/Installeer-Veldupdate.command`, kies **1** en selecteer je
   **huidige volledige app-projectmap** met alle illustraties en privékaarten.
3. Bouw hetzelfde project opnieuw in Xcode en installeer over de bestaande
   iPhone-app. Verwijder de app niet.

De update bewaart broncodeherstelkopieën en behoudt observaties, app-identiteit,
signing, lokale illustraties en privékaarten. Er zijn geen nieuwe afbeeldingen,
modelbestanden, API-sleutels of Swift-pakketten nodig. De eerdere Foto ID-
verbeteringen blijven onderdeel van dit cumulatieve updatepakket.

## Foto ID

- Eén consistente afstand van **12pt** tussen Maak foto/Kies foto, tussen die
  knoppen en de foto, en tussen foto, Uitsnede aanpassen en Locatie toevoegen.
  De oude negatieve ondermarge onder de foto is vervangen door echte spacing.
- Boven Mogelijke vogels **10pt extra**, eronder van 24pt naar **4pt**.
  Resultaatgroepen en herkenningsgedrag blijven behouden.
- De locatiekiezer heeft bovenaan een zoekveld voor plaatsnaam of adres.
  Apple-geocoding zoekt na een korte typepauze (400ms). Maximaal vijf geldige,
  unieke zoekresultaten liggen over de kaart. Alleen aantikken selecteert een
  andere plek; typen alleen verandert de locatie niet. De kaart centreert op
  de geselecteerde coördinaten en de zoeknaam blijft de locatienaam.
- De kaart gebruikt de resterende hoogte; de bevestigings-/locatieknoppen
  staan eronder buiten een scrollcontainer. Het keuzevenster opent op volledige
  sheet-hoogte. Resultaten schuiven de knoppen niet naar beneden. Het toetsenbord
  sluit bij Zoeken of bij een gekozen plek. Alleen de zoekresultaten kunnen
  binnen hun kleine kaartoverlay scrollen.
- Een lege/afgebroken zoekopdracht ruimt resultaten op. Oude antwoorden mogen
  een recentere zoekopdracht niet overschrijven. Bij netwerkproblemen kun je
  nog op de kaart kiezen. Bevestigen wacht totdat de plaatsnaam/landbepaling klaar is.

Zoektermen worden voor deze expliciete plaatszoekfunctie naar Apples bestaande
geocodingdienst gestuurd. Fotoherkenning blijft lokaal; foto's worden daarvoor
niet geüpload. De zoekfunctie wijzigt de GPS-locatie van audio/logging niet.

## Sessies

- Het sessieoverzicht heeft **20pt minder ruimte** onder de header, dus boven
  de eerste sessie. De rijen, leefomgevingsillustraties en onderste padding
  behouden hun bestaande plaatsing binnen elke rij.
- In Sessie toevoegen is de afstand tussen de datumrij en kaart van 24pt naar
  **16pt** gegaan. In Sessie toevoegen/starten staan ook het locatietitelveld,
  Gebruik huidige locatie en de leefomgevingskeuze elk met 8pt minder tussenruimte.
  De aparte afstanden bij bestaande sessies bewerken blijven behouden.
- Datum blijft links; start- en einduur staan bij nieuwe voltooide sessies als
  groep rechts met minimaal 16pt extra tussenruimte na de datum. Op een te smal
  scherm blijft de bestaande horizontale scrollfallback beschikbaar.
- Leefomgeving opent een keuzelijst met **72×48pt illustratiethumbnails**,
  alfabetische namen, een vinkje bij de keuze en de optie Automatisch. Deze lijst
  gebruikt de bestaande atlasuitsneden/cache. Een standaard iOS-menu ondersteunt
  de bestaande asynchroon geladen SwiftUI-afbeeldingen niet betrouwbaar, daarom
  is het een apart keuzescherm met vaste header en scrollfade.
- Een keuze verandert alleen het sessieformulier; opslaan blijft nodig om die
  keuze vast te leggen. Annuleren van het formulier schrijft geen sessiegegevens.

De knoppen Gebruik huidige locatie delen voortaan één eigen omlijnd pijlicoon
met dezelfde fijne navigatiestroke, op Foto ID, Ontdek, waarnemings- en sessieformulieren.

## Verificatie en grenzen

Swift-syntax en het updatepakket worden gecontroleerd. De offline installer-
regressies testen bekende bronversies, behoud van signing/privébestanden,
herhaalbaarheid en terugdraaien. De drie nieuwe native zoektests behandelen
query-normalisatie, dubbele/ongeldige coördinaten, oude antwoorden en annuleren.

Er is hier geen Xcode/Apple-runtime. Native compilatie, echte Apple-geocoding,
thumbnailweergave en de zichtbare afstanden moeten nog op iPhone worden
gecontroleerd, ook met toetsenbord en grote tekst. Bij een onderbroken installatie
kies je optie **2** in het updatescript om de broncode te herstellen.

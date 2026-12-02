# Chatillustraties — 2 december 2026

70 nieuwe PNG-originelen voor 35 soorten, rechtstreeks met de ChatGPT-beeldgenerator gemaakt. Geen API-productiescripts, API-sleutel of appinstallatie. De eerdere negen reeksen zijn volgens de eigenaar succesvol geïnstalleerd; deze drie nieuwe reeksen blijven kandidaten.

| Reeks | Soorten | Beelden | Begin → einde | Pakket |
| --- | ---: | ---: | --- | --- |
| 10 | 15 | 30 | Amerikaanse torenvalk → Amethistzonnekolibrie | [ZIP](../Scripts/Birder-reeks-10-20261202.zip) |
| 11 | 15 | 30 | Amoerparadijsmonarch → Andamanendwergooruil | [ZIP](../Scripts/Birder-reeks-11-20261202.zip) |
| 12 | 5 | 10 | Andamanenhoningvogel → Andamanennachtzwaluw | [ZIP](../Scripts/Birder-reeks-12-20261202.zip) |

Pak een ZIP uit en open `bekijk.html`. Elk pakket bevat de ongewijzigde transparante PNGs, vaste soort-IDs/rollen, een CSV en SHA-256-controlesommen in `bestanden.json`. Alle originelen zijn daarnaast onmiddellijk buiten de repo bewaard. Geen bestaande appillustraties zijn overschreven.

De metadata bevatten gekozen verenkleed/geslacht, diagnostische aanwijzingen en geraadpleegde bronnen. Extra aandacht ging naar de amethistsoorten, de donkere Amsterdamalbatros en de Andamanensoorten. De Andamanendwergooruil is bewust de bruinogige vorm, ondersteund door de opgenomen ornithologische bronnen. Voor Andamanenkoekoeksduif is een volwassen vrouwtje met gebandeerde onderzijde gekozen.

Verificatie: 70 unieke soort/rol-combinaties; ZIP-CRC, exacte SHA-256, RGBA met echte transparantie (minimum alpha 0, maximum 254 of 255) en geen alpha>8 die de boven- of rechterrand raakt. Alle contactbladen bekeken op beige achtergrond. Sommige illustraties hebben minder dan 6% vrije rechterrand; werkelijke marges staan in de metadata. Dit is geen volledige individuele anatomie- of verenkleedkeuring: `ownerAccepted` en `installationReady` blijven false, `anatomyReviewPending` true.

De bestaande productie-inventaris is opnieuw opgebouwd; die telt alleen reeds aanwezige appassets en installeert deze kandidaten niet. Appcode, gebruikersgegevens en de bestaande 360-beeldenimporter blijven ongewijzigd.

Opslag: circa 306 MB aan tijdelijke, opnieuw te installeren hulpmiddelen en een tegen het bewaarde bron-ZIP geverifieerde uitgepakte modelkopie vrijgemaakt. Geen appbestanden, illustraties, bronarchieven of downloadpakketten verwijderd. Na bewaren van de nieuwe pakketten en Git-objecten blijft de werkruimte bijna vol; daarom deze productie hier afgerond. Geen beeldgeneratorquotumfout ontvangen. Volgende ontbrekende alfabetische kandidaat: Andamanenpapegaaiduif, BN10265 (Treron chloropterus). Na afronding draait geen achtergrondproductie.

## Aanvulling: Alagoaspauwies

De eigenaar wees op de overgeslagen Alagoaspauwies (BN06062, Mitu mitu). Beide ontbrekende rollen zijn alsnog rechtstreeks met de ChatGPT-beeldgenerator gemaakt. Deze soort blijft opgenomen ondanks catalogusstatus `Extinct in the Wild`; dat is geen volledige uitsterving. De catalogus en soort-ID blijven ongewijzigd.

[Alagoaspauwies: standaard + dynamisch](../Scripts/Birder-Alagoaspauwies-aanvulling-20261202.zip). Open `bekijk.html` na uitpakken. Dit brengt de productie van 2 december op 72 kandidaatbeelden / 36 soorten. De eerdere reeksen 10–12 blijven ongewijzigd.

Gecontroleerd: twee RGBA-bestanden met echte transparantie, vrije boven- en rechterrand bij alpha>8, ZIP-CRC en exacte SHA-256. Beide volledige originelen visueel bekeken: gevouwen vleugels, één kop/snavel, twee benen, primaire versie zonder props. De dynamische rechterrand is vrij maar minder dan 6% breed. Geen onafhankelijke anatomiekeuring of gebruikersgoedkeuring geclaimd; kandidaten nog niet geïnstalleerd. Metadata en bronnen: CHAT_ILLUSTRATIONS_20261202_ALAGOAS.json.

### Snavelcorrectie op referenties van de eigenaar

De aanvankelijke Alagoaspauwies-snavels zijn afgewezen: te lang en te laag. Nieuwe primaire en dynamische originelen op basis van de drie door de eigenaar aangeleverde referenties hebben een korte, hoge, bolle roze-rode snavel met steil aflopende voorzijde en lichte punt. Nieuwe kandidaten: [snavelcorrectie ZIP](../Scripts/Birder-Alagoaspauwies-snavelcorrectie-20261202.zip), metadata `CHAT_ILLUSTRATIONS_20261202_ALAGOAS_CORRECTED.json`. Gebruik dit pakket in plaats van de eerdere aanvulling. Oude originelen/pakketten blijven behouden; nog geen goedkeuring of installatie. Beide volledige beelden bekeken; technische transparantie- en randcontrole geslaagd.

## Reeks 13

Op verzoek verdergegaan met drie volgende ontbrekende soorten: Andamanenpapegaaiduif BN10265, Andamanenral BN08733 en Andamanenrupsvogel BN02574. Elk standaard en dynamisch; zes nieuwe kandidaatbeelden, [ZIP met bekijk.html](../Scripts/Birder-reeks-13-20261202.zip). Bronnen en diagnostiek in CHAT_ILLUSTRATIONS_20261202_EXTRA3.json. Alleen de drie nieuwe soorten; de gecorrigeerde Alagoaspauwies is een afzonderlijk pakket.

Alle zes originelen direct bewaard, technische RGBA/transparantie/boven-rechterrandcontrole geslaagd, ZIP-CRC en hashes geverifieerd; contactbladen bekeken. Geen individuele expertkeuring, eigenaaracceptatie of installatie. Bestaande pakketten en appbestanden behouden. Productie-inventaris opnieuw opgebouwd. Door de bijna volle werkruimte deze ronde beperkt tot zes nieuwe beelden plus twee Alagoaspauwies-correcties. Volgende alfabetische ontbrekende soort: Andamanenshama BN02543. Geen achtergrondproductie na afronding.

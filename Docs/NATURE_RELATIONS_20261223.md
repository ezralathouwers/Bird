# Natuurverbanden — eerste versie

1. Pak `Birder-Natuurverbanden-update-20261223.zip` uit.
2. Open `Scripts/Installeer-Natuurverbanden.command` en kies **1**.
3. Kies je huidige volledige app-projectmap met `BirdingCompanion.xcodeproj`.
4. Open datzelfde project in Xcode, selecteer je iPhone en kies **Product > Run (⌘R)**.

De update voegt in Ontdek de ingang **Natuurverbanden** toe: tien bomen,
struiken en een klimplant voor België en Nederland, met illustraties, herkenning,
verwarringssoorten, seizoenen en 26 verbanden met 21 vogelsoorten. Betrokken
vogelpagina's hebben op Informatie een terugverwijzing. Beide richtingen werken
offline; de bronlinks openen online.

In de gids kun je zoeken op Nederlandse, Engelse en wetenschappelijke naam,
en filteren op Alles, Gezien en Nog niet gezien. Op een plantpagina kun je de
status veranderen. De eerste markeerdatum blijft bewaard zolang de plant gezien
is. Terugzetten verwijdert uitsluitend deze natuurstatus. Vogelwaarnemingen,
soortentellingen en sessies worden er niet door gewijzigd.

Natuurstatussen gaan mee in dezelfde atomaire lokale opslag en volledige
back-ups als je vogelgeschiedenis. Alle normale vogel-/sessie-/doelwijzigingen
behouden ze. Een oudere back-up zonder natuurveld behoudt de lokale
natuurstatussen; een nieuwe back-up met dat veld herstelt die lijst expliciet,
ook als deze leeg is. De herstelvoorvertoning legt dit uit. Back-upwijzigingen
worden bewaakt door dezelfde revisiecontrole als vogelwijzigingen.

De updater bewaart originele bronbestanden en wijzigt alleen de opgenomen
bronbestanden, nieuwe natuurafbeeldingen en vier Xcode-registraties. Signing,
privékaarten, bestaande illustraties en toestelgegevens blijven behouden.
Onbekende lokaal aangepaste bronbestanden stoppen de installatie vóór
bestandsvervanging. Bij een onderbroken update: kies **2**, daarna opnieuw **1**.
De herstelkopie staat in `.artwork-api/nature-update-backups`.

De Nederlandstalige teksten zijn oorspronkelijk geschreven voor deze gids,
met bronlinks per plant naar gecontroleerde Woodland Trust-plantpagina's en
Wikipedia voor beuk en klimop. De soorten zijn precies afgebakend: zomereik,
boswilg, ruwe berk, zwarte els, beuk, eenstijlige meidoorn, sleedoorn, gewone
vlier, wilde lijsterbes en klimop. De botanische afbeeldingen zijn rechtstreeks
met de ChatGPT-beeldgenerator gemaakt; geen externe foto's overgenomen.
Hashes en gemeten alpha-randen staan in `NatureArtworkProvenance.json`.
Geen onafhankelijke botanische expertkeuring geclaimd. Bloei en vruchten kunnen
als afzonderlijke studies in dezelfde illustratie staan, niet noodzakelijk
tegelijk in de natuur. Maanden zijn indicatief; relaties voorspellen geen
actuele aanwezigheid. Dit is geen eetbaarheidsgids.

Validatie: zes Python-tests geslaagd voor dataset/soort-ID’s/afbeeldingshashes,
update-integriteit, herhaald uitvoeren, onbekende bronversies, rollback en behoud
van lokale signing/illustraties. De uitgepakte ZIP is apart via de CLI geïnstalleerd
en opnieuw uitgevoerd in een tijdelijke projectmap. De negen gewijzigde/nieuwe
Swift-bron- en testbestanden zijn zonder syntaxfouten geparseerd; het Xcode-project
is als OpenStep-plist geparseerd en de launcher is met bash -n gecontroleerd. Vier XCTest-tests zijn toegevoegd voor bewaren,
herladen, back-ups, oudere back-ups, filters en schrijffouten. Deze XCTest-tests
en een echte Xcode-build/toestelcontrole kunnen hier zonder Apple SDK niet
worden uitgevoerd en zijn dus nog niet als geslaagd aangemerkt.

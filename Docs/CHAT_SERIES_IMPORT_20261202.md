# Alle negen chatreeksen importeren

De eigenaar vroeg op 2 december om alle nieuwe vogels uit alle reeksen in de
app te zetten. Het kleine installatiepakket verwerkt de 360 PNGs / 180 soorten
uit reeksen 1–9, inclusief de aangevulde reeks 6 en de laatst gecorrigeerde
dwergspecht, schaarbek en Akiapolaau. De oorspronkelijke kandidaatregistraties
blijven behouden; de installatie registreert de opdracht als hashgebonden
bulkacceptatie, zonder onafhankelijke anatomie-/plumagecontrole te claimen.

Download `Scripts/Birder-alle-nieuwe-vogels-import.zip`, pak uit en open
`Scripts/Installeer-alle-nieuwe-vogels.command`. Kies optie 1, daarna de huidige
app-projectmap met `BirdingCompanion.xcodeproj` en de map met alle reeksen.
ZIPs en uitgepakte reeksen kunnen door elkaar staan. De meegeleverde
`Download-alle-reeksen.html` linkt naar de nieuwste negen pakketten op commit
`61fcf58`, zodat de geaccepteerde hashes en de gedownloade PNGs overeenkomen.
De eerdere 40 beelden van 30 november zaten al in de app en horen bij het
afzonderlijke eerdere importpakket.

Het script maakt geen API-aanvragen, genereert geen beelden en downloadt geen
illustraties. De launcher kan alleen bij eerste gebruik Pillow installeren in
een eigen virtuele omgeving voor PNG-controle. Geen wijziging aan signing,
private kaarten, Swift-broncode, projectstructuur of gebruikersgegevens. Bouw
na import hetzelfde project opnieuw in Xcode en installeer op de iPhone.

Alle 360 bronnen worden eerst op SHA-256, afmetingen, PNG/RGBA en transparantie
gecontroleerd. Oudere of gemodificeerde duplicaten worden alleen overgeslagen
als elders de exact geregistreerde versie gevonden is. Bij ontbrekende rollen
of onbekende catalogus-IDs wordt vóór installatie gestopt. Een voorzichtige
schijfruimtecontrole reserveert ruimte voor bronpayload en transactie.

De importer hergebruikt de bestaande vergrendelde, gestagede carryover-transactie.
Bestaande bestemmingsbeelden en hun manifestrecords worden behouden, ook bij
afwijkende/onvolledige oude lokale assets; die worden gemeld. Ontbrekende rollen
worden toegevoegd. Er is een manifestherstelkopie; fouten tijdens het verplaatsen
worden teruggedraaid. Optie 2 gebruikt het bestaande journal voor herstel na een
procesonderbreking; optie 3 controleert alleen bronnen. Opnieuw importeren maakt
geen dubbele registraties. Er is geen full-image- of expertkeuring gesimuleerd.

Validatie: vijf gerichte tests slagen (inventaris/correcties, behoud van een
afwijkend lokaal beeld + herhaalbaarheid, ontbrekende/gewijzigde bestanden,
oudere duplicaten en rollback na de eerste assetwissel). Daarnaast slagen de
broncontrole op alle 360 originele PNGs uit de negen ZIPs, launcher-syntaxcontrole
en ZIP-integriteitscontrole. Native Finder/AppleScript/Xcode-uitvoering is niet
beschikbaar op deze Linux-computer en blijft ongeverifieerd.

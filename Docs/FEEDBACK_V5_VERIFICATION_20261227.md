# V5 verificatie — 27 december 2026

Broncommit: d459734147d6d536685d0aa5674fbbd51a7fdd74

[Geslaagde controle en download](https://github.com/ezralathouwers/Bird/actions/runs/52180754777).

Uitgevoerd op de GitHub-hosted Linuxrunner, omdat de geselecteerde cloudwerkruimte
niet kon starten:

- `python Scripts/build_feedback_v5_update_bundle.py`: exact 42 hashgebonden payloadbestanden.
- `swiftc -frontend -parse` voor de zes gewijzigde Swiftbestanden: geslaagd.
- `python Scripts/test_feedback_v5_update.py`: zeven tests geslaagd.
- ZIP-CRC's, alle payload-SHA-256's, Python-syntaxis en Bash-syntaxis: geslaagd.
- Installatie over een geïsoleerde v4-projectkopie en herhaling: 42 wijzigingen, daarna 0.
- Behoud van waarnemingen, gezien-statussen, private kaarten, ondertekening,
  bestaande plantillustratie en de oude blauwe-gaai-master: geslaagd.
- Afwijkende broncode, herstel bij onderbreking en een onderbroken v4-installatie:
  gecontroleerd. Herstel ruimt alleen nieuw aangemaakte lege mappen op.
- Alle 144 plant-vogelverbanden en 248 voedselkoppelingen verwijzen naar bestaande
  vogel-ID's. Vijftien voedseltypes hebben illustraties.
- Alle zestien nieuwe PNG-masters: onafhankelijk met Pillow gecontroleerd op RGBA,
  echte transparantie, overeenkomende SHA-256 en complete randen. Atlasgrenzen
  snijden geen ondoorzichtige plantdelen af.

Het downloadartifact bevat de oorspronkelijke installatie-ZIP. Pak eerst de
artifactdownload uit en daarna de installatie-ZIP, zodat de uitvoerrechten van
het .command-bestand behouden blijven.

De workflow gebruikt alleen `contents: read`, bewaart geen Git-schrijfcredentials
en schrijft niet automatisch naar de repository. Het artifact is beschikbaar tot
27 maart 2027; bewaar je gedownloade pakket.

De lokale werkruimte bleef onbeschikbaar. Dit is een Swift-syntaxiscontrole op
Linux, geen Apple-SDK-typecontrole. Xcode, XCTest en de iPhone-weergave zijn niet
uitgevoerd.

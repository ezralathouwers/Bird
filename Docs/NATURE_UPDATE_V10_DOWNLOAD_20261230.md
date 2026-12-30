# Update v10 — gecontroleerde download

Download: https://github.com/ezralathouwers/Bird/raw/aaa39909e48ce2c44bddf97c57ea0eb0c599f203/Scripts/Birder-Feedback-v10-update-20261230.zip

- Bevroren pakketcommit: `aaa39909e48ce2c44bddf97c57ea0eb0c599f203`.
- 27.546.790 bytes; 28 appbestanden.
- SHA-256: `0ce20c71ce2650d2b5abe6b2195811a98a41b6b950a85490cc41cbf501273b80`.
- De publieke URL is volledig zonder authenticatie gedownload. Bytes, hash en ZIP-CRC komen overeen met het geteste lokale bestand.
- CI: https://github.com/ezralathouwers/Bird/actions/runs/52754869413 — geslaagd.
- 13 installatietests, 7 plant-/mediacontroles en 11 voedingsdatatests geslaagd.
- Productie-Foundation-model gecompileerd en getest met 105 planten, 298 plant-vogelverbanden, 24 voedselgroepen en 19.737 voedselkoppelingen. Oude en nieuwe atlasnamen, behoud van ara-mediakeuze en opslag van gezien-markeringen gecontroleerd. De productie-Swift-bronnen en repositorytests zijn geparset.
- 75 nieuwe plantweergaven op 13 originele transparante beeldbestanden, met vrije uitsnederanden. Hashgebonden modelmatige compositiebeoordeling; geen onafhankelijke botanische certificering of goedkeuring door eigenaar geclaimd.
- De oorspronkelijke 80 planten en alle bestaande voedingsgegevens zijn ongewijzigd. De update voegt 25 soorten en 51 voorwaardelijke ecologische vogelkoppelingen toe.
- Geen iOS-build, simulator- of iPhone-controle uitgevoerd: daarvoor blijft Xcode nodig.

Installeren over v9: pak uit, open `Scripts/Installeer-Feedback-v10.command`, kies 1 en selecteer de huidige volledige projectmap. Daarna hetzelfde project in Xcode met ⌘R naar de iPhone uitvoeren. De Tests-map valt buiten de payload en vormt geen versiecontroleblokkade. Een herstelde onderbreking en herhaalde installatie zijn getest.

# Feedback v7 — gecontroleerde download

Download: https://github.com/ezralathouwers/Bird/raw/f28c836/Scripts/Birder-Feedback-v7-update-20261229.zip

Gepubliceerde bron/pakketcommit: `f28c8369eca2f44cb5090c984141b68ce6130912`.

- ZIP: 1.213.339 bytes, 6 hashgebonden payloadbestanden.
- SHA-256: `5d14b1b37815a5778f52cf2967fe3430ca375405d20021c1a2ca7db38e1e4e37`.
- Publieke anonieme GET: volledige ZIP opgehaald en SHA-256 identiek aan de lokaal geteste ZIP.
- Acht geïsoleerde installatietests geslaagd: idempotentie, foutieve bron/payload, herstel na onderbreking inclusief nieuwe lege mappen, blokkering van onafgewerkte oudere installaties, behoud van eigenaarsbestanden, signing, privékaarten, bestaande illustraties en alle bestaande voedselkoppelingen.
- Elf bron-/gegevenstests geslaagd: eenduidige matching, geen automatische genus-/familie-/epithetkoppeling, geen hergebruik van één oude soort voor meerdere moderne soorten, reproduceerbaarheid, positieve bronwaarden, behoud van bronzekerheid, geldige IDs, transparantie en atlasranden.
- De officiële Swift-parser accepteert alle gewijzigde Swiftbestanden uit de exact gepubliceerde ZIP, inclusief het bijgewerkte native testbestand.
- Het werkelijke Foundation-natuurmodel compileert en decodeert 24 voedselgroepen. Alle 19.737 omgekeerde koppelingen, onbekende-ID-afhandeling, unieke bronlinks en de gezien-record coderingsrondgang zijn uitgevoerd. Alleen de catalogus-/habitatgrenzen zijn hierbij gestubd; dit is geen UIKit/iOS-build.
- Read-only CI: https://github.com/ezralathouwers/Bird/actions/runs/52568238373 — geslaagd. De workflow heeft alleen `contents: read` en publiceert niets.

Voedingsdekking: 9.223 catalogussoorten met minstens één koppeling; 1.950 zonder eenduidige koppeling. Alle oorspronkelijke 248 relaties en plantgegevens blijven behouden. De volledige bron-/naam-/zekerheidsaudit staat in `Docs/NatureFoodCoverage20261229.json`.

Een volledige native iOS-build/typecontrole en visuele iPhone-test zijn hier niet uitgevoerd. Installeer over feedback v6 en voer Product > Run uit met je iPhone als bestemming.

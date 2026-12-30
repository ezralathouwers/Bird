# Update v11 — gecontroleerde downloads

Pakketcommit: `b562f72d386538d030b4775abec530e6f80c862d`. Alle drie openbare URLs zijn volledig zonder authenticatie gedownload. Bytes, SHA-256 en ZIP-CRC zijn gecontroleerd.

- [Birder-Feedback-v11-update-20261230.zip](https://github.com/ezralathouwers/Bird/raw/b562f72d386538d030b4775abec530e6f80c862d/Scripts/Birder-Feedback-v11-update-20261230.zip) — 4030912 bytes; SHA-256 `8c70e9eadc3aaf39b484074a507e8f0a141817d60a6095f9ef00bbcbf6ea13bc`.
- [Birder-Feedback-v11-illustraties-A-20261230.zip](https://github.com/ezralathouwers/Bird/raw/b562f72d386538d030b4775abec530e6f80c862d/Scripts/Birder-Feedback-v11-illustraties-A-20261230.zip) — 65522870 bytes; SHA-256 `b834fc5f2a44405845c5c55536494b6e307a468b54266e5569074ed237d7b002`.
- [Birder-Feedback-v11-illustraties-B-20261230.zip](https://github.com/ezralathouwers/Bird/raw/b562f72d386538d030b4775abec530e6f80c862d/Scripts/Birder-Feedback-v11-illustraties-B-20261230.zip) — 65539039 bytes; SHA-256 `504b1b3f853a7c3eec0929695d936e4bdd54d4c87d04f98fc2b9b8f2b45b05c7`.

CI: https://github.com/ezralathouwers/Bird/actions/runs/52773894959 — geslaagd.

- 14 installatietests, 7 plant-/mediacontroles en 11 voedingsdatatests geslaagd. Ontbrekende of gewijzigde illustratie-ZIPs stoppen vóór het schrijven. Herhaalde installatie en herstel na onderbreking zijn getest.
- Productie-Foundation-model gecompileerd met 130 planten, 349 plant-vogelverbanden, 24 voedselgroepen en 19.737 voedselkoppelingen. Oude IDs, gezien-markeringen, bestaande beschrijvingen en voedingsgegevens behouden.
- Productie-logboekmodel en spanwijdtetype gecompileerd en uitgevoerd: bereikgemiddelde, beide richtingen, opnieuw kiezen, gelijke waarden, ontbrekende/ongeldige waarden, dubbele waarnemingen en de bestaande ontdekvolgorde gecontroleerd.
- 54 transparante originele beeldbestanden; 162 afzonderlijke illustratierollen. Alle uitsnederanden technisch gecontroleerd. Bij de 29 vervangingen is de lange zijde van het daadwerkelijke plant-/detailbeeld 1,518 tot 3,695 keer zo groot in bronpixels als voorheen.
- De audit onderscheidt technische controles en het bekijken van volledige geselecteerde bronbeelden. Geen onafhankelijke botanische certificering of goedkeuring door de eigenaar geclaimd.
- De Swift-bronnen en repositorytests zijn geparset. Geen volledige iOS-build, simulator- of iPhone-controle uitgevoerd; die blijven nodig in Xcode.

Installeren bovenop v10: download alle drie ZIPs in één map, pak alleen het installatiepakket uit, laat illustraties A en B als ZIP ernaast staan, open `Scripts/Installeer-Feedback-v11.command`, kies 1 en selecteer de huidige volledige projectmap. Daarna hetzelfde project in Xcode met ⌘R naar de iPhone uitvoeren. De Tests-map valt buiten de payload.

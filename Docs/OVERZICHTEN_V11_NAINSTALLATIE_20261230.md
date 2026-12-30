# V11 alsnog installeren naast werkende v12.1

De eigenaar bevestigt dat alle v11-aanpassingen ontbreken (spanwijdtesortering, 25 planten en scherpere illustraties), terwijl v12.1 wel werkt. De privé-projectmap op de Mac is hier niet toegankelijk; de feitelijke lokale installatiestatus is dus niet uitgelezen.

V12 en v12.1 zijn afzonderlijke incrementele updates voor de overzichten; ze nemen de v11-payload niet mee. De v12-installer controleerde alleen de aanwezigheid van NatureFoods.json als basis en controleerde niet of alle v11-bestanden geïnstalleerd waren. Daardoor kon de overzichtsupdate ook over een oudere natuurgids slagen. Geen van de 113 v11-payloadpaden overlapt met de vier v12-bronpaden of het v12.1-herstelbestand.

## Uitgevoerde integratiecontrole

`python3 Scripts/test_v11_after_v121.py` is geslaagd. De oorspronkelijke, ongewijzigde v11-installer uit het gepubliceerde ZIP-bestand is toegepast op een geïsoleerd v10-project met de huidige werkende v12.1-overzichten:

- Alle 113 v11-bestanden geïnstalleerd en op exacte SHA-256 gecontroleerd.
- 130 planten, 349 plant-vogelverbanden en spanwijdtesortering aanwezig.
- Alle vier overzichtsbronnen, inclusief het gecompileerde v12.1-model, ongewijzigd behouden.
- Het volledige Xcode-project met lokale signing, privékaarten, oorspronkelijke vogelillustraties, records en tests ongewijzigd behouden.
- Een tweede installatie schrijft nul bestanden.

Dit is een echte installatiecontrole op een bestandsfixture, geen iPhone-build. Er zijn geen nieuwe appbestanden gewijzigd en geen nieuwe installatiepakketten samengesteld.

## Downloads en stappen

Alle drie de originele downloads zijn opnieuw volledig anoniem opgehaald; grootte en SHA-256 komen exact overeen met de bewaarde, eerder gecontroleerde ZIPs.

- [Birder-Feedback-v11-update-20261230.zip](https://raw.githubusercontent.com/ezralathouwers/Bird/b562f72d386538d030b4775abec530e6f80c862d/Scripts/Birder-Feedback-v11-update-20261230.zip) — HTTP 200; 4030912 bytes; SHA-256 `8c70e9eadc3aaf39b484074a507e8f0a141817d60a6095f9ef00bbcbf6ea13bc`.
- [Birder-Feedback-v11-illustraties-A-20261230.zip](https://raw.githubusercontent.com/ezralathouwers/Bird/b562f72d386538d030b4775abec530e6f80c862d/Scripts/Birder-Feedback-v11-illustraties-A-20261230.zip) — HTTP 200; 65522870 bytes; SHA-256 `b834fc5f2a44405845c5c55536494b6e307a468b54266e5569074ed237d7b002`.
- [Birder-Feedback-v11-illustraties-B-20261230.zip](https://raw.githubusercontent.com/ezralathouwers/Bird/b562f72d386538d030b4775abec530e6f80c862d/Scripts/Birder-Feedback-v11-illustraties-B-20261230.zip) — HTTP 200; 65539039 bytes; SHA-256 `504b1b3f853a7c3eec0929695d936e4bdd54d4c87d04f98fc2b9b8f2b45b05c7`.

Zet alle drie ZIPs in één map. Pak alleen het installatiepakket uit. Laat illustraties A en B als ZIP naast de uitgepakte installatiemap staan. Sluit Xcode, open `Scripts/Installeer-Feedback-v11.command`, kies 1 en selecteer **dezelfde huidige volledige projectmap als bij v12.1**. Open daarna hetzelfde `.xcodeproj` en gebruik Product > Run (⌘R) op de iPhone. Het oorspronkelijke label 'over v10' slaat op de natuurgidsbasis; de apart toegevoegde v12.1-overzichten worden behouden.

Als de installer nul bestanden bijwerkt, staan de v11-payloadbytes al in die gekozen projectmap. Dat bevestigt niet welk project of welke build momenteel op de iPhone draait. Bij onbekende lokale wijzigingen stopt de installer vooraf; deze bescherming blijft van toepassing.

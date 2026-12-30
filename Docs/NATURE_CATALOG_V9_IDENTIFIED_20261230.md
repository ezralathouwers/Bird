# Ontbrekende v10-stap vastgesteld via aangeleverde catalogus

De eigenaar leverde `NatureElements.json` aan na weigering door de v11-installer. Het bestand is 229.019 bytes, bevat 80 planten en heeft SHA-256 `c0a23348e7508f9393bdb857d88be5d9e3a78879f5ffd28cb12ef44a4c6a3258`.

Dit is byte voor byte de gepubliceerde v9-catalogus en de exacte basis in `FeedbackV10BaseFixture20261230.json`. Het is geen onbekende lokale wijziging aan deze catalogus. De v11-installer accepteert daarentegen de v10-basis met 105 planten (`ab5ecf420f293fcaa1e5736ec4bd5bbf995bb7094d0b5bfa0a84f0dd12224b0f`) of de al geïnstalleerde v11-versie. De v10-stap ontbreekt dus voor deze catalogus. De overige bronbestanden op de Mac zijn niet uitgelezen; de oorspronkelijke installers behouden hun exacte controles voor die bestanden.

## Geteste route

`python3 Scripts/test_v10_v11_after_v121.py`: geslaagd.

- Isolerende v9-bestandsfixture met exact de aangeleverde catalogushash, aangevuld met ongewijzigde logboekcontext uit de bevroren v11-basis en huidige v12.1-overzichten.
- Originele v10-installer: 28 appbestanden bijgewerkt, daarna 105 planten; herhaling nul bestanden.
- Originele v11-installer: 113 appbestanden bijgewerkt, daarna 130 planten / 349 plant-vogelverbanden / spanwijdtesortering; herhaling nul bestanden.
- V11-bestanden op exacte SHA-256 gecontroleerd.
- Alle vier overzichtsbronnen (inclusief het v12.1-model), volledige Xcode-project met signing, records, privékaarten, oorspronkelijke vogelillustraties en overige eigenaarbestanden behouden.

Er zijn geen appbronbestanden aangepast, geen controles versoepeld en geen nieuwe installatiepakketten samengesteld. De aangeleverde kopie is niet opgenomen in Git; alleen de identificatie van de reeds openbare v9-versie wordt vastgelegd. De controle betreft echte installatie op een bestandsfixture, niet een native iPhone-build.

## Download en gebruik

[Originele v10-update](https://raw.githubusercontent.com/ezralathouwers/Bird/aaa39909e48ce2c44bddf97c57ea0eb0c599f203/Scripts/Birder-Feedback-v10-update-20261230.zip)

Opnieuw volledig anoniem gedownload: HTTP 200; 27546790 bytes; SHA-256 `0ce20c71ce2650d2b5abe6b2195811a98a41b6b950a85490cc41cbf501273b80`; alle ZIP-CRC's geldig.

Sluit Xcode. Pak v10 uit en open `Scripts/Installeer-Feedback-v10.command`. Selecteer dezelfde huidige app-projectmap als voor v12.1. Na succes voer je de bestaande v11-installer uit op diezelfde map, met de twee oorspronkelijke illustratie-ZIPs A en B naast de uitgepakte v11-installatiemap. Open daarna hetzelfde `.xcodeproj` en gebruik Product > Run (⌘R) op de iPhone. V12.1 hoeft niet opnieuw geïnstalleerd te worden.

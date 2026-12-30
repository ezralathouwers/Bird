# Overzichten v12 — levering en verificatie, 30 december 2026

Broncode/pakket: `364ede4d9794a7c3209d8a3210b766498b0e3e6a`. Basis voor installatie: feedback v11 (`e30ba4f`).

[Download installatiepakket](https://raw.githubusercontent.com/ezralathouwers/Bird/364ede4d9794a7c3209d8a3210b766498b0e3e6a/Scripts/Birder-Overzichten-v12-update-20261230.zip)

- Bestand: `Scripts/Birder-Overzichten-v12-update-20261230.zip`
- Grootte: 36693 bytes
- SHA-256: `11d3764fe49dbcbcee909cc60831124f5bf81b6bb949cb94cf1606ac7c82e8e8`
- Anonieme volledige download: HTTP 200; exacte bytegrootte en SHA-256 vergeleken; alle ZIP-CRC's geldig.

## Uitgevoerde controles

- `python3 Scripts/test_recaps_update.py`: **10 tests geslaagd** op het exacte ZIP-bestand: installatie, herhaling, eigenaarbestanden/signing, onbekende lokale aanpassingen, ontbrekende broncode, bestaande eigen recap-bron, herstel na onderbreking, andere openstaande update, gewijzigde download en symlinkbescherming. Handmatig journalherstel controleert eerst alle bestanden vóór terugdraaien.
- Alle 55 Swift-appbestanden met tree-sitter Swift geparseerd: geen syntaxfouten.
- Xcode-project als OpenStep geparseerd: beide nieuwe recap-bronnen precies één keer in het applicatietarget; bestaande targets behouden.
- `python3 -m py_compile` voor de nieuwe Python-scripts en `bash -n` voor de launcher: geslaagd.
- `git diff --check`: geslaagd.

## Nog niet bevestigd

[Read-only Swift-verificatie](https://github.com/ezralathouwers/Bird/actions/runs/52813261709) stond bij deze levering nog in de GitHub-runnerwachtrij. De echte `RecapModels.swift`, `Observation.swift` en `GoalModels.swift` worden daar met Swift 6 gecompileerd en getest via `Scripts/test_recaps_model.py`. De suite bevat maand-/jaargrenzen, zomer-/winteruur, schrikkeljaren, nieuwe soorten over de hele geschiedenis, herontdekking, toekomstige records, afgeronde/overlappende sessies, sessietitels, doelstellingen, archiefbehoud en eenmalige presentatie. Er wordt **geen geslaagde Swift-compilatie of geslaagde uitvoering van deze assertions geclaimd zolang de workflow niet heeft gelopen**.

Een iOS-build, de SwiftUI/Charts-typecontrole en een visuele iPhone-test zijn hier niet uitgevoerd; die vereisen Xcode op de Mac. Er is geen compiler opgehaald en er is geen achtergrondpublicatie met schrijfrechten ingesteld.

## Controle op iPhone

Installeer over v11 in je huidige project, open datzelfde project in Xcode en kies je iPhone en Product > Run (⌘R). Controleer Ontdek > terugblikknop links van de eikel > December 2026 en Jaaroverzicht 2026. Tot de periode afgesloten is verschijnt Tot nu toe. De cijfers worden uit de lokale iPhonegegevens berekend; deze download bevat geen persoonlijke waarnemingen. Controleer ook een vogel/plant via het overzicht en de waarnemingskaart, terugnavigatie en grotere tekst. In januari heeft het afgesloten jaar voorrang bij automatische presentatie; december blijft apart raadpleegbaar.

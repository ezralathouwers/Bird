# Overzichten v12.1 — gecontroleerd buildherstel

Broncode en download vastgezet op `1f0be994863d3e616087e51dec01ee677ff242f6`.

[Download herstelpakket v12.1](https://raw.githubusercontent.com/ezralathouwers/Bird/1f0be994863d3e616087e51dec01ee677ff242f6/Scripts/Birder-Overzichten-v12.1-herstel-20261230.zip)

- 12587 bytes; één appbronbestand: `BirdingCompanion/Features/Recaps/RecapModels.swift`.
- SHA-256: `b7f8c416ab03179f47cc0b80216ceb60012bbd9769495ad2f6e718e1cb300752`.
- Anonieme volledige GET: HTTP 200; bytegrootte, SHA-256 en alle ZIP-CRC's gecontroleerd. De modelbytes in de download zijn identiek aan het lokaal gecompileerde bestand.

## Verificatie op deze Cloud-computer

- Officiële Swift 6.0.3-toolchain, Swift 6-taalmodus, Linux. De echte `RecapModels.swift`, `Observation.swift` en `GoalModels.swift` zijn gecompileerd, gelinkt en uitgevoerd met alleen de niet-relevante `NatureSeenRecord`-I/O-grens als kleine structstub.
- `PATH=/workspace/swift-check/usr/bin:$PATH python3 Scripts/test_recaps_model.py`: **58 assertions geslaagd**. Compilerdiagnostiek voor expressies boven 200 ms ingeschakeld; geen lange-expressiemelding uit de productiecode.
- `python3 Scripts/test_recaps_v121_fix.py`: **10 tests geslaagd** op het exacte ZIP-bestand. Installatie/idempotentie, behoud van alle andere eigenaarbestanden en projectsettings, onbekende aanpassingen, ontbrekende broncode/v12, rollback, nog openstaande update, gewijzigde download, symlinks en bescherming van latere wijzigingen tijdens handmatig herstel.
- De vier betrokken Swift-appbestanden door de echte Swift-parser gecontroleerd (`swiftc -frontend -parse`); geen syntaxfouten. Alle 55 Swift-appbestanden daarnaast met tree-sitter geparseerd.
- Nieuwe Python-bestanden geparseerd en gecompileerd; launcher met `bash -n` gecontroleerd; `git diff --check` geslaagd.

De bestaande kalender-, tellingen- en planningssuite is behouden en uitgebreid met omgekeerde invoervolgorde. Twee fixtureverwachtingen zijn gecorrigeerd: de fixture bevat vier bevestigde decemberregels, en een sessie die op 1 januari om 01:00 eindigt is om 00:00 nog niet afgerond. Beide tijdstippen worden nu expliciet getoetst: twee uur afgeronde decembertijd op de jaargrens en drie uur zodra de grensoverschrijdende sessie is afgerond. De productie-tellingsregels zijn niet aangepast.

## Grenzen

Dit is een echt uitgevoerde Foundation-compilatietest, geen volledige iOS-build. SwiftUI/Charts-typecontrole, signing, installatie en visuele iPhone-test moeten in Xcode op de Mac gebeuren. De vijf `@preconcurrency ... has no effect`-waarschuwingen uit de screenshot zijn niet gewijzigd. De oude v12-download blijft als historische levering beschikbaar; voor de huidige v12-installatie hoort daar dit v12.1-herstel bij.

# Overzichten v12.1 — herstel van de build

Dit pakket herstelt de zes `The compiler is unable to type-check this expression in reasonable time`-fouten in `RecapModels.swift` van Overzichten v12.

## Installatie

1. Pak `Birder-Overzichten-v12.1-herstel-20261230.zip` uit.
2. Sluit Xcode en dubbelklik op `Scripts/Installeer-Overzichten-v12.1.command`.
3. Kies optie 1. Selecteer de **huidige volledige app-projectmap waarin je v12 al hebt geïnstalleerd**, niet de uitgepakte herstelmap.
4. Open datzelfde `.xcodeproj` opnieuw in Xcode. Selecteer je iPhone en kies **Product > Run (⌘R)**.

Alleen `BirdingCompanion/Features/Recaps/RecapModels.swift` wordt vervangen. De installer accepteert uitsluitend de exacte v12-versie of deze reeds herstelde versie. Onbekende lokale wijzigingen worden vooraf geweigerd. Het Xcode-project, de schermopmaak, illustraties, privékaarten, signing, logboekgegevens, sessies, doelstellingen, plantenmarkeringen en lokale tests worden niet aangepast.

De installer maakt een herstelkopie in `.artwork-api/recaps-v12-1-fix-backups`. Bij een onderbreking herstelt hij de oorspronkelijke broncode; optie 2 is voor handmatig herstel van een nog openstaande transactie. Installeer v12 zelf niet opnieuw na dit herstel, want dat oude pakket bevat de foutieve modelversie.

## Wijziging

De lange `map`/`compactMap`/`sorted`-ketens zijn vervangen door kleine functies met expliciete tussenresultaten en vaste sorteervergelijkingen. Groepering per soort, sessie, plek en land gebruikt concrete dictionary- en arraytypes. De rapportagefunctie stelt het eindresultaat samen uit al berekende waarden. De berekeningsregels van v12 blijven gelden.

De vijf `@preconcurrency ... has no effect`-meldingen in de screenshot zijn waarschuwingen in andere bestanden; dit pakket richt zich op de zes blokkerende modelmeldingen.

De echte Foundation-modellen zijn lokaal met Swift 6.0.3 (Swift 6-taalmodus) gecompileerd en uitgevoerd: **58 assertions geslaagd** voor onder meer kalendergrenzen, zomeruur, schrikkeljaren, nieuwe soorten, sessietijd, sortering en eenmalige weergave. De installer is op het exacte ZIP-bestand getest: **10 tests geslaagd**. Ook de vier betrokken Swift-bestanden zijn door de echte Swift-parser gecontroleerd. Een volledige iOS-build, SwiftUI/Charts-typecontrole en visuele controle vereisen Xcode op de Mac.

# Feedback v8 — gecontroleerde download

Download: https://github.com/ezralathouwers/Bird/raw/85eaeb9/Scripts/Birder-Feedback-v8-update-20261229.zip

Pakket-/appbroncommit: `85eaeb921fd2f5feed658670a6bdb39c153dabba`. De latere CI-correctie `ca8ff074ebbae9f2f922f663f2f44ea17b5cfc01` voegt alleen een bestaand voedselbeeld aan de verification checkout toe; de app en ZIP blijven bytegelijk.

- ZIP: 25.486.766 bytes; 31 hashgebonden payloadbestanden, uitsluitend onder BirdingCompanion.
- SHA-256: `e64b4180108fc4c53dea1ed030f2fc8b0ad33ba040b156ac8396279ee5c7c0b1`.
- Publieke anonieme GET: volledige ZIP opgehaald en SHA-256 gelijk aan de lokaal geteste ZIP.
- 13 geïsoleerde installatietests geslaagd, inclusief herhaling, onderbreking en rollback, behoud van eigenaarsbestanden en originele/afwijkende/binaire/ontbrekende testbestanden, hashcontrole en weigering van onbekende appbroncode.
- 7 planten-/mediatests geslaagd: oorspronkelijke 30 records behouden, 25 nieuwe records compleet, 193 geldige relaties, expliciete/contextuele evidence-audit, 75 afzonderlijke plantregio’s, 13 transparante originele PNG’s met vrije celranden, gebonden provenance en aparte kikkerregio zonder vis.
- 11 voedings-/brontests geslaagd: ongewijzigde relaties en wereldwijde dekking, reproduceerbaarheid met aparte illustratie-override, eenduidige naamkoppeling en bronzekerheid.
- Officiële Swift-parser geslaagd voor de gewijzigde appbronnen uit de exact gepubliceerde ZIP en het bijgewerkte native testbestand in de repository. Tests worden niet op de gebruikersmachine overschreven.
- Het werkelijke Foundation-natuurmodel compileert en laadt 55 planten, 193 omgekeerde plantrelaties, oude en nieuwe atlasnamen, 24 voedselgroepen en 19.737 voedselkoppelingen. Gezien-records doorstaan de coderingsrondgang. De catalogus-/habitatgrenzen zijn gestubd; dit is geen UIKit/iOS-build.
- Read-only CI: https://github.com/ezralathouwers/Bird/actions/runs/52627204629 — alle stappen geslaagd. Alleen contents: read; de workflow publiceert niets.

De nieuwe plantillustraties zijn modelmatig op compositie en herkenningskenmerken bekeken. Onafhankelijke botanische/zoölogische beoordeling is niet uitgevoerd. Contextuele relaties zijn voorwaardelijke habitat-/foerageerverbanden, geen waarnemingen of exclusieve voorkeuren.

Installeer bovenop feedback v7 of v7.1 met Scripts/Installeer-Feedback-v8.command. Een volledige native iOS-build en visuele iPhone-test zijn hier niet uitgevoerd; voer daarna Product > Run uit in Xcode met je iPhone als bestemming.

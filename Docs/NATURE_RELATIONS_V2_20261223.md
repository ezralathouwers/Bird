# Natuurverbanden v2

1. Pak `Birder-Natuurverbanden-v2-update-20261223.zip` uit.
2. Open `Scripts/Installeer-Natuurverbanden-v2.command`, kies **1** en kies je
   huidige app-projectmap met `BirdingCompanion.xcodeproj`.
3. Open datzelfde project in Xcode en installeer op je iPhone met **Product > Run (⌘R)**.

De balk op Ontdek is vervangen door een ronde bladknop rechtsboven, links naast
zoeken. De natuurgids toont alle zoekresultaten zonder de balk Alles/Gezien/Nog
niet gezien. Bestaande gezien-statussen blijven bewaard en zijn via het oogicoon
op de plantdetailpagina te wijzigen.

De plantdetailpagina gebruikt dezelfde Engelse ondertitel, Fraunces-titel,
afstanden, Google Afbeeldingen-knop en tabvormgeving als de vogelpagina. De tabs
zijn Overzicht, Informatie en Vogels. Overzicht toont alleen illustraties:
de volledige plant en, via horizontaal vegen, de eerdere botanische takstudie.
Informatie bevat herkenning en seizoenen; Vogels bevat de gekoppelde soorten.
Audio en waarneming toevoegen zijn niet aanwezig.

Alle tien soorten hebben een nieuw bladportret voor kleine weergaven en een
nieuwe volledige plant voor Overzicht (20 nieuwe transparante originelen).
Samengestelde bladeren blijven als geheel herkenbaar, zoals bij lijsterbes en
vlier. Klimop staat als volledige klimplant met steun afgebeeld. De tien eerdere
blad-/bloesem-/vruchtstudies blijven ongewijzigd als extra detailillustratie.

Op vogelpagina's toont de verwijzing direct onder de plantennaam de relatie,
zoals Nestplaats of Beschutting, in plaats van de Latijnse naam. De aparte kop
Natuurverbanden en de dubbele relatietekst zijn verwijderd. Bronlinks staan op
Bronnen & licenties en zijn van de plantdetailpagina verwijderd.

Deze cumulatieve update werkt over de eerste Natuurverbanden-update en de
bekende versie ervoor. Onbekende lokaal aangepaste bestanden worden niet
overschreven: de installer stopt voor installatie. Signing, vogelillustraties,
privékaarten en alle gebruikersgegevens blijven behouden. De v2-herstelkopie
staat in `.artwork-api/nature-v2-update-backups`. Bij een onderbreking kies je
optie 2 in deze installer. Eerdere downloadpakketten blijven beschikbaar.

Illustraties zijn rechtstreeks met de ChatGPT-beeldgenerator gemaakt. Originele
bytes en alpha-randen zijn gecontroleerd en de contactoverzichten zijn bekeken.
Geen onafhankelijke botanische expertkeuring geclaimd. Bronmetadata blijft in de
app beschikbaar; seizoenkenmerken in een botanische takstudie kunnen naast
elkaar zijn afgebeeld. Alle 10 stabiele planten-ID's en 26 vogelrelaties blijven
behouden. Het opslagformaat en de bestaande back-upfunctie zijn ongewijzigd.

Controle: zes Python-tests geslaagd voor update/herhalen/rollback, behoud van
statusbestanden/signing/vogelillustraties en volledigheid van alle 30 beelden.
De uitgepakte ZIP is apart via de CLI geïnstalleerd en opnieuw uitgevoerd.
Pakket- en afbeeldingshashes, bronversies, transparantie, projectregistratie,
launcher en de vier gewijzigde Swift-bestanden zijn gecontroleerd. Een echte
Xcode-build, UIKit/SwiftUI-typecontrole en iPhone-visualisatie kunnen hier zonder
Apple SDK niet worden uitgevoerd. De bestaande native opslagtests blijven
beschikbaar voor uitvoering in Xcode.

# Livesessiebalk — 7 december 2026

De actieve livesessiebalk op Sessies toont geen leefomgevingsillustratie meer.
De buitenruimte boven de balk wordt 28pt; de buitenruimte eronder verandert
van 16pt naar -12pt (28pt minder). De gewone afgeronde sessierijen behouden
hun illustraties. De balk behoudt zijn titel, landvlag en knop om verder te gaan.

## Installeren in je huidige project

Pak `Birder-Livesessiebalk-update-20261207.zip` uit. Open
`Scripts/Installeer-Livesessiebalk.command`, kies je huidige volledige
app-projectmap en bouw datzelfde project daarna opnieuw in Xcode.

De updater wijzigt alleen de twee bekende codefragmenten in
`BirdingCompanion/Features/Sessions/SessionsView.swift`. Overige code,
illustraties, privékaarten, signing en appgegevens blijven behouden.
Een herstelkopie staat in `.birder-live-banner-backups` in je projectmap.
Bij afwijkende code stopt de updater vóór een wijziging. Opnieuw uitvoeren
na een geslaagde installatie verandert niets.

Verificatie: broncodediff en lokale controles van de updater, inclusief
herhaald uitvoeren, herstelkopie en weigeren van afwijkende code.
Een iOS-build en visuele toestelcontrole zijn niet uitgevoerd in deze Linux-omgeving.

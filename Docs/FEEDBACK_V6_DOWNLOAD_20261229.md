# Feedback v6 — gecontroleerde download

Download: https://github.com/ezralathouwers/Bird/raw/280dcb8/Scripts/Birder-Feedback-v6-update-20261229.zip

Gepubliceerde bron/pakketcommit: `280dcb8cd4bde5e4802d03f8de858e019321eb1a`.

- ZIP: 4.444.297 bytes, 14 hashgebonden payloadbestanden.
- SHA-256: `67b16c62d7fc37205fbd19b31fc9beca7e2a220a5d0c2b45c0a96e17b68000bd`.
- Anonieme publieke HEAD: HTTP 200, application/zip, juiste bestandsgrootte.
- Anonieme publieke GET: volledige ZIP opnieuw opgehaald; SHA-256 identiek aan lokaal geteste ZIP.
- Acht geïsoleerde pakket-/installatietests geslaagd, inclusief herhaling, onderbreking en rollback, geen overschrijving van onbekende broncode, gemanipuleerde payload, behoud van privékaarten/voortgang/signing/vorige illustraties, ongewijzigde voedselkoppelingen, echte alpha en gescheiden atlasvakken.
- Officiële Swift-parser geslaagd voor alle gewijzigde Swiftbestanden uit de exact gepubliceerde ZIP.
- Dertien Swift-asserties tegen de pure productiehelpers geslaagd: seizoenskeuze, primaire/secundaire leefomgevingstoewijzing zonder drafts, behoud/volgorde van beide regionale zoekgroepen.
- Read-only CI: https://github.com/ezralathouwers/Bird/actions/runs/52546656781 — alle stappen geslaagd. Deze workflow publiceert niets en heeft alleen `contents: read`.

Een volledige iOS-build/typecontrole en visuele native iPhone-test zijn hier niet uitgevoerd; de Linux-parser controleert de iOS-frameworktypen niet. Open na installatie je bestaande project in Xcode en voer Product > Run uit op je iPhone.

# AGENTS.md — Codex instructions for Birding Companion

You are working on a private, non-commercial, native iPhone birdwatching app. `PROJECT_BRIEF.md` is the product and design source of truth. Read it before making architectural or UI decisions.

## Goals and priorities
1. Deliver a usable, reliable offline-first observation log and global illustrated bird guide.
2. Match the approved kingfisher species-detail visual direction closely, without sacrificing accessibility or responsiveness.
3. Preserve data integrity, privacy, and exportability.
4. Keep integrations (eBird, BirdNET, photo ID, CloudKit) modular, licensed, and testable.
5. Prefer incremental, reviewable changes over broad speculative rewrites.

## Latest species-page design override (22 November 2026)
The user's kingfisher and great hornbill right-hand reference panels supersede
older species-page layout rules below: three tabs (Overzicht, Informatie,
Waarnemingen) in an outlined ivory strip with a beige active segment directly
below higher English/Dutch headings. Overview is only large bottom-aligned
artwork with horizontal bleed; no facts, habitat footer or dots. Four slides
loop both ways. Span/bio, a compact interactive map and habitat footer belong
on Informatie. Keep Fraunces Dutch titles with -2% tracking and tighter leading.
See Docs/SPECIES_DETAIL_REDESIGN.md; native visual matching remains unverified.

Latest user override, 23 November 2026: show only existing detail illustrations
in the species carousel. With zero or one available slide, disable swiping.
If no detail illustration exists but a classic portrait does, temporarily show
the classic portrait in the overview, preserving its right-facing orientation.
This supersedes the older no-classic-fallback/placeholder-slide rule below.

Latest user override, 24 November 2026: keep overview artwork sizing/placement,
but allow tall illustrations to continue behind the title and tab strip rather
than clipping at the content top. The drawing canvas spans the page; the image
fit still uses the below-header viewport. On Waarnemingen, pin the count above
the scrolling rows, fade rows at the top only after scrolling, and add 50pt
bottom padding. Discovery has info, backup and nearby-settings icon buttons.

Latest user feedback, later 24 November 2026: pin the headers on Logbook,
Sessions, Goals, Identify and Countries with scroll-only top fades. Logbook
search is scoped to logged species; sort is an icon menu. Countries rank by
unique species count, not observation count, and expose a first-observation
map. Species observation-list bottom padding is now 104pt (24+50+30). Keep
observation/session/goal deletion explicit and atomic; session conversion keeps
exact logs and removes only their session link. Audio result quick-add is an
explicit user confirmation and may atomically create a live session. See
Docs/LOGBOOK_SESSIONS_MAP_UPDATE.md and Docs/LOGBOOK_ARTWORK_API.md.

## Non-negotiable design rules
- Warm **light neutral ivory** background, not dark/yellow parchment. Final tokens must be validated against the user's approved image.
- Characterful serif **only for the Dutch species title in the upper-left**; all other interface text, including English name, active tabs and navigation, is modern sans-serif.
- Dark charcoal typography; taupe/dark beige icons and accents; no green active tabs.
- The five species-detail tabs are in one rounded darker-beige container, with a light-ivory pill for the active tab. No underline or rule beneath it.
- Species page top nav contains back and centered title; no top-right share/bookmark/overflow controls.
- Beside the heading: three small round icon-only buttons for audio, Google image results, and `+` observation logging.
- Kingfisher illustration: one prominent hero plus three smaller views, without view labels. Do not show habitat illustration or distribution map on the overview screen.
- Facts display icon and value, no visible field labels; provide descriptive VoiceOver labels. Use a consistent small taupe icon family.
- Keep a 44-point minimum touch target and support Dynamic Type, safe areas, small screens, long Dutch names and VoiceOver.
- Do not use the original mockup as a literal source of scientific truth. Validate content separately.

## Owner bulk acceptance override — 24 November 2026

The owner explicitly requested accepting all locally API-generated primary and
dynamic images together, with specific corrections later, instead of mandatory
per-image checkboxes. The local importer may install those exact hash-bound
candidates with `ownerAcceptance.method: bulk-user-accepted-unreviewed`.
Do not mark anatomy/noProps/style checks as performed: keep those flags false
and record that individual visual review is pending. Technical file, provenance,
ID, transparency and no-overwrite checks remain required. Existing individually
reviewed assets retain their real reviews. This exception applies to the owner's
explicit bulk import, not automatic approval of future image generations.

## Latest approved artwork direction
- Dynamic/detail illustration top edges must finish naturally or fade to transparency; never sharply crop a trunk, branch or other prop at the upper canvas edge. Keep heads/beaks fully inside the top edge. Include this constraint in all future generation prompts and visual reviews.
- Classic primary illustrations for compact contexts show ONLY the bird, without branches, perches, rocks, plants, water, food, ground or shadows, on transparent background. Include the whole bird and natural feet. This applies to all existing and future classics; dynamic/detail scenes may retain props. Future primary imports require composition: bird-only and a hash-bound anatomyReview.noProps attestation.
- Anatomy QA is mandatory for every new or revised image, at individual full-image resolution before installation. Trace exactly two wings from their shoulder attachments: an open near-side wing replaces its folded silhouette; never leave a second folded wing on that flank. One head and one beak only. In a straight rear view the bill points away and is normally hidden; never mirror bills or eyes onto both sides. Use these constraints explicitly in generation/edit prompts. Record a hash-bound visual review in the import mapping; file/alpha checks alone do not establish anatomical correctness. If any view is ambiguous, regenerate or simplify the pose before accepting. These human/model visual checks reduce errors but cannot guarantee anatomical accuracy.
- Flight illustrations (slide 4) must ALWAYS use a centered ventral view directly from below: head/bill toward the top, tail toward the bottom, both wings spread left/right at approximately equal height. Show species-correct belly and underwing plumage. Keep the whole bird inside the canvas on transparent background. This replaces the former right-facing side/three-quarter flight pose for all existing and future species. Classic thumbnails still face right. Use `projection: centered-ventral-spread` in the artwork import/manifest.
- Every species needs five separate media roles: classic right-facing illustration for compact contexts, dynamic species-detail hero, front illustration (slide 2), rear illustration (slide 3), and a flight illustration (slide 4). Detail slides must not reuse the classic thumbnail. Missing roles must use explicit placeholders. Dynamic compositions should be species-specific (for example fish-carrying kingfisher, pecking woodpecker, hovering kestrel); not every bird needs to be moving.
- All classic primary bird illustrations must face right throughout the app. Review each new asset and use the shared `PrimaryBirdImage` renderer for consistent orientation; retain original source files and record any display reflection in the artwork manifest.

## Implementation rules
- SwiftUI first, with lightweight feature-oriented structure and protocol-based services. Use SwiftData for user-owned records if it meets sync/migration needs.
- Keep species IDs stable and independent of translated names. Record taxonomy version.
- Treat photo/sound identifications as suggestions until the user confirms.
- Never silently overwrite observations or drop imported data. Support export and tests.
- No hardcoded credentials, tokens, or user-private location data in source control.
- No unlicensed fonts, photos, sounds, models or scraped image assets.
- Google Images action: open a dismissible scrolling search view where allowed, or offer a browser fallback; do not scrape Google or assume an official Google Images API.
- Network-dependent features must have clear loading, error, empty and offline states.
- Request location, microphone and photo permissions only when relevant.
- Keep UI copy in Dutch by default; store both Dutch and English bird names.

## Workflow and verification
- Before coding: inspect repository, read brief, identify target files, outline a short plan.
- After coding: summarize changed files, behavior, and known limitations.
- Run available formatting, static checks and tests; report exact commands and results.
- **Do not claim an iOS build or simulator test passed unless Xcode actually ran.** During iPad/Codex Cloud work without macOS, state that native compilation remains unverified.
- Make small commits/PRs with descriptive messages. Do not modify unrelated files.
- If reference images are missing, request upload or use an explicitly labeled placeholder. Do not hallucinate assets from previous ChatGPT conversations.
- Ask before choosing paid services, changing taxonomic authority, or introducing dependencies with uncertain licenses.

## Phase 1 task definition
Build the kingfisher species-detail SwiftUI screen, reusable design tokens, tab component, facts component, and a minimal local observation form. Use a small mock species repository and add unit tests for basic models and observation/lifelist logic. Add a README documenting how to open and build in Xcode later, including prerequisites and unverified items.

## Definition of done for each PR
- Changes are scoped and documented.
- No secrets or copyright-problematic assets added.
- Accessible labels and sensible layout at multiple text sizes.
- Tests added for meaningful logic changes.
- Honest verification notes; no invented test results.


## Global artwork production scope
Latest user override, 23 November 2026: produce only missing primary and dynamic
roles for now. Front, rear and flight are deferred, including for partial sets.
Keep existing approved assets and the five-role model. This supersedes the
five-role production scope below until the user resumes the deferred views.

The user authorized completing all five illustration roles for all catalog
species, using habitat-grouped, reviewable batches, without asking approval for
each batch. Keep existing species/observation IDs, the shared style and the
centered ventral flight standard. Refresh Scripts/illustration_production_queue.py
after each batch. The queue is an inventory, not a background execution service;
never imply all remaining images are being generated after a turn ends.

## Latest feedback — milestones and local maps, 24 November 2026

Milestones use a fullscreen olive/light overlay, tap anywhere to dismiss with no
close icon. Baseline existing history and suppress import/restore replays.
Discover report badges open read-only native maps for both logged and unlogged
species, with source links beside the close button. Never invent observer names
or times that providers omit. Session/country detail maps show all their valid
log points; the general Countries map still shows each species' first log.
The logbook home filter uses a privately configured local home point and 150m
radius; no private addresses in source control. Local bird settings use a
fullscreen back/header flow. See Docs/MILESTONES_AND_REPORT_MAPS.md.

## Session enhancements — 25 November 2026

Sessions has header search, foreign-country circle flags (except BE), and
species-voted habitat illustrations with an editable optional habitatSceneID.
Species rows on session details link to species pages; detail bottom padding
is now 79pt plus general padding. The owner authorized a one-time +2h correction
of existing completed sessions, including linked logs. Preserve recovery copies
and atomic migration receipts, never shift active/future sessions or standalone
observations. Receipts must survive ordinary saves, export and restore. See
Docs/SESSION_SEARCH_HABITATS_AND_TIME_CORRECTION.md.


## Artwork repair direction — 25 November 2026

No source illustration may crop at the right edge; reserve at least 6% clear
transparent margin. Use both wings folded or both naturally open, never the
far-wing-only pose with a folded near wing. Check bilateral shoulder attachment,
swallow wing roots and species-specific proportions. Research every identified
plumage repair, especially buntings, with sex/age/morph explicit. See
Docs/ArtworkRepairIntake20261125.json and Docs/ARTWORK_REPAIR_REVIEW_PACK.md.
The uploaded repair archive was not readable through the 32 MiB transfer tool;
no image review/replacement may be claimed until the compact pack is supplied.

## Repair pack received — later 25 November 2026

The compact archive has now been read: 80 previews, 62 species, 79 distinct
roles. One identical fantail occurs in two categories. Preserve complete primary
art for Black-and-white Warbler and Monk Parakeet; repair their dynamic scenes.
The hash-bound plan has 77 targets, pilot six, four missing additional species.
See Docs/ARTWORK_API_REPAIR_GUIDE.md. Input review was of compact previews, not
full originals; new output has no visual approval. Replacement must match exact
rejected source hashes, retain backups, and require explicit local acceptance.

## Approved repair import override — later 25 November 2026

The owner visually approved all generated repair outputs. For this explicit
owner-accepted import, 6% right clearance is advisory; require positive measured
clearance and retain hash-bound acknowledgment for narrower margins. Do not
claim anatomy/plumage QA. Keep 6% in generation prompts, and preserve source
hashes, backups, frozen recipe/checkpoints and all unrelated assets. The small
updater changes only the known original repair runner, keeping generated PNGs.

## Combined local artwork import — 25 November 2026

The owner requested importing the uninstalled logbook batch together with the
approved repairs. Use the offline staged combined importer; superseded original
roles must match the frozen repair hashes. Preserve all other assets and source
checkpoints. Commit both batches only after preflight; support rollback/recovery
and no-op reruns. See Docs/LOGBOOK_AND_REPAIR_IMPORT.md. Installer updates do not
update app UI; session habitats require building the current Swift project.

## Carry over locally imported artwork — 25 November 2026

A fresh project archive does not contain every previously imported local batch.
When migrating, merge missing old-project imagesets and their exact manifest
records, preserving all newer destination artwork/repairs. Do not replace the
whole resources directory or manifest. See Docs/ARTWORK_CARRYOVER_AND_SESSION_RENDERING.md.
SessionHabitatArtwork must keep a concrete placeholder mounted while its image
is nil so the initial loading task has a view to attach to.

## Field feedback override — 26 November 2026

Audio capture continues across app navigation, background and lock; manual stop
and process termination end it (respect OS microphone interruptions). Use the
local audio Live Activity/deep link, no push server. Audio plus opens a normal
observation form when no session exists; it must not create a session implicitly.
Freshly heard audio species still move above other results, with pinned species
first. Only freeze row ordering briefly while a plus is actually pressed so the
button remains a stable touch target. Never suppress unknown-map candidates;
use broad geographic margins to retain plausible wanderers. A manual discovery
location must never replace GPS for audio or observation logging. Session rows
use large right-bleeding habitat art and full-width separators; flag circles
match the 22pt country detail header. Ship the in-place field updater to retain
private maps, local artwork, app identity and signing; see Docs/FIELD_UPDATE_20261126.md.

Latest follow-up, 26 November: never hide Audio ID species for geographic
implausibility; show a soft red dot for extreme distance and orange for unlikely.
Keep live result promotion and stable plus presses. The live session search
rest group uses an ONWAARSCHIJNLIJK family-style heading. Move session habitat
art down 20pt and its fade right 40pt. All fullscreen maps have an opaque,
enabled north-reset compass; preserve center, zoom and pitch when resetting.

Latest layout/location follow-up, 26 November: session art is now 35pt down and
its fade 70pt right relative to the first field version. Use a separate fixed-size
needle for the native compass; do not transform UIButton's internal imageView.
Use fine close strokes, rounded external-link corners, and move session detail
sorting down 15pt. Linked observation titles inherit the session's meaningful
name. Repair coordinate/empty names gradually through the existing place service,
recheck stale results, preserve original names and recovery copies, and never
change IDs, coordinates, times, counts or user-written meaningful names.

Latest fixed-header feedback, 26 November: Sessions/Goals bottom padding 104pt;
session artwork now 40pt down. Use scroll-only top fades below fixed back/title
headers, including forms/backups and photo/audio pages; no always-visible fade.
Habitat menu is a full-width rounded beige field with arrows on the right and
no helper sentence. Editing footers reduce bottom padding from 20pt to 5pt
under delete; creation footers retain 20pt. Preserve keyboard/focus, safe areas
and all existing form actions.

Latest habitat-field tweak: existing-session habitat menu 5pt higher, with a
single fine downward chevron in place of the up/down pair.

Latest artwork follow-up, 26 November: modest display enlargement for eight
primary portraits and two dynamics; shift BN01170/BN02171/BN02172 dynamics
45pt right. Full-fit the named repaired/new dynamics so corrected source
framing is preserved on screen. The new 15-role local production round freezes
11 rejected source hashes from the owner's current project and adds four
missing roles (Eastern Cattle Egret and Black-bellied Tern). Do not change the
old 77-role recipe/checkpoints. See Docs/ILLUSTRATIECORRECTIES_20261126.md.

Latest owner adjustment: shift BN01170/BN02171/BN02172 dynamic artwork another
45pt right: x offset is now +40pt (original -50pt + 90pt total). No generation
or source-image changes; preserve the frozen local 15-image plan/checkpoints.

Latest detail feedback: GoalDetailView gets 35pt additional bottom padding.
Oversized Dutch species-title words prefer compound boundaries (for example
Bruinkopbaard-vogel), then Dutch Core Foundation hyphenation, using the actual
font/available width. Preserve catalog/search spelling and VoiceOver names.
The owner's Lineated Barbet dynamic original is absent from this workspace;
do not claim a source-art correction without receiving and inspecting that PNG.

Species-title build fix: recent Apple SDKs require CFLocaleIdentifier in
CFLocaleCreate. Obtain it through CFLocaleCreateCanonicalLanguageIdentifierFromString;
do not pass CFString directly. Preserve Dutch compound/dictionary wrapping.

Owner follow-up 27 November: goal details another 30pt bottom padding (89pt
specific bottom padding plus the existing 20pt general inset). Dynamic Pintail
BN00461 and Greylag Goose BN00525 display at 1.35x previous size. Full-fit the
nine named repair dynamics including Rufous Sibia BN04617. Prepare a separate
local nine-role replacement round for the eight reported wing errors and sibia
right crop; preserve the old 15/77-role recipes and checkpoints. Use both wings
folded for these eight corrections, true transparent edges and exact local
source hashes/backups. See Docs/ILLUSTRATIECORRECTIES_20261127.md. No new originals
are present here, so do not claim full-image review or completed generation.

Photo ID follow-up, 30 November: both reported test species (Corvus corone,
Saxicola ferreus) have existing reference coverage. Preserve pinned model/labels
and local-only inference. Keep raster RGB orientation, separate unmapped Aves
from non-bird rejection classes, retain tentative close matches with explicit
uncertainty and up to five results, and keep clear non-bird/very weak abstention.
One 1.25x center-crop retry only after no matches; no pooled cross-crop scores.
Allow re-cropping the original photo. Never claim measured accuracy or a native
build without Apple runtime. See Docs/PHOTO_ID_UPDATE_20261130.md.

Interface follow-up 30 November: photo controls/photo/crop/location gaps 12pt;
Mogelijke vogels +10pt above and -20pt below (4pt). Photo location has debounced
place/address search with explicit result selection, stale-response protection,
a flexible smaller map and non-scrolling footer actions. Session header gap
-20pt; creation map/name/GPS/habitat gaps 16pt instead of 24pt; time fields right
of date. Habitat choices use actual atlas thumbnails in a separate picker (native
menus cannot reliably render the async SwiftUI artwork). Keep automatic selection,
draft-only changes until saving, and the fine shared current-location arrow.
See Docs/INTERFACE_UPDATE_20261130.md. Preserve prior photo-ID behavior and local data.

Habitat picker thumbnail correction: no beige tile backdrop; use a separately
cached transparent-paper variant of HabitatArtworkCache. Only edge-connected
white/ivory paper becomes zero premultiplied RGBA; preserve enclosed whites,
existing alpha and all source masters/manifest hashes. Other habitat views keep
their original default ivory-normalized rendering. No generation required.

Owner approval, 1 December 2026: all 40 images in CHAT_ILLUSTRATIONS_20261130.json
are explicitly accepted. Preserve exact original hashes and false independent
review flags. The additive offline chat-import bundle reuses the carryover
transaction and must retain existing destination art, including newer local
versions. No API image production is involved. See Docs/CHAT_ILLUSTRATIONS_IMPORT_20261201.md.

Owner instruction, 2 December 2026: provide one importer for all nine new chat
series (360 images / 180 species). This authorizes bulk installation of these
exact hash-bound candidates only; preserve independent review flags as false
and existing destination images. The small offline bundle reads existing ZIPs
or extracted series and reuses the staged carryover transaction. No new image
generation, app-code changes or user-data changes. See Docs/CHAT_SERIES_IMPORT_20261202.md.

Owner storage clarification, 3 December 2026: retaining duplicate unpacked chat artwork is unnecessary. After SHA-256 verification against PNG originals in retained, CRC-checked downloadable ZIPs, local generated/unpacked work PNG copies may be removed. Preserve all ZIP packages, app files and metadata; keep an archive/hash index for restoration. This supersedes preserving every loose work copy, not preservation of original image data in archives.

Owner storage override, 4 December 2026: the owner confirms all delivered packages through series 29 are saved and explicitly authorizes removing old workspace items to continue chat generation. Their published ZIPs may be evicted locally after checking exact bytes against a pushed Git commit. Preserve app files and catalog/selection/hash metadata. Keep commit/path/hash restoration records; do not rewrite Git history or remove published downloads. Tracked evicted ZIP paths use local skip-worktree flags, so no repository deletion is committed. This approval does not imply the owner has downloaded later series.

Owner continuation, 5 December 2026: “je mag geschiedenis wissen en verder doen”.
Local previously delivered archive copies through series 49 were evicted after
exact verification against pushed commit 97d0cb2; published downloads and Git
history remain intact. Restoration records are in
Docs/CHAT_ARTWORK_LOCAL_CLEANUP_20261205.json. This is workspace cleanup,
not confirmation that every archive was downloaded and not approval of new art.

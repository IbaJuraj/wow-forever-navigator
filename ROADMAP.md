# WoW Forever Navigator – roadmap

Approved 2026-12-13. Mobile-first, Slovak UI, English game names, Alliance travel model, offline PWA. Preserve existing player data.

| Version | Scope |
| --- | --- |
| 1.11 | Mobile navigation, overview, interactive maps, flight-point filters, character profiles |
| 1.12 | Talent calculator, saved builds and leveling plans |
| 1.13 | Travel planner improvements, boats and tram |
| 1.14 | Dungeon entrances, levels and visit planning |
| 1.15 | Professions, trainers, farming and materials calculator |
| 1.16 | Abilities, rotations and XP calculator |

Deferred indefinitely: quest helper, gear calculator, achievement tracker, auction house. Do not expose empty modules in the UI.

## 1.11 preview 1

- Separate travel, flight-point and settings screens; direct discovered-point filter, clear search and continent counts.
- Original character retains wowForeverRoutesV17 and legacy fallback; second character uses separate key wowForeverRoutesV17:second. No data copied to second profile by default. Existing WOWFP1 export/import remains scoped to current profile.
- Existing flight network and travel calculations unchanged. No map coordinates invented. Geographic map and full overview pending verified continent geometry, marker positions and usable artwork rights; local zone coordinates are not continent coordinates.
- Need browser tests, including iPhone PWA upgrade and both profiles, backup/restore, offline and regression on route calculation before merging. Existing 1.10 production remains unchanged.

## 1.11 preview 2

- Overview with active character and per-continent discovery totals.
- Original schematic continent view, not geographic boundaries or game artwork. All 35 existing points have selectable markers and cited local map coordinates (Classic WoW Forever, CC BY 4.0, build 1.60.1.70862). City coordinates use city maps. Map and list share filters and discovery state. Marker detail supports toggle, route origin and destination. Zoom buttons and scroll area; pinch/full geographic map not implemented.
- Static checks: both inline JS scripts parse; all 35 IDs represented exactly once; all 35 coordinate pairs present; existing nodes/edges identical to main. Browser, offline cache, storage migration and touch interaction still NOT_RUN. Geographic layer remains pending. Do not merge.

## 1.11 preview 3

- Replaced schematic rows with an original continent-coordinate point plot, without copyrighted game art or invented zone boundaries. 35/35 points have local and continent coordinates; 5 same-name records with different faction in source are explicitly marked indicative (LH, TO, EV, GA, MO). Continent source: https://azerothtools.com/forever/maps/eastern-kingdoms and https://azerothtools.com/forever/maps/kalimdor; eligibility and zone coordinates from Classic WoW Forever. Crop is visual only, not a game distance scale.
- Optional zone labels, fullscreen, pinch zoom implementation, map/list shared state. Corrupt stored profile cannot be silently overwritten. No new storage keys for markers.
- Checks: 2 inline scripts and SW parse, 35 marker projections inside extent, 3675 route queries across all three flight modes with flight restriction and endpoint checks; 272 directed edges and all nodes unchanged. Browser/iPhone touch, PWA upgrade and storage migration remain NOT_RUN; geographic terrain and exact zone borders pending rights/verified geometry. Do not merge.

## 1.11 preview 4

Original vector sketch added as a non-geographic illustrative background, with schematic area highlights. Actual game artwork not bundled: OpenMap explicitly excludes Blizzard textures from MIT. Optional local image is session-only and calibrated using two specified flight points; no upload or persistence. This is approximate and not a verified geographic layer. Marker detail can be dismissed. Model comparison and JS/SW parse passed. Real browser and physical iPhone acceptance still pending.

Browser regression suite prepared for mobile Chromium (not physical iPhone). It exercises seeded original and secondary profiles, map/list, filters, route selection, backup, offline reload and corrupt-data protection. CI result must be checked before release.

## 1.11 RC1

Preview 4 mobile Chromium regression completed successfully in GitHub Actions run 49148450685 after pinning Ubuntu 24.04. RC1 simplifies navigation, adds discovery progress, improves narrow display layout, removes invented coastline while keeping coordinate highlights and optional session-only local image. Coordinates and route graph unchanged. Adds five viewport regression checks and a static preview artifact; no public deployment. Exact geographic art/boundaries and five indicative coordinates remain unresolved; physical iPhone and RC1 CI pending. No merge.

RC1 acceptance preview isolation: dedicated test-only localStorage keys (original, secondary, legacy, active), cache namespace and manifest name. Host only on a separate HTTPS origin; a subfolder under the production service-worker scope is not safe for initial navigation. GitHub artifact is a static package, not an online preview. No production deployment or real data access.

## 1.11.1 Map & UX Update (candidate)

Physical iPhone screenshots show 12/35 preserved and marker detail working. Changes: fit one continent at 100%, no nested scrolling at fit, 20px visible marks with retained 44px touch targets, automatic collision-aware labels enabled by default (omissions indicated), no decorative ovals, compact non-overlay detail, compact fullscreen, sources and optional image below map, direct online geographic links per continent. No new game artwork: redistribution rights and matching geometry not confirmed. Preserve all 35 points, 272 edges, coordinate model and storage keys. Added targeted regression checks; pending CI and iPhone acceptance.

## 1.11.1 – physical iPhone owner review / pending defects (2026-12-14)

- BUG-01 HIGH: owner demonstrated invalid Human + Shaman selection in profile and travel UI. Verify the actual WoW Forever race/class matrix before implementation; do not assume Vanilla rules.
- BUG-02 HIGH: add dependent race/class filtering and validation in both selection directions.
- BUG-03 HIGH: validate existing/imported profile combinations, show a corrective choice without silently changing race/class or losing discovered flight points, and preserve independent profile storage.
- UX-01 MEDIUM (proposed): separate character editing from travel planning; retain relevant movement choices in travel.
- UX-02 MEDIUM (proposed): compact character settings for iPhone.
- Regression: valid and invalid combinations, both profiles, legacy data, offline persistence, 12/35 discovered points preserved; actual game matrix must be sourced before adding Talent Calculator. No code change or publication in this review.

## 1.11.2 proposed consolidated scope — owner screenshot review (2026-12-14)

Evidence: owner archive Wow.zip, 28 screenshots IMG_2154–IMG_2181, actual iPhone Safari 1.11.1. Main profile visibly retains 12/35 discovered points. Review only; code unchanged. Scope below proposed for owner approval, except explicit requirement to validate all race/class combinations and display “Neplatná kombinácia”.

### P0 — Character model and travel validity
- Validate the full 10 faction/race variants × 9 classes (90 cells, 56 valid / 34 invalid according to client-checked matrix). Alliance: Human warrior/paladin/hunter/rogue/priest/mage/warlock; Dwarf warrior/paladin/hunter/rogue/priest/shaman; Night Elf warrior/hunter/rogue/priest/druid; Gnome warrior/rogue/priest/mage/warlock; High Order Skyborne warrior/hunter/rogue/mage/druid. Horde: Orc warrior/hunter/rogue/shaman/mage/warlock; Undead warrior/paladin/rogue/priest/mage/warlock; Tauren warrior/hunter/shaman/druid; Troll warrior/hunter/rogue/priest/shaman/mage/warlock; Windshaper Skyborne warrior/hunter/rogue/shaman/druid. Sources: https://worldofwarcraft.blizzard.com/en-us/news/24304075/ ; https://worldofwarcraft.blizzard.com/en-gb/news/24302071/wow-forever-meet-the-new-skyborne ; https://endgametools.com/en/wow-forever/news/wow-forever-race-class-combinations (client build 1.60.1.71139). Prefer dedicated official Skyborne guide and client-checked table over conflicting general table; verify live creation if discrepancy. No speculation about future pairings. Versioned centralized data shared with future talent calculator.
- IMG_2154,2163,2168,2169: validate both selection directions, persistently show red accessible inline “Neplatná kombinácia” with reason and alternatives; no silent race/class changes, no invalid save or ability/talent activation. Existing invalid profile must remain recoverable with its discovery data unchanged. “Nezadané” is incomplete, not invalid. Alliance-only routing must be stated; Horde combinations may be stored in reference data but not treated as supported Alliance routes. Distinguish Skyborne faction explicitly. No forced migration of ambiguous old Skyborne.
- IMG_2170: mounts +60% and +100% appear available at level 1. Verify and enforce level 40/60, learned riding confirmation; check travel form, trained ability, racial passives and stacking against current Forever data. Disable unavailable choices with reason; fallback only movement calculation to walking, not rewrite character. Level 1–60 integer validation, verify class abilities at boundaries. Source https://www.wowhead.com/forever/it/guide/unlocking-riding-skill-mounts .

### P1 — Mobile UI / workflow
- IMG_2154,2162–2164,2172–2175: character editing as separate compact section reachable from overview/settings, optional user-entered name per profile; travel shows short character summary and movement selector, not repeated long profile form. Keep profile switch visible/useful, collapse installation help after read, compact header on subpages; no redundant navigation actions without purpose.
- IMG_2155–2161: map filters occupy much screen, duplicate “Iba objavené” control, truncated placeholder. Compact search + status/continent filters, clear as inline affordance, quick chip counts, map/list clearly distinguish; keep default labels, 100% fit; avoid misleading unlabeled markers, label overlap/disconnected names (selected marker label plus list fallback); meaningful legend for dashed markers. Keep full screen controls accessible and clean; move custom picture, sources and bulk actions under advanced settings. Geographic artwork still pending licence/alignment; don't claim map completed. Confirm both continents and selected marker usability on physical iPhone.
- IMG_2162–2175: compact From / To and direction toggle, swap for city travel, explicit dungeon outbound/return, keep independent selections, close suggestions on selection, constrain suggestions to visible keyboard area and provide clear search/no results. Review whether sort labels “Miesta/Oblasti” clear. Keep result visible/accessible after choosing route; don't force scroll past profile. Route preference beside result, clear summaries and compact steps, alternatives collapsed by default, avoid broken time wrapping, show transfer count and estimated travel vs waiting, no invented precision. Do not change routing model unless evidence supports it. IMG_2165–2167 specifically show alternatives, estimated times, and awkward wrapping.
- IMG_2176–2181: split settings into Postava, Doprava, Záloha, O aplikácii; clear active profile, copy/paste/export/import actions and import confirmation, backup status. Current WOWFP1 is flight points only, not full profile; preserve backwards compatibility and label scope. Technical references and old v1.10/v1.5/v1.4 notes move into versioned technical details, keep honest model limitations, date and source links. Make ship/metro table mobile-readable. Preserve all known data and route model.

### Acceptance before 1.12
- Automated exhaustive 90-cell truth table, valid/invalid transitions both directions, legacy invalid profile, incomplete selection, faction scope, levels 1/19/20/29/30/39/40/59/60 and invalid values, learned skills, profile switching, discovery data, import/export, offline upgrade, map fit/labels and routes, small/large viewport. Add mobile WebKit if feasible; physical iPhone acceptance remains required. Keep actual user profile untouched by tests. Consolidate in one release block, no unnecessary manual steps. No implementation authorized by this review alone.

## 1.11.2 candidate – implementation checkpoint

Centralized 90-cell race/class matrix, two Skyborne variants, bidirectional disabled incompatible options and red inline error for invalid existing/forced selection; draft editor with explicit save/cancel and profile name. Alliance-only route gate; incomplete/invalid profile uses no movement bonus. Riding gates require learned tier and level; model boundary checks 48/48; matrix 56 valid /34 invalid. Existing profile keys, 35 flight nodes, 272 edges and coordinates unchanged. Compact map filters, legend, character moved out of travel, estimates split movement/waiting, search viewport limit, named dungeon direction, settings shortcuts, backup copy/paste and import confirmation. Browser regression expanded; pending. Still open: exact map artwork, comprehensive visual Settings redesign, WebKit/physical iPhone and real PWA upgrade, full independent matrix test file. No production deployment until CI.

Additional candidate hardening: independent 90-cell truth-table and 2,080 gate combinations (five profile types × 13 levels × eight learned-state permutations × four movement modes), explicit dungeon outbound/return buttons, retained invalid level for correction, updated UI tests to use actual visible map chips. CI and WebKit/physical iPhone still pending.

CI first candidate failure: Playwright assertion treats disabled HTML option as enabled despite actual disabled attribute; test corrected to read DOM property. Added actual 1.11.1 → candidate service-worker migration test with synthetic 12/35 and invalid Human Shaman, isolated localhost. Pending CI.

Settings completion candidate: separate transport, backup, app and technical sections; concise subpage header, backup copy generated from active profile; Linux WebKit smoke job added. Production unchanged. Exact geographical map remains unresolved.

Chromium browser regression PASS on 15d9e43 including five viewport sizes, rules unit PASS (90 + 2080), upgrade test stopped on ambiguous .eyebrow locator before migration. Fixed selector to main > .eyebrow. Latest candidate pending Chromium, real upgrade and WebKit.

Final e7c3472: rules, Chromium five viewport regression and Linux WebKit PASS; upgrade FAIL because old UI did not offer new worker. Root cause not yet proven. Candidate now observes already-installing workers and rechecks on visibility/focus. Upgrade fixture uses isolated no-store HTTP origin (no timestamp-based 304), waits for old registration readiness, checks waiting worker separately from UI and logs state on failure. No bypass of activation or data preservation assertions. Release HOLD until final CI.


## 1.11.2 — released baseline (2026-12-14)

Final candidate 855b3a4: run 49311088051 PASS, independent 90 race/class combinations (56 valid, 34 invalid), 2080 movement gates, Chromium five viewport sizes, Linux WebKit, actual isolated 1.11.1→1.11.2 PWA upgrade, synthetic 12/35 preserved and offline reload. Main promoted; Pages deployment 49321206703 PASS. Owner's screenshots IMG_2200–2209 show 1.11.2 and 12/35 on physical iPhone, settings and transport reference rendered; not a full functional acceptance of every control. Short URL /wow/ remains a separate portal deployment issue (portal deploy skipped); do not change global portal publication gates from this project.

## 1.11.3 — Map & Mobile UX (owner approved 2026-12-14)

Evidence: owner feedback on map title distance, missing continent/zone outlines, unwanted external geographic map link; Wow 1.zip contains 13 screenshots, IMG_2197–2199 belong to Lex Drive and are excluded; IMG_2200–2209 show Navigator settings, backup, transport and technical references. The archive does not contain a fresh map screenshot; map findings are owner-reported and consistent with prior review. Approval covers one consolidated UX block.

### High priority

- UX13-01: move “Moje gryfóny” directly above the visible atlas/list with discovery count; reduce excessive spacing and arrange compact search, filters, continent selection and view controls as one coherent unit. At 100% fit keep the whole selected continent visible in the map viewport, retain labels, marker detail, 44px touch targets and zoom/fullscreen.
- UX13-02: add a genuine recognizable continent coastline and/or zone outlines for Eastern Kingdoms and Kalimdor, preferably lightweight local vector geometry for offline use. Before bundling, document source, compatible redistribution license, version, projection/alignment and attribution. Verify anchor positions and marker placement for both continents, retain existing 35 points and five indicative position labels; no invented coastline, zone geometry, false precision or unlicensed textures. If reliable geometry cannot be obtained, report the blocker explicitly and leave the current point atlas honest rather than presenting an invented map.
- UX13-03: remove the prominent external geographic map link from normal map UI; retain required attribution/source references in technical information only. No external map dependency or embedded tracking. Optional user-owned map image remains advanced, session-only.
- UX13-04: compact mobile header on subpages; avoid duplicating profile/version/offline info, keep profile switch and update button reachable, sticky navigation must not obscure focused content. Preserve full overview and accessible text/touch controls.
- UX13-05: concise “O aplikácii” summary (version, Alliance, scope, estimated times, offline storage); technical method, data dates, sources, licenses and limitations remain accessible in separate collapsed details. Remove obsolete wording implying Horde movement is supported in Alliance routing. Retain all essential disclaimers.

### Medium priority

- UX13-06: use “Minimálne čakanie”, “Priemerné čakanie”, “Maximálne čakanie” while retaining existing none/avg/max semantics (0, half, full interval); explain that no live schedule is used.
- UX13-07: harmonize Settings rows, concise labels, short helper texts without unnecessary duplication, clear navigation vs expandable sections. Retain all existing controls and persist existing values.
- UX13-08: backup visual hierarchy, distinct export and restore workflows, clearly display active profile and WOWFP1 flight-points-only scope. Make create/copy and paste/import roles clear; maintain explicit import confirmation, cancellation, invalid-code rejection and clipboard fallback. Do not silently import or change backup format.
- UX13-09: replace narrow mobile boat/metro table with readable grouped rows/cards, prevent Skycutter word splitting, preserve all nine published-in-app lines and directional loop semantics; no unverified timetable or route changes.

### Acceptance and release gates

- One consolidated branch/PR, no direct production update until CI is green. Preserve both profile keys, 35 flight nodes, 272 directed edges, coordinates and all existing discovery, character and routing preferences. No unrelated portal or Lex Drive changes.
- Repeat established matrix (90), movement (2080), five viewport Chromium, WebKit and genuine 1.11.2→1.11.3 PWA upgrade with synthetic profiles and 12/35 discovery, offline reload, backup safety. Add map alignment, fit/labels/zoom, title adjacency, removal of visible external-map link, accessibility, compact layout, transport row and technical disclosure checks. Physical iPhone visual acceptance remains required.
- Current phase: approved implementation scope documented; code not yet modified. 1.12 Talent Calculator remains next planned feature after 1.11.3 acceptance. Geometry rights/alignment and short-URL portal publishing remain explicit open items.

### 1.11.3 implementation candidate

Eight UX items implemented: adjacent title/count and atlas, compact filters and header, external geographic navigation removed from normal map view, concise settings and about section with retained nested methodology, clearer wait labels (unchanged semantics), backup workflow with active profile and original WOWFP1 safety, nine readable transport rows. Map source links retained inside advanced technical details. No coastline or zone polygons bundled: OpenMap explicitly excludes Blizzard's coastline/masks/art from MIT (https://github.com/openmap-world/openmap); peligaming also excludes game-derived map data from MIT (https://github.com/peligwen/peligaming). Genuine compatible geometry and anchor alignment not established; UX13-02 HOLD. No fabricated geometry. 35 nodes/272 edges/coordinates and character matrix byte-equivalent via serialized comparison. Regression tests updated for actual 1.11.2→1.11.3 upgrade, no external map link, heading adjacency, touch target size, transport rows, wait labels and backup profile. Pending CI and physical iPhone. No production publication.

## 1.11.4 — unified header (owner approved)

Physical iPhone screenshots IMG_2212–2215 show 1.11.3, Dwarf Shaman, 12/35 preserved and improved map title/Settings layout. Overview had an intentionally larger header than other tabs; owner requested uniform compact height. Candidate removes promotional subtitle, moves full iPhone installation instructions under Settings → Offline režim a inštalácia, uses same compact title/status/profile/nav styling in every view. Update button and offline state retained; no functional JS changes, route and character data unchanged. Added exact geometry equality checks on tab switching in five Chromium viewports and Linux WebKit, installation disclosure tests and actual 1.11.3→1.11.4 migration. Pending CI. Geographic outlines remain HOLD: research found game-table-based schematic maps and map addons but no verified compatible reusable geometry with independently established alignment for the existing point atlas. No invented outlines or unlicensed art. Short URL portal deployment remains separate.

## 1.11.5 PWA update recovery (owner approved)
IMG_2216–2217 show 1.11.3 after successful 1.11.4 deployment; exact iPhone cause unknown. Permanent manual update check, server version probe, explicit status, registration retry and one-time coherent-shell recovery activation without forced tab reload. Preserve localStorage and scope cache cleanup strictly to Navigator. Future releases set RECOVERY_BRIDGE=false. Application logic unchanged. CI and physical acceptance pending.

### 1.11.5 R2 recovery hardening
First CI 49355536139: core rules and Chromium UI pass, migration and WebKit offline readiness fail. Log confirms downloads, not controller identity. R2 restores previously successful cache.addAll installation pattern and verifies root/index shell markers and all six resources before activation; claims clients before scoped cache cleanup. Worker provides version/complete/scope handshake. UI verifies matching active controller before green offline status, retries bounded readiness, distinguishes server availability from activatable version. No forced reload or profile mutation. Exact original device cause remains unknown; CI must prove actual migrations in both engines.

R2 migration test now demands direct controller identity and complete-cache response before a single reload, verifies resulting actual HTML, both profile contents, actual offline reload and manual offline response. Same genuine old-release fixture runs in Chromium and Linux WebKit. Diagnostic output on failure. Do not waive old-version migration or WebKit readiness.

### 1.11.5 R3 — origin outage acceptance
R2 run 49380007883: Chromium PASS both real migrations, 12/35 and secondary profile preserved, manual check and offline reload. WebKit smoke PASS; first old-release migration passed online controller/HTML/profile/current-version checks, then Playwright WebKit reported internal error on Page.reload with context.set_offline(True). R3 retains Chromium emulation and tests WebKit actual origin connection shutdown instead: uncached network probe must reject, reload must render current shell, complete cache indicator and both profiles must remain, manual update must report network/unverified status. No production code change; no waiver of actual offline behavior. Root cause of physical Safari incident remains unconfirmed. Release HOLD until both engines pass.


## 1.12.0 Smart Navigator — owner-approved map redesign (WIP, unpublished)

Owner screenshot IMG_2593: at 100% on iPhone several labels are omitted, displaced labels are ambiguous, and control panels compete for screen space. Preserve 35 flight nodes, 272 directed edges, both profile keys, discovered IDs and routing preferences. Do not mix map work into the 1.11.5 recovery PR; first integrate the stable recovery baseline when accepted.

- Implemented in this branch: stable per-continent marker numbers, matching numbered labels, color and status symbols, fallback clickable list with flight-point name and discovery state; north/south/alphabetical list sorting separately per continent. No new geometry or routing data. Added automated regression assertions for mapping, ordering and selected detail. Local JS/Python syntax checked; functional browser CI and real iPhone review pending (local Chromium executable missing).
- Next: compact mobile map controls, pinch centering, map position memory and clearer point cards; improve the existing private map image import/calibration without transmitting player images. Accurate bundled geography requires documented reusable rights and verified alignment (no fabricated outlines or copied game art). Until then label the atlas as schematic.
- Level suitability and safer routing require verified Forever zone-level and edge-risk data; unknown risk must not be presented as safe. Preserve current routing graph and time estimates until independently validated.
- Full-profile export/import, overview improvements and route visualization are planned for the consolidated 1.12.0 candidate. No release/version bump until coherent app shell/assets and migration tests are ready.
- Release gates: 1.11.5 recovery accepted, map functional regression on both engines, physical iPhone visual acceptance, no profile loss, no production deployment without owner decision. This branch is a development preview, still carries the base version 1.11.5.


### 1.12.0 consolidated candidate — unpublished
- Added route overlay, full dual-profile backup, level guide and a 34-entry dungeon/wing catalog (8 existing route endpoints). Catalog does not invent routes for missing graph nodes. Source: https://www.wowhead.com/forever-ptr/guide/dungeons-overview-locations-details (2026-11-26).
- R5-based preview WebKit run 50563857208 failed readiness: SecurityError on worker-update, active worker without controlling client. Consolidated candidate avoids redundant registration/update for same server version and requests claim from a verified active worker on uncontrolled pages. No automatic reload and no profile changes. Root cause not proven; full migration gates remain mandatory.
- Coherent version 1.12.0 across HTML, worker, version endpoint and tests; no production publication. Require green Chromium + WebKit and physical iPhone review.


### 1.12.1 — iPhone map feedback
Single visible continent with per-continent count/switch, filtered auto-fit with optional full extent, labels without repeated numbers and leader connectors, original schematic backdrop (not verified coastline nor game art), preserved user-private image calibration. Separate candidate version to avoid ambiguous PWA cache identity. Await CI and private actual iPhone review; production unchanged.


### 1.12.2 — iPhone map readability and PWA candidate
No fabricated coastline; explicit schematic/private map switch, local map persists, single-continent selector always available, small markers retain 44px targets, expanded collision candidates and immediately visible complete name list. New service worker serves version-labelled no-store navigation responses and claims after cache cleanup. Explicit update action uses fresh versioned navigation; migration gate checks fully activated controller and tests prior production and both preview versions. No production changes.


### 1.12.3 consolidated candidate — owner-approved, unpublished (2026-12-20)
- Preserve 1.12.2 map, profile, route, level guide and dungeon improvements; production screenshots confirm 1.11.4 active profile 12/35, travel calculates, intermittent startup failure. Actual device root cause unknown.
- Prior migration failure: old document after confirmed new controller in both engines. Introduce canonical versioned navigation/verified cached shell, response trace in strict single-reload migration, add 1.12.2 baseline. Independent read-only rescue backup on boot failure; suppress profile writes until initialization succeeds; green offline status requires successful boot; visible changelog. No production modification. CI and physical Safari gates remain.


### 1.12.3 R2 — isolated update recovery, unchanged feature scope
Run 50642887684: Chromium functional regression and startup rescue PASS; automatic migrations from five baselines FAIL (new controller confirmed but stale navigation; new worker navigation trace empty). WebKit smoke FAIL offline readiness, migrations and rescue not run. Restore the previously passing 1.12.0 worker pattern (claim before cleanup, no synthetic navigation redirect); use new revision-specific cache, coalesce UI verification, acknowledge verified claim, provide manual versioned navigation when worker is ready but tab is uncontrolled. Independently test fresh-tab manual recovery using same context without clearing storage even if single reload fails; preserve FAIL for automatic gate. Split CI checks so WebKit smoke failure cannot suppress migration/rescue evidence. No direct production changes; no new public version. Physical iPhone check pending.


### 1.12.3 R3 — GitHub Pages release candidate, owner-approved manual update
Prior R2 CI 50646985505: functional and rescue checks passed; all ten manual migrations preserved profiles and passed offline reload, while automatic single reload failed. Owner approved manual versioned navigation and requested publication on GitHub because the private Safari preview reports a service-worker redirected-response error. Normalize only verified redirected HTML navigation responses, retain original profile keys and add a real HTTP redirect fixture in both engines. Manual migration remains mandatory; automatic single reload remains visibly reported as FAIL when it fails, and strict test invocation still fails. CI's explicit manual-release mode accepts only that known limitation, not profile, offline, redirect or other UI failures. Preserve a production rollback branch. Physical iPhone verification remains outstanding.

### 1.12.4 — continent outline and owner-approved fixes
Owner requested a visible landmass (IMG_2825), superseding the earlier "no outline" rule. Original hand-made approximate coastlines for both continents, fitted to the existing 35 point positions and labelled as indicative in the UI; no game artwork, no zone borders. Also: label/connector collision avoidance, metro in the route summary, Slovak plurals, unified "gryfón" wording, update message shown only together with its header button, full-width dungeon search and untruncated route fields. Routing data and storage keys unchanged.

### 1.12.4 — consolidated release review (2026-12-24)
Owner approved adopting the supplied Claude 1.12.4 source and publication after CI. Preserve original approximate contour geometry and 35 node positions, 272 directed edges, both profile keys and private map storage. Distinguish the two Mount Hyjal and two Feralas markers by flight-master location name; retain zone names in details and filters. Include portal + foot in transport summary, and assert all existing transport types, 35 nodes and 272 edges. Extend both browser checks of map labels and retain old-version migration tests including actual 1.12.3 release. Automatic single-reload migration remains a known limitation; previously approved manual fresh-tab recovery remains the mandatory release gate. Physical Safari verification follows publication.

### 1.12.5 — stability, honest routing, compact map (2026-12-25)
- Update: root cause of the "single reload" failure is a race. A reload issued right after the new worker takes over can be answered once more with the previous shell; the next one is correct. Open tabs now finish the switch themselves, once per version, never while a character form is open. A one-time worker bridge moves tabs of 1.12.4 and older. Header button stays as fallback. The Chromium gate is strict and uses ten-minute HTTP caching like GitHub Pages; WebKit stays diagnostic until its first CI run, physical iPhone unconfirmed.
- Routing: fewest transfers is an exact search limited to 1.5x or +10 min of the fastest route. Excavation Site: Wetlands is a routed endpoint (9/34). 272 edges and 35 points unchanged.
- UI: folded filters, single continent switch, detail directly below the map, profile switch in Settings.
- Data: storage persistence request, backup reminder stored under wowNavigatorBackupInfo125; profile keys and backup format unchanged.

### Agreed order from here
1. 1.13.0: walking access to undiscovered flight points (13 of 23 unreachable for the level 35 test profile; Astranaar to Auberdine detours via Booty Bay), Shen'dralas, "Kam teraz" card.
2. 1.14.0: discovery trip (several undiscovered points in one route), mount reminder at level 40, more dungeon routes, raids.
3. Later: talents, professions, rotations.

### 1.12.5 — accepted on physical iPhone (2026-12-25)
Owner screenshots: V1.12.5, offline ready, profile (level 35) and 12/35 points preserved. Found there: Safari's floating toolbar covered the point detail.

### 1.13.0 — first-visit access and "Kam teraz"
- 20 walking legs (40 directed edges, 312 total) so every flight point is reachable before its flight is unlocked. Each leg has directions, the hardest zone's lowest level and a source flag: published road time (7 yd/s) or own rough estimate, shown in the UI.
- Planner first avoids legs five or more levels above the character; if nothing else exists it uses them with a warning.
- "Kam teraz" suggests up to three undiscovered points from a chosen place, always including one exactly in range when reachable; Shen'dralas appears for levels 35-45. The chosen place is stored as `here` in the profile (backup format unchanged).
- Unverified: walking from Tainted Foothills to Summit of Eternity (sources disagree); estimated times need in-game checks.
- WebKit first-visit race (active worker, uncontrolled page): the page now reconnects itself with one reload per session. Found by CI, older than 1.13.0.

### 1.13.0 — simplified screens and names (owner request 2026-12-25)
- Every action and figure lives in one place. Removed: shortcut buttons repeating the tabs, second dungeon and undiscovered lists, point-name index under the map (Zoznam covers it), marker numbers, repeated counters, second backup panel, repeated version lines. Alternatives slower than 2x + 10 min are not offered.
- Extended by owner request (2027-01-01): three tabs (planner merged into Mapa), zone levels on map labels, in the list and as "Oblasti pre level N" on Prehľad, one location used everywhere ("Som tu, objavené", "Som v cieli"), Level +1, offline status shown only when something fails.
- Map plot is 3:4 and uses a new window so both continents keep real proportions; coastlines are our own simplified drawing. Private maps stay stored in the 1.12.5 window and are converted on display.
- Zone ranges: 60.tools beta client table; Shen'dralas and Mount Hyjal from community guides. Moonglade has no range.
- One name per point on every screen (map labels now use the flight point name, zone in the detail). Checked against classicwowforever.com flight list and the Wowhead dungeon overview: City of Dalaran moved to Alterac Mountains, The Deadmines, Stormwind in Elwynn Forest, Stormwind Harbor. Abbreviations (SW, IF, RFK, BFD...) remain searchable. Slovak term is "letecký bod".

### 1.13.1 — zone names on the map (owner request 2027-01-01)
- Switch above the map: flight points or zone names with levels (43 zones, approximate centres). Zones without a flight point are included. Tapping a zone opens its flight point. The choice is a local display setting, not part of the backup.
- A pinch that ends below 120 % returns to the whole map; it cropped labels on the owner's iPhone.

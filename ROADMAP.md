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

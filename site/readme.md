# WEB-001 · Hugo foundation

DEV candidate only. This implements the approved AnthroWorks homepage direction in a separate Hugo source directory. CommonWorks remains the governance and registry owner; AnthroWorks is the proposed publishing label. This is not a project rename or an approved release.

Run from the repository root with Python 3.11+ and Hugo installed:

    python3 -I tools/hugo_preview.py /tmp/commonworks-hugo-preview

Choose a new output directory. Serve the output under a repository prefix to test relative navigation. The preview builds twice and checks the exact allowlist, unchanged interactive registry demo, server-rendered full registry, anchors, CSP and dormant HFIL status. Only the curated presentation descriptions are local; identity, repository and snapshot status derive from manifest.toml. No portfolio priorities or decisions have changed.

The existing Pages deployment workflow, legacy home and release gate are deliberately untouched. This candidate introduces an additional CSS asset and a static registry route; before adoption, explicitly review the new public allowlist, extend the existing browser and archive validation, verify Mytho alignment and pinned Hugo tooling, and obtain separate release approval. The home and registry must remain readable in Lynx without scripts or CSS. The legacy interactive demo explicitly requires JavaScript; the text registry provides equivalent access to project records. Preview CI runs actual Lynx dumps. No live deployment is authorised.

## WEB-002 · Mytho and browser acceptance

The local CSS parameter adapter follows Mytho DEV commit [ad646190](https://github.com/jonesydotexe/mythosoftware/tree/ad646190b948c0ea04d8f4891adcab87a97ee91d), specifically src/core/parameters.css for the light/dark palette, typography and spacing, src/style.css for the green pair, and src/components/controls.css for focus and target conventions. AnthroWorks retains its approved asymmetric layout; the accent is decorative, not a domain assignment. The adapter is a manually pinned set of parameter values rather than a runtime import or wholesale stylesheet copy. Mytho's README notes unresolved reuse terms: review licensing before production adoption. No Mytho upstream files change.

Browser acceptance serves the candidate at /commonworks/ and checks Chromium, Firefox and WebKit across 320, 390, 768 and 1440 px in light and dark, with JavaScript disabled. Verify navigation, keyboard access, selected text contrast (4.5:1 threshold), horizontal fit, 15 records, stylesheet failure fallback and no request or console errors. PNG evidence for Chromium is attached separately; these are emulated viewports, not physical-device or full WCAG certification. Lynx remains mandatory.

## WEB-003 · Documentation migration

The explicit allowlist renders ten existing governance documents from canonical Markdown, with source path, commit link and SHA-256. Relative navigation is adapted; private context links are replaced with a clear exclusion notice. The research catalogue links to legacy public source records rather than mirroring them. Private context material and unreviewed files do not enter output; no governance or research adoption is implied. The static registry continues to own project membership presentation. The preview verifies every generated page and relative route/fragment. Production allowlist review remains outstanding.

## WEB-004 · Project and application directory

The immutable upstream taxonomy snapshot is a generated-input cache, not a second canonical authority. Its Git blob SHA is verified at build time; all 155 labels and 25 demo routes must match the audited snapshot of AnthroSoftware MAIN d827fb25241e0171ab723ca14320ff0f2a8bb5b7. Refresh only after upstream review. Eight applications have individual documentation; the other seventeen use the canonical command guide. Project docs are linked at verified repository revisions, not copied. Demo routes are verified against upstream routing, the Pages allowlist and successful upstream CI; live HTTP retrieval was unavailable and external demo functionality is not certified by this preview. HFIL remains dormant. The taxonomy reuse terms remain to be reviewed before release. No upstream changes or publication.

## WEB-005 · Release rehearsal

See [release plan](release-plan.md). The preview produces a review-only production-compatible archive with per-file digests. No production workflow is changed or enabled. The direct Hugo and Lynx package versions are pinned from prior hosted evidence, the exact public inventory and byte budgets are checked, and all generated static pages undergo bounded HTML semantics and CSP validation. Review licensing, external URLs and manual device/accessibility acceptance before any adoption.

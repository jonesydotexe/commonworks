# WEB-006 · Final acceptance and MAIN adoption review
Review date: 2026-12-29. Decision: DEV engineering candidate accepted for further owner review; MAIN adoption and publication **not authorised**.

## Review basis

- [Draft PR #5](https://github.com/jonesydotexe/commonworks/pull/5) into DEV, reviewed head `5247e78a7551b2dc69ae328faccb961d2d4596ce`.
- DEV `13bb7dbff36a2f2d00424ff515a4bf220a145ee5`; MAIN `bef1037825e8c1bcf2acac2d1cb760a7b9a11fcb`. PR was open, draft, mergeable, not merged. These are snapshots, not permission to merge.
- [Hugo rehearsal](https://github.com/jonesydotexe/commonworks/actions/runs/52430884635) and [legacy Pages preview](https://github.com/jonesydotexe/commonworks/actions/runs/52430884637) both completed successfully for this head; the release review's tested merge checkout was `34a6cbf684579a3942114dc9303b1a6da31722de`.
- Downloaded release ZIP (artifact 18107421582) and Chromium evidence ZIP (artifact 18106333073); both SHA-256 digests independently matched the artifact metadata. Recomputed inner archive SHA-256 and all 18 member paths, sizes and SHA-256 digests against review.json; exact match. Inner archive digest: `7d8d65319dcf4195edbd518bd2832bcb0c68b3b9d83492782eb7be7d91e3d2a6`. Public bytes 123049 / 524288. Review explicitly states release_authorised=false.
- Artifact retention is short (expiry 2027-01-01). The digest and this record are not a substitute for preserving an approved release artifact.
- Evidence above refers to the reviewed WEB-005 build, not subsequent commits. This review document is repository-only and is excluded from the 18-file generated public directory. Any later revision needs fresh CI and independently reviewed release evidence.

## Acceptance matrix

| Criterion | Result | Evidence / limitation |
| --- | --- | --- |
| Deterministic build and archive | Pass | CI rebuild comparison, allowlist, eight negative archive cases; independent digest comparison |
| Local performance and size | Pass (provisional budget) | 123049 public bytes; prior hosted local homepage median 24.6 ms, p95 61.5 ms, 24 samples; not Internet latency |
| Lynx, script-free static content | Pass (automated) | Actual Lynx hosted dumps; home, registry, docs, projects, research and applications; legacy interactive demo remains explicitly JS-dependent |
| Modern layout and keyboard | Pass (bounded automated tests) | Chromium, Firefox, WebKit x four widths x two colour schemes; JS off; selected contrast/focus, links, no horizontal overflow |
| Visual review | Pass (sampled screenshot inspection) | Inspected 12 Chromium screenshots of home, registry and application directory at 390 and 1440 px, light/dark; no apparent overlap in captured areas; directory/registry only first viewport, no manual full-page keyboard/AT or physical-device sign-off |
| Canonical architecture | Pass (pinned snapshot) | 5 domains, 25 apps, 125 operations; canonical upstream source d827fb25241e0171ab723ca14320ff0f2a8bb5b7; does not certify current upstream state |
| Documentation and scope | Pass (technical) | Canonical 10-document allowlist, source links/digests, private-context exclusion, dormant HFIL, legacy demo preserved |
| External demos | Partial (live smoke) | 25 application links source-verified by WEB-004. Actual browser observed GitHub Pages URLs for /demos/, /demos/#assess, /apps/think/, /dashboard/, /mytho/site/ redirect to corresponding HTTPS anthro.software routes. Launcher lists 25 applications; Assess selected by fragment, Python ready and synthetic result “Too late” (20 min walk, 15 min available). Think interface, dashboard (simulated data) and Mytho page rendered. Other fragment-specific functionality and external project/source links not independently exercised in this review. Live revision not inferred. |
| Publication policy and rights | Pending owner | Mytho DEV adapter and upstream taxonomy reuse terms unresolved; no release permission |
| Production migration and rollback | Pending owner | Existing REL-001 untouched; previous approved deployment archive not preserved/verified in this review; migration proposal in release-plan.md |

## Public inventory for approval

The exact reviewed 18-file inventory (root-relative paths):

```
applications/index.html
assets/site.css
demo/index.html
docs/business-model/index.html
docs/changelog/index.html
docs/constitution/index.html
docs/decisions/index.html
docs/economic-constitution/index.html
docs/glossary/index.html
docs/index.html
docs/legal-structure/index.html
docs/overview/index.html
docs/roadmap/index.html
docs/rulebook/index.html
index.html
projects/index.html
registry/index.html
research/index.html
```

## Owner acceptance and release sequence

- [ ] Confirm AnthroWorks as publishing label, rather than a governance rename.
- [ ] Sign off on the exact public inventory and document exclusions; confirm Mytho and taxonomy reuse rights.
- [ ] Complete manual keyboard/focus, assistive technology and real-device visual checks, including all static routes; smoke all 25 external demo fragments and remaining external links; record devices/browser versions, issues and results.
- [ ] Preserve verified last-good production artifact and route inventory, or explicitly approve a fallback if none exists.
- [ ] Explicitly authorise a separate DEV production migration change. Retain protected-main, required contexts, Pages settings and explicit publication gate as specified in release-plan.md.
- [ ] Review and explicitly approve DEV integration and any MAIN adoption separately. Repeat current-head CI; never publish a PR archive.
- [ ] Only after a protected MAIN dry run with publication disabled and evidence review, obtain distinct release authorisation for the exact revision/digest.

No automated accessibility certification, physical-device sign-off, release-rights determination, MAIN adoption, workflow migration, settings change or deployment is implied by successful engineering checks. No branch protection bypass.

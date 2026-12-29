# WEB-005 · Production migration proposal (not adopted)

## Rehearsal

The Hugo preview workflow builds, tests, then packages the exact verified directory as a deterministic regular-file USTAR archive. It independently rebuilds and compares every public byte, enforces the exact 18-file allowlist and explicit provisional byte budgets (512 KiB total, 128 KiB per HTML page, 32 KiB CSS), validates strict CSP, semantic HTML landmarks and named navigation, and rejects eight invalid-archive cases. The separate review JSON lists the checked-out commit, archive digest, paths and file digests. It explicitly records release_authorised=false. No deployment permissions, Pages environment, production artifact name or deploy step are granted.

Hugo and Lynx package versions are pinned to the versions observed in WEB-004 Ubuntu 24.04 CI. Browser wheels retain hash locks. Ubuntu runner image, transitive packages and package availability are not fully hermetic; updates require review. Browser measurements are local hosted-runner measurements, not production network performance. Automated accessibility tests are bounded, not WCAG certification.

## Existing production gate

REL-001 remains operationally unchanged: demo-preview.yml checks protected main, main HEAD equality, required status contexts (browser, registry-integrity, release-preflight), workflow Pages, HTTPS, expected hostname, no custom domain, and an explicit workflow_dispatch with publish=true. It rechecks protection and Pages immediately before deploy-pages. Its legacy archive contains only index.html and demo/index.html. A passing Hugo PR cannot change the live site or satisfy actual publication approval.

## Adoption gates (separate approval required)

1. Review the exact candidate, the 18-file public inventory, generated document scope, all external links, Mytho/taxonomy reuse terms, and current Pages include/exclude policy. Do not silently change protected-main contexts.
2. Obtain real-device and manual visual/keyboard review, confirm live external demo routes, preserve prior approved archive and route inventory. If no last good deployment exists, prepare an owner-approved maintenance fallback.
3. On a separately reviewed change, adapt the existing production workflow, keeping the protected-main/ref/HEAD recheck, required contexts, explicit publish flag, environment and deployment concurrency. Add Hugo checks to the required decision as an additional condition. Make its package job run the exact same build, tests and archive verification on protected MAIN; never promote a PR artifact. Use the existing deploy-pages artifact format containing only artifact.tar. Verify workflow policy and dry-run negative cases, and confirm owner/environment protection.
4. First dispatch protected MAIN with Publish off. Retain exact artifact digest and review evidence. Only following explicit authorisation for that revision may a second dispatch publish; recheck the exact digest and main SHA. Verify both old routes and all new routes, HTTPS, text browsing, interactions and console errors from the live site.
5. If any check fails or a digest changes, stop. Restore the last known good public inventory through reviewed DEV to MAIN, then repeat the dry run and obtain separate release permission. Do not bypass branch protections.

This proposal makes no production workflow, repository settings, deployment or governance change.

## WEB-007 superseding preparation

See [protected migration preparation](web-007.md) and [adoption gates](adoption-gates.json). The protected workflow migration is now proposed on the draft DEV branch only; the historical WEB-005 description above remains the basis of the design. The existing workflow on MAIN remains unchanged.

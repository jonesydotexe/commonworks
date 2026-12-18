# Ecosystem audit: ICM reference and DEV integration

17 December 2026. Historical observations, not a second registry.
Scope: all accessible repositories' recursive DEV trees (or MAIN for
legacy), targeted canonical files and relevant module implementations.
No evidence of an independent HFIL repository; CELS contains its actual
dormant FORK/STAR specification.

| Repository | DEV or source commit | Tracked files | Checked authority / evidence |
| --- | --- | ---: | --- |
| anthrosoftware | 39a4d24dcd118380d418c0d052acf8cb2215af6f | 170 | README, architecture, taxonomy, CLI, plan, verify, command, store, recall, Mytho import, tests |
| commonworks | 03fe50e2b627663e24cfe351b7c3fafdd1d51624 | 12 | All files, including rulebook, registry, decisions and proposed constitutions |
| cels | 5d1548a48522439d65845000378def2410238a08 | 31 | Manifest, method, implementation, portfolio, HFIL, validation and registry audit |
| rose | c125f2f33ec4519ba4d4087386fdec1241313321 | 2 | README and licence inventory; no executable vocabulary/engine |
| mythosoftware | ad646190b948c0ea04d8f4891adcab87a97ee91d | 21 | README and DEV tree; optional imported presentation retains source history |
| nlhe-poker | 86e046010ba65a20ba0bbeea63bbfd27d695751d | 84 | README, governance, journal, recovery; product-specific state, not generic orchestration |
| coldstack (MAIN) | 97d06430b12c47a64a3cb60fad820a2722bbbeef | 6 | Historical README and rulebook; not current authority |

The CommonWorks registry contains historical commit snapshots that differ from
these observed heads. Update only verified snapshot fields; never overwrite
project decisions or use an old snapshot as proof of current functionality.
The separate Mytho source commit is the import provenance, not a runtime dependency.

## Integration map

- CommonWorks: existing rulebook and decisions own authority; manifest owns
  project relationships; roadmap proposes work. The new route catalog adds
  paths only, not duplicate identity, priority, or dependency data.
- AnthroSoftware: reuse taxonomy, plan, verify and CLI contracts; operational
  state in a local DEV adapter. No 26th app; no changes to the 125 operations.
- MythoSoftware: render read-only status if needed; no authority or headless
  runtime dependency.
- CELS: use manifest and existing activity/assessment schemas; an educational
  sequence can reference activity IDs and existing validator. Private evidence
  stays private; no change to progression or priority.
- ROSE: future vocabulary may be a pinned versioned input; missing data is a
  blocker for that task. No production dependency is introduced.
- HFIL: read CELS research/hfil.toml, remain dormant, preserve FORK/STAR.
  No experiment on participants is authorised.
- Commercial: keep independent products and receipts in their own systems.
  Product-specific recovery and journals do not imply shared execution authority.
  Commercial operations involving client records require private scope.

## Gaps and boundaries

No mandatory cross-project runtime edge is verified by the registry. Portfolio,
component_of, fork_of, optional_inputs and proposed_inputs are distinct typed
relationships; none becomes a runtime dependency implicitly. A concrete
dependency requires an explicit canonical declaration and a pinned source.
The structural resolver verifies all referenced IDs, task routes and declared
runtime dependency acyclicity. It optionally checks paths in authorised local
checkouts; this does not prove remote reachability or the correctness of their contents.
No legal, pricing, licencing, portfolio, project activation or consolidation decision
is made by this experiment. Private governance must not be copied into public
AnthroSoftware history. Remote MAIN protection is not established by this adapter.

The ICM reference entry records upstream repository, exact commit and paper.
AnthroSoftware context/audit.md evaluates the 25 upstream blobs and preprint.
No upstream licence is imported into CommonWorks and no upstream code is copied.

## Validation record

- Python 3.12.16 standard library; six registry fixture tests passed (dependency
  order, cycle, unknown mandatory and optional references, path escape, wrong owner).
- Seven routes (22 exact paths) resolved against selectively reconstructed
  local source snapshots. All 17 external route blobs were fetched at the pinned
  revisions above or verified against the integration tree and their Git object hashes matched; local CommonWorks routes
  were checked in the edited DEV snapshot. This is path evidence, not a complete
  clone or proof of remote access by every agent.
- A deliberately unavailable ROSE checkout returned nonzero with the missing route.
- The AnthroSoftware pilot's results are stored at DEV commit
  a5a1bafee87f3ef56652ddc22e1911e8441bba64; independent cold agents could also read this private
  registry through their authorised connector without copying its contents.
- No edits to the CELS, ROSE, MythoSoftware, NLHE or ColdStack repositories.

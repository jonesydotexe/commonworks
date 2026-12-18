# CommonWorks

**DEV · Governance and project registry · Awaiting approval** · [CommonWorks registry](manifest.toml)

## Getting started

Start with the [registry](manifest.toml) for project IDs, priorities and audited repository revisions. Snapshot commits stay fixed until the next audit.

See the [proposed business model](business-model.md) for funding options and a pilot test.

## Verification

With Python 3.11 or later, run the following from the repository root to parse the registry and list its project IDs.

```sh
python3 -c 'import tomllib; print(*sorted(tomllib.load(open("manifest.toml", "rb"))["projects"]))'
```

Keep changes on `dev`. Merging into `main` requires explicit approval.

CommonWorks brings independent research, education, engineering and commercial development together in the public interest. Its aim is to make methods understandable and reusable while earning income from practical implementation.

## How the work fits together

CELS organises learning around practical projects. ROSE investigates language and supplies candidate vocabulary for software experiments. anthro.software develops small, independently usable tools. mytho.software covers interface design and visual conventions. A shared purpose does not establish a runtime dependency.

HFIL explores independent living as a separate research direction. Its pilot remains dormant. The commercial strand includes nlhe.poker. A paid application, support or hosting could fund development. No pricing model is approved here.

## Using this directory

Start with the [rulebook](rulebook.md) for authority and the [glossary](glossary.md) for terminology. Look up identifiers, priorities and relationships in the [manifest](manifest.toml). Follow the [roadmap](roadmap.md) for proposed work. Record approvals in [decisions](decisions.md) and dated outcomes in the [changelog](changelog.md).

## Experimental context discovery

See the [DEV context catalog](context/context.md) and strategic reference entry in the manifest.

## Evidence and provenance

The workspace began empty. Current CommonWorks instructions govern this draft. The 16 December 2026 operations discussion supplies the restored CELS table through retrieved conversation summaries. The HFIL fork instruction takes precedence over the earlier inverted table. Conversation retrieval was selective. No complete transcript archive was available.

The [ColdStack homepage](https://coldstack.github.io/) lists the Rulebook, a prompt course and a strategy paper. The [index source](https://github.com/coldstack/coldstack.github.io/blob/main/index.html) has Git blob `9c910230f867590cfc9fa814df3535d527c6f3c0`. The [course](https://github.com/coldstack/coldstack.github.io/blob/main/prompt-engineering.html) and [paper](https://github.com/coldstack/coldstack.github.io/blob/main/universal_whitepaper.html) are historical publications. Their registry identifiers are local catalogue entries. Neither has an established CommonWorks mandate. See the rulebook for the source comparison.

The [anthrosoftware README](https://github.com/jonesydotexe/anthrosoftware/blob/main/README.md) confirms the repository name and strapline only. Library searches identified think-release.zip, rose-engine.zip and nlhe-rc4-ci-foundation.zip. Their contents and build results remain unverified. The header and first entry of rose-reconciled-candidate.json were readable. No software release is certified by this directory.

## Licence

CommonWorks dedicates its original material in this repository to the public domain under [CC0 1.0](LICENSE). The archived ColdStack text retains its original terms. Separate repositories make their own licensing decisions.

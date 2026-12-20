# Development roadmap

**DEV proposals** · Use [registry priorities](manifest.toml) to choose work within each stage. Rows do not assign new priorities or deadlines.

## 1. Establish reproducible inputs

| Project | Required input | Completion test |
| --- | --- | --- |
| `rose` | Teaching sequence and audit candidate | Compare rank, stage and original stage by stable ID. Report missing IDs and collisions before selecting a vocabulary. |
| `domestic-energy-laboratory` | Anonymised meter readings with units and dates | Recalculate consumption from two readings and flag a missing interval or reset. |
| `errorbook` | A sample skill, error and dated attempts | Replay a failed recall and a successful review. Verify next-day reset and no duplicate subject in one day. |
| `anthro.software` | Fixed test vocabulary | Run complete against that list alone. Check identical output on repeated input and an empty result for an absent match. Then test think and tools independently. |

## 2. Extend the CELS exercises

| Project | Proposed evidence of completion |
| --- | --- |
| `navigation-conditioning` | Compare a planned walking route with a recorded distance and elapsed time using anonymised data. |
| `household-food-management` | Reconcile opening stock, purchases, consumption and waste against a closing count. |
| `anatomy-physiology` | Produce a sourced learning diagram and mark a delayed recall exercise against it. |
| `social-care-mapping` | Check a public service directory against dated provider information and list gaps. |

## 3. Separate product and design reviews

For `mytho.software`, test a labelled interface with colour disabled before recommending shared design conventions. For `nlhe.poker`, recover a build, reproduce a complete hand with a fixed deal and verify chip conservation before defining MVP acceptance criteria. Evaluate paid features separately.

Keep `hfil` dormant. Its proposed six-month pilot at 16 hours per week has no launch approval. Leave the legacy publications archived pending [D06](decisions.md).

## 4. Review the foundation

Repeat the checks in the [changelog](changelog.md), resolve or explicitly defer open decisions and present a revision for approval. No automatic merge follows a passing test.

## Separate ICM experiment (DEV)

Use the [context catalog](context/context.md) and AnthroSoftware's DEV
context roadmap for the scoped module-audit prototype. Preserve ordinary
project priorities. Review walk and benchmark evidence before MAIN approval.

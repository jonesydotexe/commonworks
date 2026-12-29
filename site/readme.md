# WEB-001 · Hugo foundation

DEV candidate only. This implements the approved AnthroWorks homepage direction in a separate Hugo source directory. CommonWorks remains the governance and registry owner; AnthroWorks is the proposed publishing label. This is not a project rename or an approved release.

Run from the repository root with Python 3.11+ and Hugo installed:

    python3 -I tools/hugo_preview.py /tmp/commonworks-hugo-preview

Choose a new output directory. Serve the output under a repository prefix to test relative navigation. The preview builds twice and checks the exact allowlist, unchanged interactive registry demo, anchors, CSP and dormant HFIL status. Only the curated presentation descriptions are local; identity, repository and snapshot status derive from manifest.toml. No portfolio priorities or decisions have changed.

The existing Pages deployment workflow, legacy home and release gate are deliberately untouched. This candidate introduces an additional CSS asset; before adoption, explicitly review the new public allowlist, extend the existing browser and archive validation, verify Mytho alignment and pinned Hugo tooling, and obtain separate release approval. No live deployment is authorised.

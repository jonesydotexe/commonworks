"""Fail-closed release decision. No publication is performed here."""
import json
import os
from pathlib import Path
import re

GATES = ("mytho_reuse", "taxonomy_reuse", "public_inventory",
         "manual_accessibility_devices", "external_links", "rollback_fallback",
         "environment_protection")
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")


def gates_ready(record):
    if not isinstance(record, dict) or set(record) != {"version", "gates"} or record["version"] != 1:
        raise ValueError("Invalid adoption record")
    gates = record["gates"]
    if not isinstance(gates, dict) or set(gates) != set(GATES):
        raise ValueError("Missing or unexpected adoption gate")
    for gate in gates.values():
        if (not isinstance(gate, dict) or set(gate) != {"status", "evidence"}
                or gate["status"] not in ("approved", "pending")
                or not isinstance(gate["evidence"], str) or not gate["evidence"].strip()):
            raise ValueError("Invalid gate evidence")
    return all(gate["status"] == "approved" for gate in gates.values())


def allow(*, event, ref, protected, browser, preflight, hugo, eligible,
          publish, ready, revision, archive, expected_revision, expected_archive, sha):
    return (
        (event, ref, protected, browser, preflight, hugo, eligible, publish, ready)
        == ("workflow_dispatch", "refs/heads/main", "true", "success", "success",
            "success", "true", "true", True)
        and HEX40.fullmatch(sha) is not None
        and HEX64.fullmatch(archive) is not None
        and revision == expected_revision == sha
        and archive == expected_archive
    )


def tests():
    sha, digest = "a" * 40, "b" * 64
    good = dict(event="workflow_dispatch", ref="refs/heads/main", protected="true",
                browser="success", preflight="success", hugo="success", eligible="true",
                publish="true", ready=True, revision=sha, archive=digest,
                expected_revision=sha, expected_archive=digest, sha=sha)
    assert allow(**good)
    changes = [
        {"event": "pull_request"}, {"event": "push"}, {"ref": "refs/heads/dev"},
        {"protected": "false"}, {"eligible": "false"}, {"publish": "false"}, {"ready": False},
        {"expected_revision": ""}, {"expected_revision": "c" * 40},
        {"expected_archive": ""}, {"expected_archive": "d" * 64},
        {"revision": "c" * 40}, {"sha": "c" * 40},
        {"archive": "x", "expected_archive": "x"},
        {"sha": "x", "revision": "x", "expected_revision": "x"},
    ]
    changes += [{key: value} for key in ("browser", "preflight", "hugo")
                for value in ("failure", "skipped", "cancelled", "")]
    for change in changes:
        assert not allow(**(good | change)), change
    approved = {"version": 1, "gates": {key: {"status": "approved", "evidence": "test-only"} for key in GATES}}
    assert gates_ready(approved)
    for key in GATES:
        pending = json.loads(json.dumps(approved))
        pending["gates"][key]["status"] = "pending"
        assert not gates_ready(pending), key
    for bad in ({}, {"version": 1, "gates": {}},
                {"version": 1, "gates": {**approved["gates"], "external_links": {"status": "approved", "evidence": ""}}}):
        try:
            gates_ready(bad)
        except ValueError:
            continue
        raise AssertionError("Malformed gates accepted")
    print(f"{len(changes)} negative release decisions, seven pending gates and three malformed records rejected")


def main():
    tests()
    env = os.environ
    record = json.loads((Path(__file__).resolve().parents[1] / "site/adoption-gates.json").read_text())
    ready = gates_ready(record)
    values = {k.lower(): env.get(k, "") for k in
              ("EVENT", "REF", "PROTECTED", "BROWSER", "PREFLIGHT", "HUGO", "ELIGIBLE",
               "PUBLISH", "REVISION", "ARCHIVE", "EXPECTED_REVISION", "EXPECTED_ARCHIVE", "SHA")}
    ok = allow(**values, ready=ready)
    print("Adoption gates ready:", ready, "Publish allowed:", ok)
    with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print("allow=" + str(ok).lower(), file=out)
    if any(values[key] != "success" for key in ("browser", "preflight", "hugo")):
        raise SystemExit("Validation failed")
    if values["revision"] != values["sha"] or not HEX64.fullmatch(values["archive"]):
        raise SystemExit("Missing or mismatched current-run Hugo evidence")
    if values["event"] == "workflow_dispatch" and values["eligible"] != "true":
        raise SystemExit("Dispatch not eligible")
    if values["publish"] == "true" and not ok:
        raise SystemExit("Requested publication denied")


if __name__ == "__main__":
    main()

"""Reconstruct the known legacy deployment's public bytes; never deploy.

Original Actions artifact 17347795507 is unavailable. Normalised tar metadata
intentionally differs from the original (which used filesystem metadata).
"""
from hashlib import sha256
import argparse
import io
from pathlib import Path
import subprocess
import tarfile

REVISION = "bef1037825e8c1bcf2acac2d1cb760a7b9a11fcb"
EXPECTED = {
    "index.html": "e52ef5686a2b3017f4920415f307d1a6efb5ce242001a9381106f1530b4871d6",
    "demo/index.html": "84d37828e12821e4cbdf5ef3e6cf23f26b60017f4d2ae495021d5b7f6a4397e5",
}


def retrieve():
    return {name: subprocess.check_output(["git", "show", REVISION + ":" + name])
            for name in EXPECTED}


def archive(data):
    if set(data) != set(EXPECTED) or any(sha256(data[k]).hexdigest() != v for k, v in EXPECTED.items()):
        raise ValueError("Legacy source does not match deployed public file hashes")
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name in (".", "./demo"):
            entry = tarfile.TarInfo(name)
            entry.type = tarfile.DIRTYPE
            entry.mode = 0o755
            tar.addfile(entry)
        for name in EXPECTED:
            entry = tarfile.TarInfo("./" + name)
            entry.mode = 0o644
            entry.size = len(data[name])
            tar.addfile(entry, io.BytesIO(data[name]))
    result = out.getvalue()
    with tarfile.open(fileobj=io.BytesIO(result), mode="r:") as tar:
        members = tar.getmembers()
        assert [m.name for m in members] == [".", "./demo", "./index.html", "./demo/index.html"]
        assert all(m.isdir() for m in members[:2])
        for member in members[2:]:
            assert member.isfile() and tar.extractfile(member).read() == data[member.name[2:]]
    return result


def run(output):
    data = retrieve()
    value = archive(data)
    assert value == archive(data)
    assert sha256(value).hexdigest() == "da9791f960fc03cd68891140b29b7a1406fc81813c8aec8b5bec9f73af86713d"
    for bad in ({**data, "unexpected": b""}, {**data, "index.html": b"bad"},
                {"index.html": data["index.html"]}):
        try:
            archive(bad)
        except ValueError:
            continue
        raise AssertionError("Bad fallback accepted")
    with output.open("xb") as f:
        f.write(value)
    print("Reconstructed fallback archive sha256:", sha256(value).hexdigest())
    print("Verified both deployed file hashes and three negative cases. Not a deployment.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)

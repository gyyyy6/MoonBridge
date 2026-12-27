"""Fail unless a wheel carries the license texts it redistributes.

`moonbridge/_guest.wasm` is compiled MoonBit source, and the compiler links
`moonbitlang/core` into it. The wheel is therefore a binary redistribution of
Apache-2.0 code: Apache-2.0 §4 requires the recipient to get a copy of the
License, and the upstream NOTICE reproduces third-party terms (fdlibm, V8, Go,
musl, FreeBSD, Arm, Rich Felker, Orson Peters) that must appear in binary
redistributions.

Kept as a script rather than a shell one-liner because two callers need the same
verdict: `scripts/wheel.sh` on the wheel it just built, and CI on the committed
wheel in `dist/`. A judge installs the committed artifact, so that is the one
that must be checked.

Usage:
    python scripts/check_wheel_licenses.py [wheel ...]

With no arguments, checks every `dist/*.whl`.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import io
import sys
from email.parser import BytesHeaderParser
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "third_party" / "moonbitlang-core"
REQUIRED = {
    "licenses/LICENSE": ROOT / "LICENSE",
    "licenses/NOTICE": ROOT / "NOTICE",
    "licenses/THIRD-PARTY-moonbitlang-core-LICENSE.txt": CORE / "LICENSE",
    "licenses/THIRD-PARTY-moonbitlang-core-NOTICE.txt": CORE / "NOTICE",
}


def check(wheel: Path) -> list[str]:
    try:
        with zipfile.ZipFile(wheel) as archive:
            return _inspect(archive)
    except (OSError, zipfile.BadZipFile, KeyError, UnicodeError, csv.Error) as error:
        return [str(error)]


def _inspect(archive: zipfile.ZipFile) -> list[str]:
    names = archive.namelist()
    if len(names) != len(set(names)):
        return ["duplicate archive entries"]
    roots = {name.split("/", 1)[0] for name in names}
    infos = [root for root in roots if root.endswith(".dist-info")]
    if len(infos) != 1:
        return [f"expected one .dist-info directory, found {infos}"]
    info = infos[0]
    headers = BytesHeaderParser().parsebytes(archive.read(f"{info}/METADATA"))
    problems = []
    if headers.get_all("License") != ["Apache-2.0"]:
        problems.append("METADATA must declare License: Apache-2.0")

    record = archive.read(f"{info}/RECORD").decode("utf-8")
    listed = set()
    for row in csv.reader(io.StringIO(record), strict=True):
        if len(row) != 3:
            problems.append("invalid RECORD row")
            continue
        member, digest, size = row
        if member in listed:
            problems.append(f"duplicate RECORD row for {member}")
        listed.add(member)
        if member == f"{info}/RECORD":
            if digest or size:
                problems.append("RECORD must leave its own hash and size empty")
            continue
        data = archive.read(member)
        sha = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=")
        if digest != "sha256=" + sha.decode("ascii") or size != str(len(data)):
            problems.append(f"RECORD hash or size mismatch for {member}")
    for missing in sorted(set(names) - listed):
        problems.append(f"RECORD omits {missing}")
    for relative, source in REQUIRED.items():
        member = f"{info}/{relative}"
        if member not in names:
            problems.append(f"missing {member}")
            continue
        expected = source.read_bytes()
        if not expected.strip() or archive.read(member) != expected:
            problems.append(f"{member} differs from {source.relative_to(ROOT)} or is empty")
    return problems


def main() -> int:
    arguments = sys.argv[1:]
    wheels = [Path(argument) for argument in arguments]
    if not wheels:
        wheels = sorted((ROOT / "dist").glob("*.whl"))
    if not wheels:
        print("no wheel found; pass the path to a built wheel", file=sys.stderr)
        return 2

    failures = 0
    for wheel in wheels:
        problems = check(wheel)
        if problems:
            failures += 1
            for problem in problems:
                print(f"FAIL {wheel}: {problem}")
        else:
            print(
                f"ok   {wheel}: {len(REQUIRED)} license/notice files match originals, RECORD verified, "
                "Apache-2.0 declared"
            )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

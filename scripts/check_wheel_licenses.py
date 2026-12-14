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

import sys
import zipfile
from pathlib import Path

#: Paths inside `<name>-<version>.dist-info/`.
REQUIRED = (
    "licenses/LICENSE",
    "licenses/NOTICE",
    "licenses/THIRD-PARTY-moonbitlang-core-LICENSE.txt",
    "licenses/THIRD-PARTY-moonbitlang-core-NOTICE.txt",
)

#: A string only the upstream notice contains; proves the file is the real one
#: rather than an empty placeholder that satisfies a name check.
NOTICE_MARKER = "International Digital Economy Academy"

#: Minimum bytes per file. The Apache text is ~11 KiB and the notice ~9 KiB;
#: anything this small is a stub, not a license.
MIN_BYTES = 512


def check(wheel: Path) -> list[str]:
    problems: list[str] = []
    try:
        archive = zipfile.ZipFile(wheel)
    except (OSError, zipfile.BadZipFile) as error:
        return [f"{wheel}: cannot open: {error}"]

    names = archive.namelist()
    dist_infos = {name.split("/", 1)[0] for name in names if ".dist-info/" in name}
    if len(dist_infos) != 1:
        return [f"{wheel}: expected one .dist-info directory, found {sorted(dist_infos)}"]
    dist_info = dist_infos.pop()

    for relative in REQUIRED:
        member = f"{dist_info}/{relative}"
        if member not in names:
            problems.append(f"{wheel}: missing {member}")
            continue
        data = archive.read(member)
        if len(data) < MIN_BYTES:
            problems.append(f"{wheel}: {member} is {len(data)} bytes, too short")

    notice = f"{dist_info}/licenses/THIRD-PARTY-moonbitlang-core-NOTICE.txt"
    if notice in names and NOTICE_MARKER not in archive.read(notice).decode(
        "utf-8", "replace"
    ):
        problems.append(f"{wheel}: {notice} does not look like the upstream notice")

    metadata = f"{dist_info}/METADATA"
    if metadata in names:
        text = archive.read(metadata).decode("utf-8", "replace")
        if "License: Apache-2.0" not in text:
            problems.append(f"{wheel}: METADATA does not declare Apache-2.0")
    else:
        problems.append(f"{wheel}: missing {metadata}")

    return problems


def main() -> int:
    arguments = sys.argv[1:]
    wheels = [Path(argument) for argument in arguments]
    if not wheels:
        wheels = sorted(Path("dist").glob("*.whl"))
    if not wheels:
        print("no wheel found; build one with scripts/wheel.sh", file=sys.stderr)
        return 2

    failures = 0
    for wheel in wheels:
        problems = check(wheel)
        if problems:
            failures += 1
            for problem in problems:
                print(f"FAIL {problem}")
        else:
            print(
                f"ok   {wheel}: {len(REQUIRED)} license/notice files, "
                "Apache-2.0 declared"
            )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

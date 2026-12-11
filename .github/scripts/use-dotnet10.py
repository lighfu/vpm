#!/usr/bin/env python3
"""Make the pinned listing builder build and run on .NET 10.

The pinned build.sh runs net8.0 only when an SDK line starts with "8" and
otherwise falls back to net6.0. Both runtimes are out of support, so target
and run net10.0 instead. Each edit must match exactly once.
"""

import argparse
import sys
from pathlib import Path

EDITS = {
    "PackageBuilder/PackageBuilder.csproj": [(
        b"<TargetFrameworks>net6.0;net8.0</TargetFrameworks>",
        b"<TargetFrameworks>net10.0</TargetFrameworks>",
    )],
    "build.sh": [(
        b'FRAMEWORK="net6.0"\nif dotnet --list-sdks | grep ^8 > /dev/null; then\n  FRAMEWORK="net8.0"\nfi',
        b'FRAMEWORK="net10.0"',
    )],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Path to the pinned package-list-action checkout")
    root = parser.parse_args().root
    staged = {}
    for relative, edits in EDITS.items():
        path = root / relative
        content = path.read_bytes()
        newline = b"\r\n" if b"\r\n" in content else b"\n"
        for before, after in edits:
            before = before.replace(b"\n", newline)
            after = after.replace(b"\n", newline)
            count = content.count(before)
            if count != 1:
                raise ValueError(f"Expected exactly one match in {relative}; found {count}. Nothing was changed.")
            content = content.replace(before, after, 1)
        staged[path] = content
    for path, content in staged.items():
        path.write_bytes(content)
    print("Builder now targets and runs net10.0.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)

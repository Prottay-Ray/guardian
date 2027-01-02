"""Checks that the files that several repositories have are the same in all of them.

Reads the sources from the folders in GUARDIAN_SERVER_SOURCE, GUARDIAN_CONSOLE_SOURCE and GUARDIAN_JAVA_SDK_SOURCE.
"""

import json
import os
import re
import sys
from pathlib import Path

# Files in the tests of guardian-server that the SDK has to have as well, under the same name.
SHARED_WITH_SDK = (
    "delivery-examples.json",
    "expression-examples.json",
    "flow-check-examples.json",
    "flow-examples.json",
    "flow-file-example.json",
    "hmac-vectors.json",
    "path-examples.json",
)
FLOW_FILE = Path(__file__).resolve().parent.parent / "docs/reference/flow-file.md"
JSON_BLOCK = re.compile(r"^```json\n(.*?)^```", re.MULTILINE | re.DOTALL)


def source(name: str) -> Path:
    folder = Path(os.environ.get(name, ""))
    if not os.environ.get(name) or not folder.is_dir():
        sys.exit(f"{name} has to name the folder with the sources")
    return folder


def parsed(block: str) -> object:
    """The content of an example, or None when a document shows only a piece of a file."""
    try:
        return json.loads(block)
    except json.JSONDecodeError:
        return None


def problems() -> list[str]:
    server, sdk = source("GUARDIAN_SERVER_SOURCE"), source("GUARDIAN_JAVA_SDK_SOURCE")
    examples = server / "src/test/resources"
    found = []
    for name in SHARED_WITH_SDK:
        copies = list(sdk.glob(f"*/src/test/resources/**/{name}"))
        if not copies:
            found.append(f"guardian-java-sdk has no {name}")
        for copy in copies:
            if copy.read_bytes() != (examples / name).read_bytes():
                found.append(f"{name} is not the same in guardian-server and in guardian-java-sdk")
    documented = map(parsed, JSON_BLOCK.findall(FLOW_FILE.read_text("utf-8")))
    if json.loads((examples / "flow-file-example.json").read_text("utf-8")) not in documented:
        found.append("docs/reference/flow-file.md does not show flow-file-example.json of guardian-server")
    script = Path(__file__).with_name("release_notes.py")
    for repository in (server, source("GUARDIAN_CONSOLE_SOURCE"), sdk):
        copy = repository / ".github/release_notes.py"
        if not copy.is_file() or copy.read_bytes() != script.read_bytes():
            found.append(f"{repository.name} does not have the release_notes.py of guardian")
    return found


if __name__ == "__main__":
    found = problems()
    print("\n".join(found) if found else "All shared files are the same")
    sys.exit(1 if found else 0)

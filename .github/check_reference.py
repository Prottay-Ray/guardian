"""Checks that the reference in docs/ names exactly what the code has: settings, defaults, codes and metrics.

Reads the sources from the folders in GUARDIAN_SERVER_SOURCE, GUARDIAN_CONSOLE_SOURCE and GUARDIAN_JAVA_SDK_SOURCE.
"""

import re
import sys
from pathlib import Path

from check_shared_files import source

DOCS = Path(__file__).resolve().parent.parent / "docs"
JAVA_COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)
NAME = re.compile(r"`([^`]+)`")


def rows(*documents: str) -> dict[str, str]:
    """The rows of all tables by each name in their first column. `A`, `B` in one row are two names."""
    found = {}
    for document in documents:
        for line in (DOCS / document).read_text("utf-8").splitlines():
            if line.startswith("|"):
                first = line.split("|")[1]
                found |= {name: line for name in NAME.findall(first)}
    return found


def names(found: dict[str, str]) -> set[str]:
    """Only those in capitals, because some tables explain other things too."""
    return {name for name in found if re.fullmatch(r"[A-Z_0-9]+", name)}


def constants(file: Path) -> set[str]:
    """The names in an enum."""
    body = JAVA_COMMENT.sub("", file.read_text("utf-8")).split("{", 1)[1].split(";", 1)[0]
    return set(re.findall(r"^\s*([A-Z][A-Z_0-9]*)\b", body, re.MULTILINE))


def only(folder: Path, name: str) -> Path:
    files = [file for file in folder.rglob(name) if "build" not in file.relative_to(folder).parts]
    if len(files) != 1:
        sys.exit(f"{folder.name} has {len(files)} files with the name {name}, and not one")
    return files[0]


def properties(file: Path) -> dict[str, str | None]:
    """The properties of the SDK with their defaults, from the records that Spring Boot binds them to."""
    code = JAVA_COMMENT.sub("", file.read_text("utf-8"))
    records = dict(re.findall(r"record (\w+)\((.*?)\)\s*\{", code, re.DOTALL))

    def parts_of(record: str, prefix: str) -> dict[str, str | None]:
        found: dict[str, str | None] = {}
        for part in re.split(r",(?![^<(]*[>)])", records[record]):
            default = re.search(r'@DefaultValue\("([^"]*)"\)', part)
            kind, name = part.split()[-2:]
            path = prefix + re.sub(r"([A-Z])", lambda letter: "-" + letter[1].lower(), name)
            if kind in records:
                found |= parts_of(kind, path + ".")
            else:
                found[path + ".<id>" if "Map<" in part else path] = default and default[1]
        return found

    return parts_of("GuardianProperties", "guardian.")


def metrics(folder: Path) -> set[str]:
    """The metrics in the code, without the endings that Prometheus adds."""
    files = (file.read_text("utf-8") for file in folder.rglob("*.java") if "/src/main/" in file.resolve().as_posix())
    code = "".join(text for text in files if "io.micrometer.core" in text)
    return {name.replace(".", "_") for name in re.findall(r'"(guardian\.[a-z.]+)"', code)}


def compare(what: str, code: set[str], documented: set[str]) -> list[str]:
    return [f"{what}: {name} is missing in the reference" for name in sorted(code - documented)] + [
        f"{what}: {name} is in the reference, but not in the code" for name in sorted(documented - code)
    ]


def problems() -> list[str]:
    server, sdk = source("GUARDIAN_SERVER_SOURCE"), source("GUARDIAN_JAVA_SDK_SOURCE")
    console = source("GUARDIAN_CONSOLE_SOURCE")

    documented = rows("reference/sdk-properties.md")
    in_code = properties(only(sdk, "GuardianProperties.java"))
    found = compare("Properties of the SDK", set(in_code), set(documented))
    for name, default in in_code.items():
        if default and name in documented and default not in documented[name].replace(" ", "").replace("`", ""):
            found.append(f"Properties of the SDK: the default of {name} is {default}")

    settings = (server / "src/main/resources/application.yaml").read_text("utf-8")
    tables = rows("reference/server-settings.md", "operate/email.md", "operate/single-sign-on.md")
    variables = set(re.findall(r"\$\{([A-Z_0-9]+)", settings))
    found += compare("Settings of guardian-server", variables, names(tables))

    image = [console / "Dockerfile", *(console / "docker").glob("*.sh")]
    start = "".join(file.read_text("utf-8") for file in image if file.name != "smoke-test.sh")
    variables = set(re.findall(r"\b(GUARDIAN_[A-Z_]+)(?==|:-)", start))
    found += compare("Settings of guardian-console", variables, set(rows("reference/console-settings.md")))

    enums = server / "src/main/java"
    codes = constants(only(enums, "ErrorCode.java")) | constants(only(enums, "IssueCode.java"))
    codes |= constants(only(sdk, "BlockedReason.java"))
    codes |= set(re.findall(r'"([A-Z_]+)"', only(enums, "PublicationWarningMapper.java").read_text("utf-8")))
    found += compare("Codes", codes, names(rows("reference/error-codes.md")))

    in_tables = {re.sub(r"_(total|seconds)$", "", name) for name in rows("reference/metrics.md")}
    found += compare("Metrics", metrics(server) | metrics(sdk), in_tables)
    return found


if __name__ == "__main__":
    found = problems()
    print("\n".join(found) if found else "The reference names what the code has")
    sys.exit(1 if found else 0)

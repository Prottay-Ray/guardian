"""Checks that every link from one repository of Guardian to a file or heading in another one is right.

Reads the sources from the folders in GUARDIAN_SERVER_SOURCE, GUARDIAN_CONSOLE_SOURCE and GUARDIAN_JAVA_SDK_SOURCE.
Links in code count too, because the console shows some of them.
"""

import re
import sys
from pathlib import Path

from check_links import anchors_of
from check_shared_files import source

LINK = re.compile(
    r"https://github\.com/Prottay-Ray/(guardian(?:-server|-console|-java-sdk)?)"
    r"(?:/(?:blob|tree)/main/([\w./-]*[\w/-]))?(?:#([\w-]+))?(?![\w-])"
)
WITH_LINKS = {".html", ".java", ".json", ".kt", ".kts", ".md", ".properties", ".ts", ".tsx", ".yaml", ".yml"}
NOT_OURS = {".git", ".gradle", "build", "dist", "node_modules", "playwright-report", "test-results"}


def files_of(repository: Path) -> list[Path]:
    found = []
    for folder, folders, names in repository.walk():
        folders[:] = [name for name in folders if name not in NOT_OURS]
        found += [folder / name for name in names if Path(name).suffix in WITH_LINKS]
    return sorted(found)


def main() -> int:
    repositories = {
        "guardian": Path(__file__).resolve().parent.parent,
        "guardian-server": source("GUARDIAN_SERVER_SOURCE"),
        "guardian-console": source("GUARDIAN_CONSOLE_SOURCE"),
        "guardian-java-sdk": source("GUARDIAN_JAVA_SDK_SOURCE"),
    }
    problems = []
    checked = 0
    for name, repository in repositories.items():
        for file in files_of(repository):
            for link in LINK.finditer(file.read_text(encoding="utf-8")):
                checked += 1
                target = repositories[link[1]] / (link[2] or "README.md")
                if not target.exists():
                    problems.append(f"{name}/{file.relative_to(repository)}: {link[0]} leads nowhere")
                elif link[3] and link[3] not in anchors_of(target):
                    problems.append(f"{name}/{file.relative_to(repository)}: {link[0]} names a heading that does not exist")
    print("\n".join(problems) or f"All {checked} links between the repositories lead somewhere")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

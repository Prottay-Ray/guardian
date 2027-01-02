"""Imports every flow file of docs/recipes into Guardian and validates it, as somebody who copies it would.

Runs in the container of setup.py, and saves no flow.
"""

import re
import sys
from pathlib import Path

from setup import Guardian

FLOW_FILE = re.compile(r'^```json\n(\{\n  "formatVersion".*?)^```', re.MULTILINE | re.DOTALL)
SERVICE = re.compile(r'"service": "([^"]+)"')


def main():
    guardian = Guardian()
    guardian.sign_in()
    project = next(it for it in guardian.get("/projects")["items"] if it["name"] == "Booking example")
    service_id = guardian.get("/services")["items"][0]["id"]
    checked, problems = 0, []
    for recipe in sorted(Path("/recipes").glob("*.md")):
        for file in FLOW_FILE.findall(recipe.read_text()):
            services = {name: service_id for name in SERVICE.findall(file)}
            session = guardian.post(
                "/editor-sessions/import", {"projectId": project["id"], "file": file, "services": services}
            )
            result = guardian.post(f"/editor-sessions/{session['id']}/validate")
            problems += [f"{recipe.name}: {error['message']}" for error in result["errors"]]
            checked += 1
    if problems or checked == 0:
        sys.exit("\n".join(problems) or "No recipe has a flow file")
    print(f"Recipes: all {checked} flow files can be imported and have no errors")


if __name__ == "__main__":
    main()

"""Prepares Guardian for the booking example, through the same API that the console uses.

Creates both services with a credential, and publishes the flow in flow.json to Development. Runs before the services
start, and does nothing when it has run before. With --mode MONITOR or --mode ENFORCE, it changes the mode of the flow.
"""

import argparse
import base64
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.cookiejar import CookieJar
from pathlib import Path

API = os.environ["GUARDIAN_SERVER_URL"] + "/api/v1"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = Path("/secrets/GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD")
# Has one folder for each service. Its files are named like the properties of the SDK.
PROPERTIES = Path("/guardian")
SERVICES = ["booking-service", "payment-service"]
# The tests of payment-service use the same file.
FLOW = json.loads(Path(__file__).with_name("flow.json").read_text())


class Guardian:
    def __init__(self):
        self.cookies = CookieJar()
        self.http = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies))

    def sign_in(self):
        form = {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD.read_text().strip()}
        self.send("POST", "/auth/login", urllib.parse.urlencode(form).encode(), "application/x-www-form-urlencoded")

    def get(self, path):
        return self.send("GET", path)

    def post(self, path, body=None):
        return self.send("POST", path, json.dumps(body or {}).encode())

    def put(self, path, body=None):
        return self.send("PUT", path, json.dumps(body or {}).encode())

    def send(self, method, path, data=None, content_type="application/json"):
        headers = {"Content-Type": content_type}
        if method != "GET":
            self.http.open(API + "/auth/csrf", timeout=10).close()
            headers["X-XSRF-TOKEN"] = next(it.value for it in self.cookies if it.name == "XSRF-TOKEN")
        request = urllib.request.Request(API + path, data, headers, method=method)
        try:
            with self.http.open(request, timeout=10) as response:
                content = response.read()
                return json.loads(content) if content else None
        except urllib.error.HTTPError as error:
            sys.exit(f"{method} {path} answers {error.code}: {error.read().decode()}")


def create_example(guardian):
    environment_id = development(guardian)
    project = guardian.post("/projects", {"name": "Booking example"})
    service_ids = {name: guardian.post("/services", {"name": name})["id"] for name in SERVICES}
    for service_id in service_ids.values():
        guardian.put(f"/projects/{project['id']}/services/{service_id}")

    effective_at = publish_flow(guardian, project["id"], service_ids, environment_id)

    # Both services need the same key, because each of them reads the cookies of the other.
    key = base64.b64encode(secrets.token_bytes(32)).decode()
    for name, service_id in service_ids.items():
        credential = guardian.post(f"/services/{service_id}/credentials", {"environmentId": environment_id})
        write_properties(name, {
            "guardian.credential-id": str(credential["credentialId"]),
            "guardian.credential-secret": credential["secret"],
            "guardian.keys.k1": key,
        })
    wait_until(effective_at)


def publish_flow(guardian, project_id, service_ids, environment_id):
    graph = {key: FLOW[key] for key in ("contextPropagationEnabled", "stages", "connectors")}
    for index, stage in enumerate(graph["stages"]):
        stage["serviceId"] = service_ids[stage.pop("service")]
        stage["type"] = "API"
        stage["positionX"] = 0
        stage["positionY"] = index * 200
    session = guardian.post("/editor-sessions", {"projectId": project_id, "name": FLOW["name"]})
    session = guardian.put(
        f"/editor-sessions/{session['id']}/graph", {"editRevision": session["editRevision"], "graph": graph}
    )
    version = guardian.post(f"/editor-sessions/{session['id']}/finalize", {"editRevision": session["editRevision"]})
    flow = guardian.post(
        f"/flows/{version['flowId']}/environments/{environment_id}/settings",
        {"versionId": version["id"], "enforcementMode": "ENFORCE", "comment": "Booking example"},
    )
    return flow["settings"][0]["effectiveAt"]


def wait_until(effective_at):
    """A new version takes effect after a minute, because running services need time to load it."""
    seconds = (datetime.fromisoformat(effective_at) - datetime.now(timezone.utc)).total_seconds()
    print(f"The flow takes effect in {seconds:.0f} seconds", flush=True)
    time.sleep(max(seconds, 0))


def change_mode(guardian, mode):
    environment_id = development(guardian)
    flow = guardian.get(f"/flows?name={FLOW['name']}")["items"][0]
    setting = next(it for it in flow["settings"] if it["environmentId"] == environment_id)
    guardian.put(
        f"/flows/{flow['id']}/environments/{environment_id}/settings/{setting['id']}",
        {key: setting[key] for key in ("revision", "versionId", "enabled", "audienceIds")} | {"enforcementMode": mode},
    )
    print(f"The flow is in the mode {mode}. The services know it within 30 seconds")


def development(guardian):
    return next(it["id"] for it in guardian.get("/environments")["items"] if it["type"] == "DEVELOPMENT")


def write_properties(service, properties):
    folder = PROPERTIES / service
    folder.mkdir(exist_ok=True)
    for name, value in properties.items():
        (folder / name).write_text(value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["MONITOR", "ENFORCE"])
    mode = parser.parse_args().mode
    is_prepared = (PROPERTIES / SERVICES[-1]).exists()
    if is_prepared and not mode:
        print("The example is already prepared")
        return
    guardian = Guardian()
    guardian.sign_in()
    if mode:
        change_mode(guardian, mode)
    else:
        create_example(guardian)
        print("The example is ready")


if __name__ == "__main__":
    main()

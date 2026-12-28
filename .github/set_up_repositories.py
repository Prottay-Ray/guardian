"""Gives the four repositories the same settings on GitHub: who can change main, tags, merging and descriptions.

    python3 .github/set_up_repositories.py            shows what it would set
    python3 .github/set_up_repositories.py --apply    sets it

Only the owner can do this. It needs gh, signed in as the owner, and can be repeated at any time.
"""

import json
import subprocess
import sys

OWNER = "Prottay-Ray"
ADMINISTRATOR = {"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}

# The checks are only those that run for every pull request. GitHub would wait forever for any other.
REPOSITORIES = {
    "guardian": {
        "description": "Makes sure that requests come in the right order, with the right values, across your services. "
        "Start here: documentation, Docker Compose, Helm chart and examples",
        "topics": ["api-security", "business-logic", "docker-compose", "helm-chart", "spring-boot", "workflow"],
        "checks": ["check", "test"],
    },
    "guardian-server": {
        "description": "The server of Guardian: flows, versions, access, and signed delivery to your services",
        "topics": ["api-security", "business-logic", "java", "mcp-server", "postgresql", "redis", "spring-boot"],
        "checks": ["all checks"],
    },
    "guardian-console": {
        "description": "The console of Guardian: build a flow, try it out, and publish it",
        "topics": ["api-security", "business-logic", "flow-builder", "react", "typescript"],
        "checks": ["all checks", "all end-to-end tests"],
    },
    "guardian-java-sdk": {
        "description": "Checks in your Spring Boot application that requests come in the right order, with the right values",
        "topics": ["api-security", "business-logic", "java", "sdk", "spring-boot", "spring-boot-starter"],
        "checks": ["all checks"],
    },
}


class Refused(Exception):
    pass


def github(method: str, path: str, body: dict | None = None):
    command = ["gh", "api", "--method", method, path]
    if body is not None:
        command += ["--input", "-"]
    answer = subprocess.run(command, input=json.dumps(body) if body is not None else None, capture_output=True, text=True)
    if answer.returncode:
        raise Refused(answer.stderr.strip() or answer.stdout.strip())
    return json.loads(answer.stdout) if answer.stdout.strip() else None


def ruleset(name: str, target: str, pattern: str, rules: list[dict], bypass: list[dict]) -> dict:
    return {
        "name": name,
        "target": target,
        "enforcement": "active",
        "conditions": {"ref_name": {"include": [pattern], "exclude": []}},
        "bypass_actors": bypass,
        "rules": rules,
    }


def rulesets(checks: list[str]) -> list[dict]:
    review = {
        "required_approving_review_count": 1,
        "require_code_owner_review": True,
        "dismiss_stale_reviews_on_push": True,
        "require_last_push_approval": False,
        "required_review_thread_resolution": True,
        "allowed_merge_methods": ["squash"],
    }
    required = {
        "strict_required_status_checks_policy": False,
        "required_status_checks": [{"context": check} for check in checks],
    }
    return [
        # Without this, everybody who may write could merge a pull request that the owner approved.
        ruleset(
            "main: only the owner merges",
            "branch",
            "~DEFAULT_BRANCH",
            [{"type": "update"}],
            [ADMINISTRATOR],
        ),
        ruleset(
            "main: changes only through a reviewed pull request",
            "branch",
            "~DEFAULT_BRANCH",
            [
                {"type": "pull_request", "parameters": review},
                {"type": "required_status_checks", "parameters": required},
            ],
            [ADMINISTRATOR],
        ),
        # A new tag starts a release.
        ruleset(
            "Versions: only the owner releases",
            "tag",
            "refs/tags/v*",
            [{"type": "creation"}],
            [ADMINISTRATOR],
        ),
        # Nobody is exempt from the next two, not even the owner.
        ruleset(
            "main: the history stays",
            "branch",
            "~DEFAULT_BRANCH",
            [{"type": "deletion"}, {"type": "non_fast_forward"}],
            [],
        ),
        ruleset(
            "Versions: a tag stays what it is",
            "tag",
            "refs/tags/v*",
            [{"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "update"}],
            [],
        ),
    ]


def contains(actual, wanted) -> bool:
    """Whether everything wanted is there. GitHub adds fields of its own."""
    if isinstance(wanted, dict):
        return isinstance(actual, dict) and all(key in actual and contains(actual[key], wanted[key]) for key in wanted)
    if isinstance(wanted, list):
        return (
            isinstance(actual, list)
            and len(actual) == len(wanted)
            and all(any(contains(there, item) for there in actual) for item in wanted)
        )
    return actual == wanted


def changes(name: str, wanted: dict) -> list[tuple[str, str, str, dict | None]]:
    """What is different: a text for people, and the request that corrects it."""
    path = f"repos/{OWNER}/{name}"
    repository = github("GET", path)
    result = []

    settings = {
        "description": wanted["description"],
        "allow_squash_merge": True,
        "allow_merge_commit": False,
        "allow_rebase_merge": False,
        "squash_merge_commit_title": "PR_TITLE",
        "squash_merge_commit_message": "PR_BODY",
        "delete_branch_on_merge": True,
        "has_wiki": False,
    }
    different = {key: value for key, value in settings.items() if repository.get(key) != value}
    if different:
        result.append((f"settings: {', '.join(different)}", "PATCH", path, different))
    if sorted(repository["topics"]) != wanted["topics"]:
        result.append((f"topics: {', '.join(wanted['topics'])}", "PUT", f"{path}/topics", {"names": wanted["topics"]}))

    token = {"default_workflow_permissions": "read", "can_approve_pull_request_reviews": False}
    if not contains(github("GET", f"{path}/actions/permissions/workflow"), token):
        result.append(("workflows can only read by default", "PUT", f"{path}/actions/permissions/workflow", token))

    if not repository["private"] and not github("GET", f"{path}/private-vulnerability-reporting")["enabled"]:
        result.append(("private reports of vulnerabilities", "PUT", f"{path}/private-vulnerability-reporting", None))

    # Finds secrets in what was pushed, and refuses a push that has one. Free only for public repositories.
    protection = {
        key: {"status": "enabled"} for key in ("secret_scanning", "secret_scanning_push_protection")
    }
    if not repository["private"] and not contains(repository.get("security_and_analysis"), protection):
        result.append(("search for secrets", "PATCH", path, {"security_and_analysis": protection}))

    there = {rule["name"]: rule["id"] for rule in github("GET", f"{path}/rulesets?includes_parents=false&per_page=100")}
    for rule in rulesets(wanted["checks"]):
        if rule["name"] not in there:
            result.append((f"new rule, {rule['name']}", "POST", f"{path}/rulesets", rule))
        else:
            address = f"{path}/rulesets/{there[rule['name']]}"
            if not contains(github("GET", address), rule):
                result.append((f"rule, {rule['name']}", "PUT", address, rule))
    return result


def main(arguments: list[str]) -> int:
    if arguments not in ([], ["--apply"]):
        print(__doc__)
        return 2
    apply = bool(arguments)
    failed = False
    for name, wanted in REPOSITORIES.items():
        print(name)
        try:
            found = changes(name, wanted)
        except Refused as refused:
            print(f"  cannot be read: {refused}")
            failed = True
            continue
        if not found:
            print("  everything is right")
        for text, method, path, body in found:
            if not apply:
                print(f"  would set {text}")
                continue
            try:
                github(method, path, body)
                print(f"  set {text}")
            except Refused as refused:
                print(f"  NOT set, {text}: {refused}")
                failed = True
    if not apply:
        print("Nothing was changed. Add --apply to set it.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

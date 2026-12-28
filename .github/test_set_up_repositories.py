import contextlib
import copy
import io
import re
import unittest

import set_up_repositories as setup


class FakeGitHub:
    """Remembers what it is told, and adds fields of its own as GitHub does."""

    def __init__(self, private=False, refuse=None):
        self.refuse = refuse
        self.writes = []
        self.rules = {}
        self.repositories = {
            name: {"private": private, "topics": [], "description": None} for name in setup.REPOSITORIES
        }
        self.workflow = {}
        self.reporting = set()

    def __call__(self, method, path, body=None):
        name, rest = re.fullmatch(r"repos/[^/]+/([^/?]+)/?(.*)", path).groups()
        if method != "GET":
            self.writes.append((method, path))
            if self.refuse and self.refuse in path:
                raise setup.Refused("Upgrade to GitHub Pro")
        body = copy.deepcopy(body)
        rules = self.rules.setdefault(name, {})
        if rest == "":
            if method == "PATCH":
                self.repositories[name].update(body)
            return self.repositories[name]
        if rest == "topics":
            self.repositories[name]["topics"] = body["names"]
        elif rest == "actions/permissions/workflow":
            if method == "PUT":
                self.workflow[name] = body
            return self.workflow.get(name, {"default_workflow_permissions": "write"})
        elif rest == "private-vulnerability-reporting":
            if method == "PUT":
                self.reporting.add(name)
            return {"enabled": name in self.reporting}
        elif rest.startswith("rulesets?"):
            return [{"id": number, "name": rule["name"]} for number, rule in rules.items()]
        elif method == "POST":
            rules[len(rules) + 1] = body | {"source": "GitHub"}
        elif method == "PUT":
            rules[int(rest.split("/")[1])] = body
        else:
            return rules[int(rest.split("/")[1])]
        return None


class SetUpRepositoriesTest(unittest.TestCase):
    def run_with(self, github, *arguments):
        original, setup.github = setup.github, github
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                code = setup.main(list(arguments))
        finally:
            setup.github = original
        return code, output.getvalue()

    def test_nothing_changes_without_apply(self):
        github = FakeGitHub()
        code, output = self.run_with(github)
        self.assertEqual((code, github.writes), (0, []))
        self.assertIn("would set new rule, main: the history stays", output)

    def test_a_second_time_changes_nothing(self):
        github = FakeGitHub()
        self.assertEqual(self.run_with(github, "--apply")[0], 0)
        github.writes.clear()
        code, output = self.run_with(github, "--apply")
        self.assertEqual((code, github.writes), (0, []))
        self.assertEqual(output.count("everything is right"), 4)

    def test_a_rule_that_somebody_loosened_is_corrected(self):
        github = FakeGitHub()
        self.run_with(github, "--apply")
        github.rules["guardian"][4]["enforcement"] = "disabled"
        github.writes.clear()
        self.run_with(github, "--apply")
        self.assertEqual(github.writes, [("PUT", "repos/Prottay-Ray/guardian/rulesets/4")])

    def test_only_the_owner_merges_and_releases_and_nobody_gets_around_the_rest(self):
        merge, review, release, history, tags = setup.rulesets(["all checks"])
        self.assertEqual(merge["bypass_actors"], [setup.ADMINISTRATOR])
        self.assertEqual(review["bypass_actors"], [setup.ADMINISTRATOR])
        self.assertEqual(release["bypass_actors"], [setup.ADMINISTRATOR])
        self.assertEqual(history["bypass_actors"] + tags["bypass_actors"], [])

    def test_a_refusal_is_said_and_the_rest_goes_on(self):
        github = FakeGitHub(private=True, refuse="rulesets")
        code, output = self.run_with(github, "--apply")
        self.assertEqual(code, 1)
        self.assertIn("NOT set, new rule, main: the history stays: Upgrade to GitHub Pro", output)
        self.assertEqual(github.repositories["guardian-java-sdk"]["topics"][0], "api-security")

    def test_a_private_repository_is_not_asked_about_what_only_public_ones_have(self):
        github = FakeGitHub(private=True)
        self.run_with(github, "--apply")
        self.assertEqual(github.reporting, set())
        self.assertNotIn("security_and_analysis", github.repositories["guardian"])

    def test_a_public_repository_refuses_secrets(self):
        github = FakeGitHub()
        self.run_with(github, "--apply")
        protection = github.repositories["guardian"]["security_and_analysis"]
        self.assertEqual(protection["secret_scanning_push_protection"], {"status": "enabled"})


if __name__ == "__main__":
    unittest.main()

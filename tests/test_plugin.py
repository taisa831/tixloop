"""Text checks for the plugin. Run: python3 -m unittest discover -s tests"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))
STAGES = [p for p in SKILLS if p.parent.name.startswith("loop-") and p.parent.name != "loop-setup"]
CREATORS = {"create-github-issue": "tickets-github.md", "create-linear-issue": "tickets-linear.md"}
FILES = [
    p for p in ROOT.rglob("*")
    if p.is_file() and ".git" not in p.relative_to(ROOT).parts
    and p.suffix in {".md", ".json", ".yml", ".yaml", ""} and p.name != ".DS_Store"
]
LABELS = {
    "queue:grill-me", "queue:grill-me-auto", "queue:codegen", "queue:ai-review",
    "queue:fix", "queue:verify",
    "in-progress:grill-me", "in-progress:grill-me-auto", "in-progress:codegen",
    "in-progress:ai-review", "in-progress:fix", "in-progress:verify",
    "needs:human-decision", "needs:human-review",
    "blocked:failed-codegen", "blocked:needs-human", "blocked:verify-environment",
    "blocked:verify-failed",
}


class PluginTest(unittest.TestCase):
    def test_manifests(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(plugin["name"], "tixloop")
        self.assertEqual([p["name"] for p in market["plugins"]], ["tixloop"])

    def test_all_skills_present_with_frontmatter(self):
        self.assertEqual(len(SKILLS), 9)
        self.assertEqual(len(STAGES), 6)
        for path in SKILLS:
            text = path.read_text()
            self.assertRegex(text, r"\A---\nname: " + path.parent.name + r"\ndescription: .+\n")

    def test_english_only(self):
        for path in FILES:
            found = re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uff00-\uffef]", path.read_text())
            self.assertFalse(found, f"{path}: {found[:10]}")

    def test_relative_links_resolve(self):
        for path in FILES:
            if path.suffix != ".md":
                continue
            for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)", path.read_text()):
                if "://" in link or link == "URL":
                    continue
                self.assertTrue((path.parent / link).exists(), f"{path}: {link}")

    def test_labels_are_known(self):
        pattern = r"\b(?:queue|in-progress|needs|blocked):[a-z][a-z-]*"
        for path in FILES:
            for label in re.findall(pattern, path.read_text()):
                self.assertIn(label, LABELS, str(path))

    def test_setup_lists_every_label(self):
        text = (ROOT / "skills/loop-setup/references/labels.md").read_text()
        for label in LABELS:
            self.assertIn(f"`{label}`", text)

    def test_label_script_has_every_label(self):
        text = (ROOT / "skills/loop-setup/scripts/create-labels.sh").read_text()
        rows = re.findall(r"^(?:[a-z_]+=')?([a-z:-]+)\|[0-9A-F]{6}\|(.+?)'?$", text, re.M)
        self.assertEqual(sorted(name for name, _ in rows), sorted(LABELS | {"verified"}))
        for name, description in rows:
            self.assertLessEqual(len("tixloop: " + description), 100, name)

    def test_stages_read_the_common_rules(self):
        for path in STAGES:
            self.assertIn("(../../references/common.md)", path.read_text(), str(path))

    def test_creators_share_one_guide(self):
        for name, platform in CREATORS.items():
            text = (ROOT / "skills" / name / "SKILL.md").read_text()
            self.assertIn("(../../references/writing-tickets.md)", text, name)
            for other in CREATORS.values():
                self.assertEqual(f"(../../references/{other})" in text, other == platform, name)

    def test_ticket_guide(self):
        text = (ROOT / "references/writing-tickets.md").read_text()
        for heading in ("Summary", "Background", "Acceptance criteria"):
            self.assertRegex(text, rf"(?m)^## {heading}$")
        for label in ("`queue:grill-me`", "`queue:grill-me-auto`", "No label"):
            self.assertIn(label, text)
        self.assertIn("**Create nothing without approval.**", text)

    def test_new_branches_do_not_track_the_base(self):
        for path in FILES:
            for line in path.read_text().splitlines():
                if " -b <branch>" in line and "origin/<base_branch>" in line:
                    self.assertIn("--no-track", line, str(path))

    def test_config_keys_match(self):
        config = (ROOT / "references/config.md").read_text()
        example = (ROOT / "examples/tixloop.yml").read_text()
        for key in re.findall(r"^([a-z_]+):", example, re.M):
            self.assertRegex(config, r"\| `" + key + r"[`.]", key)

    def test_ci_runs_the_configured_checks(self):
        config = (ROOT / ".tixloop.yml").read_text()
        workflow = (ROOT / ".github/workflows/ci.yml").read_text()
        checks = re.findall(r"^  - (.+)$", config.split("checks:\n", 1)[1], re.M)
        self.assertTrue(checks)
        for check in checks:
            self.assertIn(f"- run: {check}\n", workflow)

    def test_ticket_platforms(self):
        headings = re.compile(r"^## .+", re.M)
        github = headings.findall((ROOT / "references/tickets-github.md").read_text())
        linear = headings.findall((ROOT / "references/tickets-linear.md").read_text())
        self.assertTrue(github)
        self.assertEqual(github, linear)
        self.assertIn("| `tickets.platform` | `github` |", (ROOT / "references/config.md").read_text())

    def test_stages_are_platform_neutral(self):
        for path in STAGES:
            body = path.read_text().split("---\n", 2)[2]
            self.assertNotIn("Linear", body, str(path))

    def test_no_commands_that_fail_in_the_cloud(self):
        for path in FILES:
            found = re.findall(r"gh (?:pr|issue) [a-z]+ |gh repo view -", path.read_text())
            self.assertEqual(found, [], str(path))

    def test_loops_are_bounded(self):
        self.assertIn("`max_fix_rounds`", (ROOT / "skills/loop-review/SKILL.md").read_text())
        verify = (ROOT / "skills/loop-verify/SKILL.md").read_text()
        self.assertIn("**Three or more:** set `blocked:verify-failed`", verify)

    def test_mark_counts_anywhere_in_a_comment(self):
        common = (ROOT / "references/common.md").read_text()
        self.assertIn("on a line of its own **anywhere** in it", common)
        writing = (ROOT / "references/pr-writing.md").read_text()
        # The command that lists the marks must not look at the last line only.
        self.assertNotIn('split("\\n")[-1]', writing)
        pattern = re.search(r'test\("(.+?)"\)', writing).group(1)
        body = "## AI Review Summary\n\n<!-- tixloop:review -->\n\n---\n_Generated by Claude Code_"
        self.assertEqual([x for x in body.split("\n") if re.search(pattern, x)], ["<!-- tixloop:review -->"])
        self.assertIsNone(re.search(pattern, "> <!-- tixloop:review -->"))
        for path in FILES:
            self.assertNotRegex(path.read_text(), r"(?i)end (?:each|every) comment with the mark", str(path))

    def test_stages_do_not_subscribe_to_pull_requests(self):
        common = (ROOT / "references/common.md").read_text()
        self.assertIn("Do not subscribe to the activity of a pull request", common)
        for path in STAGES:
            self.assertNotIn("subscribe", path.read_text().lower(), str(path))

    def test_next_stage_is_triggered_once_per_run(self):
        common = (ROOT / "references/common.md").read_text()
        handoff = common.split("## 8. ", 1)[1].split("## 9. ", 1)[0]
        self.assertIn("When all tickets of the run are done", handoff)
        self.assertIn("**once per stage** and not once per ticket", handoff)
        self.assertNotIn("including its labels and handoff", common)
        # A ticket put back in its own queue must not restart the same stage at once.
        self.assertIn("each stage that a skill told you to hand off to", handoff)
        self.assertIn("put back in its own queue triggers nothing", handoff)

    def test_reply_settles_a_thread_in_cloud_mode(self):
        github = (ROOT / "references/github-api.md").read_text()
        # No stage resolves threads, so `resolved` alone would bring back every handled finding.
        self.assertIn("settled if it is resolved **or** its last reply settles it", github)

    def test_review_only_uses_skills_of_the_repository(self):
        text = (ROOT / "skills/loop-review/SKILL.md").read_text()
        self.assertNotIn("your setup", text)
        self.assertIn("**Only use a code review skill that belongs to this repository,**", text)

    def test_waits_set_a_timeout(self):
        github = (ROOT / "references/github-api.md").read_text()
        waiting = github.split("## Waiting", 1)[1].split("\n## ", 1)[0]
        self.assertIn("stopped after 2 minutes by default", waiting)
        self.assertIn("Set the timeout of the command to more than 5 minutes", waiting)

    def test_names_include_the_repository(self):
        old = r"tixloop-(?:verify-)?<user>|\.\./tixloop-<ISSUE-ID>|COMPOSE_PROJECT_NAME=tixloop-<issue-id>|[`\"]tixloop: [A-Z]"
        for path in FILES:
            self.assertEqual(re.findall(old, path.read_text()), [], str(path))

    def test_skill_references_exist(self):
        names = {p.parent.name for p in SKILLS}
        for path in FILES:
            for name in re.findall(r"tixloop:((?:loop|create)-[a-z-]+)", path.read_text()):
                self.assertIn(name, names, str(path))


if __name__ == "__main__":
    unittest.main()

import io
from pathlib import Path

from rich.console import Console

from main import Project, ProjectRuns, build_issues_table, project_title


def project() -> Project:
    return Project("demo", Path("/repos/demo"), "owner/demo")


def issue(number: int, *labels: str) -> dict:
    return {
        "number": number,
        "title": f"Issue {number}",
        "labels": [{"name": name} for name in labels],
        "assignees": [],
        "updatedAt": "2026-08-17T10:05:00Z",
        "url": f"https://github.com/owner/demo/issues/{number}",
    }


def render(table: object, width: int = 140) -> str:
    output = io.StringIO()
    Console(file=output, width=width).print(table)
    return output.getvalue()


def row(text: str, number: int) -> str:
    return next(line for line in text.splitlines() if f"#{number}" in line)


class TestClaimedIssues:
    def test_a_claimed_issue_is_marked_and_an_unclaimed_one_is_not(self) -> None:
        group = ProjectRuns(
            project(),
            runs=[],
            issues=[issue(1, "bug", "in progress"), issue(2, "bug")],
        )
        text = render(build_issues_table(group))
        assert "claimed" in row(text, 1)
        assert "claimed" not in row(text, 2)

    def test_the_claim_label_is_not_repeated_in_the_labels(self) -> None:
        group = ProjectRuns(project(), runs=[], issues=[issue(1, "bug", "in progress")])
        line = row(render(build_issues_table(group)), 1)
        assert "in progress" not in line
        assert "bug" in line

    def test_the_label_match_ignores_case(self) -> None:
        group = ProjectRuns(project(), runs=[], issues=[issue(1, "In Progress")])
        assert "claimed" in row(render(build_issues_table(group)), 1)

    def test_the_title_counts_claimed_issues(self) -> None:
        group = ProjectRuns(
            project(),
            runs=[],
            issues=[issue(1, "in progress"), issue(2), issue(3, "in progress")],
        )
        assert "3 issues (2 claimed)" in project_title(group).plain

    def test_no_claim_count_when_nothing_is_claimed(self) -> None:
        group = ProjectRuns(project(), runs=[], issues=[issue(1), issue(2)])
        title = project_title(group).plain
        assert "2 issues" in title
        assert "claimed" not in title

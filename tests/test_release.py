import pytest

from scripts.release import plan_release

TAGS = ["v7.8.2", "v7.8.2-beta.2", "v.0.1.13", "v7.7.10"]


@pytest.mark.parametrize(
    ("bump", "expected"),
    [("patch", "v7.8.3"), ("minor", "v7.9.0"), ("major", "v8.0.0")],
)
def test_stable_uses_only_stable_tags(bump: str, expected: str) -> None:
    assert plan_release(TAGS, "stable", bump) == ("v7.8.2", expected)


def test_beta_numbers_are_scoped_to_the_next_release() -> None:
    assert plan_release(TAGS, "beta", "minor")[1] == "v7.9.0-beta.1"
    tags = TAGS + ["v7.9.0-beta.9", "v7.9.0-beta.10"]
    assert plan_release(tags, "beta", "minor")[1] == "v7.9.0-beta.11"
    with pytest.raises(ValueError, match="downgrade"):
        plan_release(tags, "beta", "patch")
    assert plan_release(tags, "stable", "patch")[1] == "v7.8.3"


def test_promote_only_an_existing_beta_of_the_selected_version() -> None:
    tags = TAGS + ["v7.9.0-beta.1"]
    assert plan_release(tags, "stable", "minor", "v7.9.0-beta.1")[1] == "v7.9.0"
    for tag in ["v7.8.2-beta.2", "v7.9.0-beta.2", "main", "v7.9.0-beta.1\n"]:
        with pytest.raises(ValueError):
            plan_release(tags, "stable", "minor", tag)
    with pytest.raises(ValueError):
        plan_release(tags, "beta", "minor", "v7.9.0-beta.1")


def test_do_not_guess_when_stable_tags_are_missing() -> None:
    with pytest.raises(ValueError):
        plan_release(["v7.8.2-beta.1"], "stable", "patch")

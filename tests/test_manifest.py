from __future__ import annotations

import json
from pathlib import Path

import pytest

from paelladoc_plugin_sdk import (
    DecisionPackDefinition,
    ManifestError,
    load_decision_pack_definition_file,
    validate_plugin_dir,
)


def write_plugin(root: Path, manifest: dict[str, object]) -> None:
    (root / "skills").mkdir(parents=True)
    (root / "methods").mkdir(parents=True)
    (root / "templates").mkdir(parents=True)
    (root / "skills" / "review.md").write_text("# Review\n", encoding="utf-8")
    (root / "templates" / "job.md").write_text("# Job\n", encoding="utf-8")
    (root / "methods" / "jtbd.json").write_text(
        json.dumps(valid_method_document()), encoding="utf-8"
    )
    (root / "plugin.json").write_text(json.dumps(manifest), encoding="utf-8")


def valid_method_document() -> dict[str, object]:
    return {
        "schema_version": "1",
        "method": {
            "key": "jtbd",
            "label": "Jobs To Be Done",
            "description": "A method for jobs, outcomes, and progress.",
            "artifact_types": [
                {
                    "key": "job_story",
                    "label": "Job Story",
                    "short_label": "JOB",
                    "canonical_type": "user_story",
                    "role": "work_item",
                    "template_path": "templates/job.md",
                },
                {
                    "key": "outcome",
                    "label": "Outcome",
                    "short_label": "OUT",
                    "canonical_type": "acceptance_criteria",
                    "role": "validation",
                },
            ],
            "navigation": {
                "sidebar_label": "Jobs",
                "group_label": "Job",
                "hierarchy_label": "Job Story -> Outcome",
                "tabs": [
                    {"key": "all", "label": "All", "roles": [], "artifact_types": []},
                    {
                        "key": "work",
                        "label": "Work",
                        "roles": ["work_item"],
                        "artifact_types": ["job_story"],
                    },
                ],
                "menu_items": [
                    {"key": "new_job_story", "label": "Job Story", "artifact_type": "job_story"}
                ],
            },
        },
    }


def valid_decision_pack_document() -> dict[str, object]:
    return {
        "schema_version": "1",
        "key": "cpo_strategy",
        "label": "CPO Strategy",
        "purpose": "Create a CPO briefing before a strategic answer.",
        "input_schema": {"type": "object"},
        "retrieval_plan": ["Search product KG chunks."],
        "required_sources": ["product_kg"],
        "scoring_rules": ["Separate evidence from inference."],
        "missing_info_policy": "Ask only for missing information that changes the decision.",
        "output_schema": {"type": "object"},
        "prompt_contract": "Lead with the decision.",
    }


def base_manifest() -> dict[str, object]:
    return {
        "schema_version": "1",
        "id": "dev.example.plugin",
        "plugin_type": "skill_pack",
        "name": "Example",
        "version": "0.1.0",
        "publisher": "Example",
        "license": "MIT",
        "description": "Example plugin.",
        "permissions": {
            "repo_read": True,
            "repo_write": False,
            "network": False,
            "shell": [],
        },
        "contributes": {"skills": ["skills/review.md"]},
    }


def test_valid_manifest(tmp_path: Path) -> None:
    write_plugin(tmp_path, base_manifest())

    manifest = validate_plugin_dir(tmp_path)

    assert manifest.plugin_id == "dev.example.plugin"
    assert manifest.plugin_type == "skill_pack"
    assert manifest.contributes["skills"] == (Path("skills/review.md"),)


def test_rejects_closed_core_contribution(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["contributes"] = {"memory": ["skills/review.md"]}
    write_plugin(tmp_path, manifest)

    with pytest.raises(ManifestError, match="Closed-core"):
        validate_plugin_dir(tmp_path)


def test_accepts_method_contributions(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["plugin_type"] = "method_pack"
    manifest["contributes"] = {"methods": ["methods/jtbd.json"]}
    write_plugin(tmp_path, manifest)

    loaded = validate_plugin_dir(tmp_path)

    assert loaded.plugin_type == "method_pack"
    assert loaded.contributes["methods"] == (Path("methods/jtbd.json"),)


def test_accepts_decision_pack_contributions(tmp_path: Path) -> None:
    (tmp_path / "decision_packs").mkdir()
    (tmp_path / "decision_packs" / "cpo.json").write_text(
        json.dumps(valid_decision_pack_document()), encoding="utf-8"
    )
    manifest = base_manifest()
    manifest["plugin_type"] = "decision_pack"
    manifest["contributes"] = {"decision_packs": ["decision_packs/cpo.json"]}
    write_plugin(tmp_path, manifest)

    loaded = validate_plugin_dir(tmp_path)

    assert loaded.plugin_type == "decision_pack"
    assert loaded.contributes["decision_packs"] == (Path("decision_packs/cpo.json"),)


def test_rejects_decision_pack_without_pack_contribution(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["plugin_type"] = "decision_pack"
    manifest["contributes"] = {"skills": ["skills/review.md"]}
    write_plugin(tmp_path, manifest)

    with pytest.raises(ManifestError, match="must contribute at least one decision pack"):
        validate_plugin_dir(tmp_path)


def test_rejects_invalid_decision_pack_definition(tmp_path: Path) -> None:
    (tmp_path / "decision_packs").mkdir()
    document = valid_decision_pack_document()
    document["key"] = "Bad Key"
    (tmp_path / "decision_packs" / "cpo.json").write_text(
        json.dumps(document), encoding="utf-8"
    )
    manifest = base_manifest()
    manifest["plugin_type"] = "decision_pack"
    manifest["contributes"] = {"decision_packs": ["decision_packs/cpo.json"]}
    write_plugin(tmp_path, manifest)

    with pytest.raises(ManifestError, match="snake_case"):
        validate_plugin_dir(tmp_path)


def test_loads_decision_pack_definition_directly(tmp_path: Path) -> None:
    path = tmp_path / "cpo.json"
    path.write_text(json.dumps(valid_decision_pack_document()), encoding="utf-8")

    definition = load_decision_pack_definition_file(
        path,
        plugin_id="dev.example.cpo",
        source_path=Path("decision_packs/cpo.json"),
    )

    assert isinstance(definition, DecisionPackDefinition)
    assert definition.plugin_id == "dev.example.cpo"
    assert definition.key == "cpo_strategy"
    assert definition.required_sources == ("product_kg",)


def test_rejects_method_pack_without_method_contribution(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["plugin_type"] = "method_pack"
    manifest["contributes"] = {"skills": ["skills/review.md"]}
    write_plugin(tmp_path, manifest)

    with pytest.raises(ManifestError, match="must contribute at least one method"):
        validate_plugin_dir(tmp_path)


def test_rejects_method_with_invalid_canonical_type(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["plugin_type"] = "method_pack"
    manifest["contributes"] = {"methods": ["methods/jtbd.json"]}
    write_plugin(tmp_path, manifest)
    method = valid_method_document()
    method["method"]["artifact_types"][0]["canonical_type"] = "user_stroy"
    (tmp_path / "methods" / "jtbd.json").write_text(json.dumps(method), encoding="utf-8")

    with pytest.raises(ManifestError, match="canonical_type must be one of"):
        validate_plugin_dir(tmp_path)


def test_rejects_method_menu_item_for_unknown_artifact_type(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["plugin_type"] = "method_pack"
    manifest["contributes"] = {"methods": ["methods/jtbd.json"]}
    write_plugin(tmp_path, manifest)
    method = valid_method_document()
    method["method"]["navigation"]["menu_items"][0]["artifact_type"] = "ghost"
    (tmp_path / "methods" / "jtbd.json").write_text(json.dumps(method), encoding="utf-8")

    with pytest.raises(ManifestError, match="references unknown artifact type: ghost"):
        validate_plugin_dir(tmp_path)


@pytest.mark.parametrize(
    "example_dir",
    [
        "examples/product-method-pack",
        "examples/jtbd-method-pack",
        "examples/shape-up-method-pack",
        "examples/rfc-adr-method-pack",
    ],
)
def test_reference_method_packs_validate(example_dir: str) -> None:
    manifest = validate_plugin_dir(Path(example_dir))

    assert manifest.plugin_type == "method_pack"


def test_reference_decision_pack_validates() -> None:
    manifest = validate_plugin_dir(Path("examples/compass-decision-pack"))

    assert manifest.plugin_type == "decision_pack"
    assert len(manifest.contributes["decision_packs"]) == 4
    definition = load_decision_pack_definition_file(
        Path("examples/compass-decision-pack/decision_packs/cpo_strategy.json"),
        plugin_id=manifest.plugin_id,
        source_path=Path("decision_packs/cpo_strategy.json"),
    )
    assert definition.key == "compass_cpo_strategy"


@pytest.mark.parametrize(
    "example_dir",
    [
        "examples/django-pack",
        "examples/dotnet-pack",
        "examples/fastapi-pack",
        "examples/java-pack",
        "examples/nextjs-pack",
        "examples/rails-pack",
        "examples/react-pack",
        "examples/ruby-pack",
    ],
)
def test_reference_stack_packs_validate(example_dir: str) -> None:
    manifest = validate_plugin_dir(Path(example_dir))

    assert manifest.plugin_type == "stack_pack"
    assert manifest.permissions["repo_read"] is True
    assert manifest.permissions["repo_write"] is False
    assert "stacks" in manifest.contributes
    assert "skills" in manifest.contributes
    assert "templates" in manifest.contributes
    assert "validators" in manifest.contributes


def test_rejects_path_traversal(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["contributes"] = {"skills": ["../secret.md"]}
    write_plugin(tmp_path, manifest)

    with pytest.raises(ManifestError, match="inside the plugin directory"):
        validate_plugin_dir(tmp_path)


def test_rejects_shell_snippet_permission(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["permissions"] = {"shell": ["aider && rm -rf ."]}
    write_plugin(tmp_path, manifest)

    with pytest.raises(ManifestError, match="command names"):
        validate_plugin_dir(tmp_path)


def test_rejects_unknown_plugin_type(tmp_path: Path) -> None:
    manifest = base_manifest()
    manifest["plugin_type"] = "brain_plugin"
    write_plugin(tmp_path, manifest)

    with pytest.raises(ManifestError, match="Unknown plugin_type"):
        validate_plugin_dir(tmp_path)

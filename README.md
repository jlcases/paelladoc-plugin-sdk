# PAELLADOC Plugin SDK

Open SDK for building local-first PAELLADOC/CASIA plugins.

This repository is intentionally small and permissive. It contains the public
contracts developers need to extend PAELLADOC without exposing the closed core:
KG construction, memory retrieval, semantic ranking, router heuristics,
orchestration, licensing, updater, and privacy enforcement stay inside the app.

## What Plugins Can Contribute

- Skills and workflows.
- Method definitions that rename artifact types, tabs, menus, sidebar language, and artifact templates.
- Decision evidence packs that define how Compass/Brújula should retrieve and score context before strategic product answers.
- Stack definitions for framework-specific defaults.
- MCP server definitions.
- Agent engine adapters.
- Project templates.
- Validators such as test, lint, build, and release checks.
- Declarative panels in future versions.

## Plugin Types

- `method_pack`: product/development methods such as User Stories, JTBD, Shape Up, RFCs, ADRs, and review flows.
- `decision_pack`: read-only evidence recipes for CPO, roadmap, validation-debt, and semantic-frontier conversations.
- `stack_pack`: framework-specific templates, skills, and validators.
- `agent_adapter`: support for a coding agent CLI.
- `mcp_pack`: MCP server declarations and setup guidance.
- `validator_pack`: quality gates and release checks.
- `skill_pack`: reusable agent instructions and workflows.

## What Plugins Cannot Access

- Raw KG indexes.
- Embedding stores.
- Chat transcripts.
- Internal context planner.
- Router scoring.
- Artifact graph internals.
- Secrets or local settings unless the user explicitly grants them.

## Install For Development

```bash
python -m pip install -e .
```

## Validate A Plugin

```bash
paelladoc-plugin validate examples/aider-adapter
```

The validator fails closed: invalid manifests, unsafe paths, unknown
contribution keys, invalid method vocabularies, or closed-core access attempts
are rejected.

## Reference Packs

- `aider-adapter`: agent CLI adapter.
- `github-mcp-pack`: MCP pack for PR/repo metadata.
- `ruby-pack`: stack pack for Ruby libraries and services.
- `java-pack`: stack pack for Gradle or Maven Java projects.
- `react-pack`: stack pack for React applications.
- `dotnet-pack`: stack pack for .NET services and libraries.
- `nextjs-pack`: stack pack for Next.js.
- `fastapi-pack`: stack pack for Python APIs.
- `django-pack`: stack pack for Django products.
- `rails-pack`: stack pack for Rails products.
- `tauri-macos-pack`: release validator pack for macOS desktop apps.
- `product-method-pack`: default `classic` PRD/user-story method pack.
- `jtbd-method-pack`: Jobs To Be Done method pack.
- `shape-up-method-pack`: Shape Up pitch/cycle method pack.
- `rfc-adr-method-pack`: RFC/ADR method pack for engineering decisions.
- `compass-decision-pack`: decision evidence packs for CPO strategy, validation debt, semantic frontiers, and 90-day roadmaps.

These four method packs are the public source of truth for the PAELLADOC
default methods. The app may bundle them inside the DMG for offline startup,
but the vocabulary contract lives here: no hidden Python-only planning methods.

Method packs expose the user's preferred planning language. PAELLADOC maps
those definitions into internal artifacts at runtime, so a compiled DMG can
load new method packs without rebuilding the app. Manifests and pack contracts
are JSON. Append-only execution traces and bulk event streams should use JSONL.

Each method artifact type maps plugin vocabulary onto a closed PAELLADOC
artifact type through `canonical_type`. Optional `template_path` entries point
to Markdown files inside the plugin root; PAELLADOC uses them to prefill newly
created artifacts while the artifact instance itself is stored in the app DB.
Unknown canonical types are rejected by the SDK validator so plugin typos cannot
surface broken tabs or create buttons in the app.

Decision packs are different from method packs. They do not add artifact types
or get raw access to PAELLADOC internals. They declare the evidence shape a
host should assemble before an agent answers a specific kind of product
question: required sources, retrieval plan, scoring rules, missing-information
policy, output schema, and prompt contract. The app remains responsible for KG,
RAG, privacy, ranking, and source filtering.

Example decision pack:

```json
{
  "schema_version": "1",
  "key": "validation_debt",
  "label": "Validation Debt",
  "purpose": "Identify product areas that are heavily built but weakly validated.",
  "input_schema": { "type": "object" },
  "retrieval_plan": [
    "Cluster the KG by product zone and compute built surface.",
    "Retrieve product validation evidence for every zone."
  ],
  "required_sources": ["product_kg", "semantic_chunks", "validation_evidence"],
  "scoring_rules": [
    "High built surface plus low product validation equals high validation debt."
  ],
  "missing_info_policy": "Ask only for the proof that would justify continued investment.",
  "output_schema": { "type": "object" },
  "prompt_contract": "Lead with the three most important validation debts."
}
```

## Minimal Manifest

```json
{
  "schema_version": "1",
  "id": "dev.example.my-plugin",
  "plugin_type": "skill_pack",
  "name": "My Plugin",
  "version": "0.1.0",
  "publisher": "Example",
  "license": "MIT",
  "description": "Adds local workflows for my stack.",
  "permissions": {
    "repo_read": true,
    "repo_write": false,
    "network": false,
    "shell": []
  },
  "contributes": {
    "skills": ["skills/review.md"]
  }
}
```

## License

Apache-2.0.

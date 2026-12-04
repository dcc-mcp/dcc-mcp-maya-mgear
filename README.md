# dcc-mcp-maya-mgear

<p align="center">
  <img src="docs/assets/dcc-mcp-maya-mgear.svg" alt="DCC-MCP · MAYA-MGEAR" width="600">
</p>

## Agent workflow

AI agents should use the shared gateway through `dccmcp`; IDE users may
continue to use the MCP endpoint. Prefer typed skills and tools over raw scripts.

### Install or update the CLI

`dccmcp` is the preferred control path for every shell-capable agent.
`dcc-mcp-cli` remains a compatibility command. An older Core installation may
provide only `dcc-mcp-cli`; its self-update does not guarantee that `dccmcp`
will be created. If `dccmcp` is missing, ask the user before installing the
latest official standalone CLI. Its installer places both command names in the
install directory:

Linux/macOS:

```sh
curl -fL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.sh -o install-cli.sh
cat install-cli.sh
sh ./install-cli.sh
```

Windows PowerShell:

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.ps1 -OutFile .\install-cli.ps1
Get-Content -Raw .\install-cli.ps1
& .\install-cli.ps1
```

Before using the commands below, make sure `dccmcp` resolves on `PATH` and
check its version with `dccmcp --version`. On Linux/macOS, inspect both names
with `command -v dccmcp` and `command -v dcc-mcp-cli`. In PowerShell, use
`Get-Command dccmcp,dcc-mcp-cli -All`. If another installation takes
precedence, adjust `PATH` or use the intended executable path. The Windows
installer may require a new terminal; on Linux/macOS add the install directory
to `PATH` if needed.

Keep an official build current through the release manifest:

```bash
dccmcp update check
dccmcp update
```

`update` downloads and stages the latest CLI. A later eligible command may
apply the staged update at startup; `--version`, `--help`, `update inspect`,
`update discover`, and `doctor` do not apply it. `--no-update-maintenance` also
skips automatic application. This does not update a running `dcc-mcp-server`;
update that server in its own environment.

```bash
dccmcp dcc-types
dccmcp list
dccmcp search --query "<task>" --dcc-type maya
dccmcp describe <tool-slug>
dccmcp call <tool-slug> --json '{"key":"value"}'
```

`dcc-types` reports release-catalog support; `list` reports live sessions. If a
tool belongs to an inactive progressive skill, follow the search result's next
step to load it. For post-task improvement,
attach a stable session id with `--meta-json`, query `dccmcp stats --range 24h --session-id <task-id>`, then pass the bounded evidence to the
`review_skill_improvement` prompt from `dcc-mcp-skills-creator`.


![Workflow showcase](docs/images/dcc-mcp-maya-mgear-showcase.webp)

[![Marketplace](https://img.shields.io/badge/dcc--mcp-marketplace-orange)](https://github.com/dcc-mcp/marketplace)
[![DCC](https://img.shields.io/badge/dcc-maya-blue)](https://github.com/dcc-mcp/dcc-mcp-maya)

mGear Shifter rigging integration for the DCC-MCP ecosystem — inspect mGear
environments, list Shifter components, create guides, build rigs, export rigs
to FBX/Alembic, and export templates through typed MCP tools.

## Repository Layout

```
skill/maya-mgear/               ← canonical installable skill package
├── SKILL.md
├── tools.yaml
├── metadata/depends.md
└── scripts/                    ← 7 mGear tools
skill/mgear-import-to-scene/    ← import-to-scene skill package
├── SKILL.md
├── tools.yaml
├── metadata/depends.md
└── scripts/                    ← 1 import tool

marketplace.json                ← marketplace catalog entry
icon.png                        ← marketplace icon
.github/workflows/              ← CI/CD
```

### Key Rules

- `skill/maya-mgear/` and `skill/mgear-import-to-scene/` are the **only** canonical paths for SKILL.md, tools.yaml,
  metadata/, and scripts/. No duplicates anywhere else.
- `marketplace.json` and `icon.png` live at the repo root — they are catalog
  metadata, not skill runtime files.

## Install

```bash
dccmcp marketplace install dcc-mcp-maya-mgear --dcc maya
dccmcp reload-skills --dcc-type maya
```

The install command reports the installed path. Reload asks running Maya
adapters to rescan their skill paths; check its result and use search to confirm
the skill is available before loading or calling its tools.

## Skills

| Skill | Tools | Description |
|-------|-------|-------------|
| `maya-mgear` | 7 | Inspect, list, create, build, export rigs, export templates, and import mGear Shifter components |
| `mgear-import-to-scene` | 1 | Import mGear rigs into the Maya scene via an AssetDescriptor contract |

### Tools

#### maya-mgear

| Tool | Description |
|------|-------------|
| `inspect_mgear_environment` | Check mGear availability, version, and module diagnostics |
| `list_shifter_components` | List Shifter component types and scene guides |
| `create_shifter_guide_from_template` | Create a guide from a named template at a position |
| `build_shifter_rig` | Build a rig from an existing Shifter guide and report rig-scoped joint / control counts |
| `export_shifter_rig` | Export a built rig (with animation) to FBX/Alembic, returning byte size and scene metrics |
| `export_shifter_guide_template` | Export a guide or component as a reusable template |
| `import_shifter_sample_template` | Import an official sample template (e.g. quadruped.sgt) with structured metadata |

#### mgear-import-to-scene

| Tool | Description |
|------|-------------|
| `mgear_import_to_scene` | Import an mGear rig into the scene from a file path with optional loader configuration |

### Build → export round-trip

```python
# 1. Probe the host before touching mGear
inspect_mgear_environment(verbose=True)      # -> mgear_available, version, modules

# 2. Build from a guide — counts are read back from the rig that was built
build_shifter_rig(guide_name="biped_guide")
#    -> rig_roots, rig_root_source, joint_count, control_count, transform_count
#    returns an error (rig_root_unresolved) if mGear silently refuses the build

# 3. Write the rig (and its animation) out
export_shifter_rig(
    file_path="/abs/path/biped.fbx",          # .abc selects the Alembic exporter
    start_frame=1,
    end_frame=120,
)
#    -> file_size_bytes, joint_count, control_count, mesh_count, keyframe_count

# 4. Round-trip check the file you just wrote
mgear_import_to_scene(descriptor={"asset_id": "biped", "variants": [{"local_path": "/abs/path/biped.fbx"}]})
```

`export_shifter_rig` resolves the rig root from an explicit `objects` /
`rig_root` argument, then from mGear rig-root attributes, then the selection,
and finally from a name heuristic.  It reports which one matched
(`detection_method`), creates missing parent directories, and reads the file
back — a missing or zero-byte file is reported as a failure, not a success.
Before export it attempts to remove an existing file at the destination, so
use a new path or back up the previous export; an export failure can leave the
old file removed.

`create_shifter_guide_from_template` accepts a `parameters` argument, but the
current implementation reserves it for future use and does not apply it.

For `mgear_import_to_scene`, prefer `material_mode="as_authored"` unless the
other modes have been checked for the scene. `default_gray` calls Maya's
`hyperShade` without explicitly selecting the imported nodes, so it does not
guarantee that only those nodes receive the material. `skip` attempts to remove
shading engines connected to imported nodes; shared engines can also affect
other scene objects. Back up the scene before using these modes.

## Prerequisites

- Autodesk Maya 2022+
- [dcc-mcp-maya](https://github.com/dcc-mcp/dcc-mcp-maya) installed and configured
- [mGear Shifter](https://github.com/mgear-dev/mgear) installed and accessible from Maya
- dcc-mcp-core >= 0.22.2 for the import-to-scene skill's asset-import
  contract; the full range of Core/Maya combinations has not been verified
- Python 3.7+ on the Maya host. `dcc-mcp-core` retains Python 3.7
  compatibility through 2026-12-31 as an organization policy.

## Related

- [DCC-MCP Marketplace](https://github.com/dcc-mcp/marketplace) — skill catalog
- [dcc-mcp-core](https://github.com/dcc-mcp/dcc-mcp-core) — runtime
- [dcc-mcp-maya](https://github.com/dcc-mcp/dcc-mcp-maya) — Maya adapter

## License

MIT

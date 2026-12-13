# Garden Structure Designer Plugin

AI-native APM plugin that converts colloquial descriptions of garden timber structures into Sculta 3D pre-flights, OpenCASCADE B-Rep/HLR blueprints, DXF CAD files, cut lists, and construction PDF packages.

## Plugin Layout

```text
garden-structure-designer/
├── apm.yml
├── .claude-plugin/
│   └── plugin.json
├── .apm/
│   ├── agents/
│   │   ├── drawing-red-team-agent.agent.md
│   │   └── validation-agent.agent.md
│   └── skills/
│       ├── orchestrating-garden-designs/
│       ├── engineering-timber-structures/
│       ├── modeling-timber-cad/
│       ├── verifying-construction-drawings/
│       └── compiling-construction-packages/
└── tests/
```

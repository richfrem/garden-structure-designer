# Architecture Diagrams: CLI, Plugin, and Vendor Integration

This directory contains formal Mermaid (`.mmd`) architecture diagrams documenting the relationship between the front-door agent interface, the plugin core, the execution pipeline, and the compiled `cadcraft-cli` binary in `vendor/cadcraft/`.

---

## 1. System Topology & Boundary Map
- **File**: [`cli_plugin_vendor_architecture.mmd`](cli_plugin_vendor_architecture.mmd)
- **Description**: High-level block diagram showing the 3 distinct system layers:
  1. **User & Conversational Skill**: `orchestrating-garden-designs` (main-thread interview + Stages 0–8 orchestration).
  2. **Plugin Architecture (`plugins/garden-structure-designer/.apm/`)**: 5 consolidated hub skills owning Python authority over geometry, Sculta pre-flight, topology, drafting standards, `ExchangeWriter` port, and stage validators.
  3. **Vendor Submodule (`vendor/cadcraft/`)**: Rust Cargo workspace, cross-platform build tool (`build_cadcraft.py`), and the compiled release binary (`vendor/cadcraft/target/release/cadcraft-cli`).

```mermaid
graph TD
    subgraph UserInterface ["User & Conversational Skill"]
        User([User / Architect])
        Orch["orchestrating-garden-designs Skill"]
        User <-->|"Natural Language Prompt"| Orch
        Orch -->|"Writes normalized spec"| StagingFile[("context/staging/structure.json<br/>(Sole Canonical Data Bus)")]
    end

    subgraph PluginArchitecture ["Plugin: plugins/garden-structure-designer/.apm/"]
        PR["orchestrating-garden-designs/scripts/pipeline_runner.py"]
        Stages["Stages 0–8 + Stage 3.5 Sculta Pre-Flight"]
        PR --> Stages
        
        subgraph ExchangePort ["ExchangeWriter Port Interface (C3.1)"]
            EW["modeling-timber-cad/scripts/exchange_writer.py (Protocol)"]
            CA["modeling-timber-cad/scripts/cadcraft_adapter.py (CLI Runner)"]
            EA["modeling-timber-cad/scripts/ezdxf_adapter.py (Zero-Binary Fallback)"]
            EW --> CA
            EW --> EA
        end
        Stages --> EW
    end

    subgraph VendorLayer ["Vendor Submodule: vendor/cadcraft/ (Rust)"]
        BUILD["modeling-timber-cad/scripts/build_cadcraft.py"]
        CLI_BIN["vendor/cadcraft/target/release/cadcraft-cli"]
        BUILD --> CLI_BIN
    end

    CA ==>|"Subprocess JSON UTF-8: --cmd, --save"| CLI_BIN
    CLI_BIN ==>|"Generates candidate DXFs"| OutDXF[("outputs/cad/*.dxf")]
    EA -.-> OutDXF
```

---

## 2. Runtime Execution & Communication Sequence
- **File**: [`runtime_execution_sequence.mmd`](runtime_execution_sequence.mmd)
- **Description**: Chronological sequence diagram illustrating data flow from initial user prompt, through Python deterministic geometry calculation, out to `cadcraft-cli` subprocess drafting, through `ezdxf` parsed validation gates, and into final PDF/DXF package compilation.

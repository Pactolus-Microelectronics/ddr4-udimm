<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Pactolus DDR4 UDIMM

An open design of a DDR4 memory module (UDIMM, 288 pins) for desktop computers, made from public
sources only.

> **Version 2, wave 1 (foundation): specification, reference data and checks.**
> There is no version 2 schematic, no layout, and nothing has been built.

The project began as the Open Memory Initiative (OMI). The charter and the older texts still use that name.

---

## Project Status

Version 2 starts from an empty schematic. Wave 1 prepares the ground for it: what the module must do, which
pin is which, which memory chips fit, which limits the design must pass, and the automatic checks that
will compare the design with this data. The schematic starts in wave 2.

What version 2 will be:

- **Eight x8 DRAM chips, one rank,** with room for a ninth, so that the same board can also be built with ECC.
- **One 78-ball footprint** for chips of 4, 8 and 16 Gb.
- **Speed:** the design must pass simulation at DDR4-3200. The first module runs at DDR4-2400.

It is planned in two releases:

| Release | What it means |
|---|---|
| **A** | Files from which a stranger can have the module manufactured, without asking us anything. Labelled "not yet built". |
| **B** | After a built module has passed its tests. |

Neither release exists yet.

### Where version 1 went

Version 1 ("OMI v1") is in [`archive/v1/`](archive/v1/), unchanged. It is a schematic that passed the
electrical rule check of KiCad. It was never built, and it has faults in its basics: edge pin 239 is on
VDD and must be VSS, and the card edge has no key gap. [`archive/README.md`](archive/README.md) lists
the known faults. Don't build from it, and don't take anything from it without a check against a source.
The release [v1.1.0](https://github.com/Pactolus-Microelectronics/ddr4-udimm/releases/tag/v1.1.0) stays
available.

---

## Folders

| Folder | What is in it |
|---|---|
| `hardware/` | The KiCad project of version 2. Comes with wave 2. |
| `reference/` | The 288 edge pins and the 78 DRAM balls, each from two public sources. Start with [`reference/README.md`](reference/README.md). |
| `spec/` | The [specification](spec/specification.md), the [chips that fit](spec/chips.md), the [other parts that fit](spec/parts.csv) with their maximum height, and the [pass limits](spec/limits.md). |
| `checks/` | The programs that compare the design with the reference data. They run on GitHub Actions. |
| `docs/` | A [summary of the project idea](docs/Abstract.txt), and in `docs/implementations/` one record for each change: why, what and how it was checked. |
| `archive/v1/` | Version 1, unchanged. Read [`archive/README.md`](archive/README.md) first. |

---

## Why

Open CPUs, SoCs and accelerators are now common. System memory is not. Memory modules are in every
computer, but their designs are hard to study or to reproduce outside the industry.

This project wants to provide:

- an open memory module design that others can build
- an engineering method that everybody can follow
- documents that explain *why* a decision was made, and not only *what* was built

It is an engineering project, not a product launch. Work is described at the stage it has reached, never
further. Nothing under NDA is used. The [charter](CHARTER.md) has the full text: purpose, scope,
principles and governance.

---

## Contributing

Careful review and precise feedback help more than speed. Please read first:

- [CHARTER.md](CHARTER.md): purpose, scope, governance
- [CONTRIBUTING.md](CONTRIBUTING.md): how to take part and what is expected
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md): the conduct expected of everyone

[Issues](https://github.com/Pactolus-Microelectronics/ddr4-udimm/issues) are for concrete topics.
[Discussions](https://github.com/Pactolus-Microelectronics/ddr4-udimm/discussions) are for open questions.

---

## Licensing

Each part of the repository has its own licence:

| Content | Applies to | Licence | File |
|---|---|---|---|
| Hardware design and reference data | `hardware/**`, `reference/**` | CERN Open Hardware Licence v2, Strongly Reciprocal (CERN-OHL-S-2.0) | [`LICENSE`](LICENSE) |
| Documents | `spec/**`, `docs/**`, `archive/README.md` and the texts in the root folder | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) | [`LICENSE-docs`](LICENSE-docs) |
| Software | `checks/**`, `.github/**` | Apache License 2.0 | [`LICENSE-software`](LICENSE-software) |
| Version 1 | `archive/v1/**` | Each file keeps the licence it had under its old path. See the table in [`archive/v1/README.md`](archive/v1/README.md#licensing). | the same three files |

CSV files carry no licence line of their own. The table covers them by folder.

All contributions must comply with these licences and with the principles in [CHARTER.md](CHARTER.md).

---

## Publications

- [Open Memory Is Not a Luxury: Introducing the Open Memory Initiative (OMI)](https://medium.com/@mefe.sensoy/open-memory-is-not-a-luxury-introducing-the-open-memory-initiative-omi-77d189299f6d)
- [The Open Memory Initiative (OMI): Toward an Open, Reproducible DDR Memory Module](https://www.linkedin.com/pulse/open-memory-initiative-omi-toward-reproducible-ddr-module-%C5%9Fensoy-8aqee/)
- [OMI Enters Stage 8: Turning a DDR4 UDIMM Schematic into Verifiable Hardware](https://medium.com/@mefe.sensoy/omi-enters-stage-8-turning-a-ddr4-udimm-schematic-into-verifiable-hardware-c6d252b0e1d3)

*Scope note:* these essays are about version 1 and about the direction of the project. They are not
evidence of hardware. No module has been laid out, built or measured.

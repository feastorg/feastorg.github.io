---
layout: page
title: Project map
permalink: /project-map/
nav_order: 8
---

FEAST is spread over many repositories in the
[feastorg GitHub organization](https://github.com/feastorg). This page shows how
they are organized, how the firmware fits together, and how a board gets from
its repository onto this site.

## How the organization is structured

```mermaid
flowchart LR
  feast["FEAST<br/>github.com/feastorg"]
  subgraph hw["Hardware: one repository per board"]
    direction LR
    slices["Slices<br/>Slice_DCMT, Slice_RLHT, ..."]
    loaves["Loaves<br/>Loaf_x004"]
    grains["Grains<br/>can-nano-shield,<br/>can-nano-shield-fieldbus,<br/>stepper_card"]
  end
  subgraph std["Standard: bread-infra"]
    direction LR
    specs["BREADS<br/>specifications"]
    rfcs["RFCs"]
    ci["Manifest schemas,<br/>templates and CI"]
  end
  subgraph sw["Firmware & software"]
    direction LR
    proto["Bus protocol<br/>CRUMBS,<br/>bread-crumbs-contracts"]
    core["Shared Slice firmware<br/>bread-slice-core"]
    drivers["Device libraries<br/>dcmotorservo, lmd18200,<br/>l298n, ezo-driver"]
    host["Host side<br/>linux-wire"]
  end
  subgraph tools["Design tools"]
    direction LR
    kml["KiCad-Master-Lib"]
    mech["bread-mechanical"]
    kits["pkidl, protokit,<br/>nano-dev-boards"]
    guides["KNEEAD,<br/>KiCad-Simulation-Examples"]
  end
  hub["This site<br/>feastorg.github.io"]
  legacy["Archived<br/>Loaf_x008, Ctrl_ESPT,<br/>BUTTER, BREAD-Local-Software"]
  feast --> hw & std & sw & tools
  feast --> hub
  feast -.-> legacy
```

Each board is its own repository, holding its KiCad project, its documentation
and, where it has any yet, its firmware. [Hardware](/hardware/) lists them all.
[bread-infra](https://github.com/feastorg/bread-infra) holds what the boards
share: the [BREADS specifications](/standard/), the [RFCs](/projects/bread-rfcs/)
that change them, the schemas every board's manifest is checked against, and the
CI the boards run. A change to the standard starts as an RFC; once accepted, its
text moves into the specifications, and each board adopts it by moving to a newer
bread-infra release. The libraries are listed under
[Firmware & software](/software/), and the tools under
[Design tools](/design-tools/). The archived repositories are earlier
generations of BREAD; see its [history](/history/).

## How the firmware fits together

```mermaid
flowchart LR
  subgraph boards["Slice firmware on the shared libraries"]
    dcmt["Slice_DCMT"]
    rlht["Slice_RLHT"]
  end
  subgraph shared["Shared by Slices"]
    bsc["bread-slice-core<br/>LED, e-stop, watchdog, parsing"]
    contracts["bread-crumbs-contracts<br/>what each message means"]
    crumbs["CRUMBS<br/>framing, CRC, I²C HALs"]
  end
  subgraph devices["Device libraries"]
    dcm["dcmotorservo"]
    lmd["lmd18200"]
  end
  lw["linux-wire<br/>Linux I²C"]
  dcmt --> bsc & contracts & crumbs & dcm & lmd
  rlht --> bsc & contracts & crumbs
  contracts --> crumbs
  crumbs -. "Linux HAL, optional" .-> lw
```

A Slice's firmware sits on three shared libraries: CRUMBS carries messages on
the bus, bread-crumbs-contracts defines what each message means, and
bread-slice-core provides the mechanisms every Slice implements the same way.
Core and contracts are deliberately independent of each other; the Slice's own
firmware connects a command to a mechanism. The
[firmware layering](/projects/bread-infra/firmware-layering/) specification
sets these rules.

Only Slice_DCMT and Slice_RLHT run on these libraries so far. Ten Slices
carry standalone Arduino sketches, and most have no firmware yet. l298n and
ezo-driver are not used by any board yet.

## How a board reaches this site

```mermaid
flowchart LR
  board["Board repository<br/>Slice, Loaf or Grain"]
  subgraph infra["bread-infra reusable workflows"]
    vm["validate-manifest"]
    vb["validate-board"]
    kb["kibot-ci"]
    bc["build-case<br/>Slices with a format"]
    dp["deploy-pages"]
  end
  kml["KiCad-Master-Lib"]
  mech["bread-mechanical"]
  site["Board's Pages site<br/>outputs, renders, case,<br/>outputs.json"]
  hub["feastorg.github.io<br/>nightly build"]
  board -- "manifest changes" --> vm
  board -- "pull request, main" --> vb & kb & bc
  board -- "main" --> dp
  vb & kb & bc -. "checks out" .-> kml
  bc -. "case library" .-> mech
  dp --> site
  hub -- "reads outputs.json" --> site
  hub -- "imports docs/,<br/>reads the manifest" --> board
```

Each board repository calls reusable workflows from bread-infra, pinned to a
bread-infra release of its own choosing. Every board validates its manifest.
Slices also run validate-board, KiBot and, where they have a case format,
build-case. On `main`, deploy-pages publishes the board's outputs to its own
Pages site.

This site is rebuilt every night. It reads each board's manifest to list it
under Hardware, imports its `docs/` folder, and links the outputs listed in the
`outputs.json` on the board's own Pages site. It also imports the documentation
of bread-infra, CRUMBS, the contracts and the other projects listed under
Firmware & software and Design tools.

## Where to start

- **Design a board**: browse [Hardware](/hardware/), and start from a Slice
  template repository such as Slice_TEMP_NANO_S2L.
- **Write Slice firmware**: follow Slice_DCMT, and read the
  [firmware layering](/projects/bread-infra/firmware-layering/) rules.
- **Talk to Slices from a computer**: use [linux-wire](/projects/linux-wire/)
  with CRUMBS, or the Python binding that ships with
  [CRUMBS](/projects/crumbs/).
- **Contribute**: see [Contributing](/contributing/).

## The technology underneath

| Layer | Technology |
|---|---|
| Hardware design | KiCad 10 and KiBot; board manifests (`slice.yaml`, `loaf.yaml`, `grain.yaml`) checked against schemas in bread-infra |
| Mechanical | build123d (Python), with older parts in OpenSCAD; cases built in CI from bread-mechanical |
| Slice firmware | C and C++ on AVR, built with Arduino and PlatformIO; libraries from the PlatformIO registry |
| Protocol | CRUMBS, a C11 library over I²C, with a Python binding |
| Host side | Linux, in C through linux-wire and CRUMBS's Linux HAL, or in Python through the CRUMBS binding |
| CI | GitHub Actions, reusable workflows in bread-infra |
| Documentation | Jekyll and Just the Docs on GitHub Pages |

---
layout: page
title: Project map
permalink: /project-map/
nav_order: 8
---

FEAST is spread over many repositories in the
[feastorg GitHub organization](https://github.com/feastorg). This page shows how
they are organised, and how they depend on each other.

## How the organization is structured

```mermaid
flowchart LR
  feast["FEAST"]
  feast --> hw["BREAD hardware<br/>one repository per board"]
  feast --> std["BREADS standard<br/>bread-infra"]
  feast --> sw["Firmware & software<br/>one repository per library"]
  feast --> tools["Design tools<br/>libraries, kits, conventions"]
  feast --> hub["This site<br/>feastorg.github.io"]

  hw --> slices["Slices<br/>Slice_DCMT, Slice_RLHT, ..."]
  hw --> loaves["Loaves<br/>Loaf_x004, Loaf_x008, ..."]
  hw --> grains["Grains<br/>can-nano-shield, ..."]

  std --> specs["Specifications"]
  std --> rfcs["RFCs"]
  std --> ci["Board CI and templates"]

  sw --> proto["Protocol<br/>CRUMBS, bread-crumbs-contracts"]
  sw --> core["Slice firmware core<br/>bread-slice-core"]
  sw --> drivers["Device libraries<br/>dcmotorservo, lmd18200, l298n, ezo-driver"]
  sw --> host["Host side<br/>linux-wire"]

  tools --> kml["KiCad-Master-Lib"]
  tools --> mech["bread-mechanical"]
  tools --> kits["pkidl, protokit, nano-dev-boards"]
  tools --> guides["KNEEAD, KiCad-Simulation-Examples"]
```

Each board is its own repository, holding its KiCad project, its firmware and
its documentation. [bread-infra](https://github.com/feastorg/bread-infra) holds
what all boards share: the standard they follow, the proposals that change it,
and the CI that checks and publishes every board.

## How the projects depend on each other

```mermaid
flowchart LR
  subgraph fwboards["Boards with library-based firmware"]
    dcmt["Slice_DCMT"]
    rlht["Slice_RLHT"]
    heat["Slice_HEAT"]
  end

  subgraph fw["Firmware libraries"]
    bsc["bread-slice-core"]
    crumbs["CRUMBS"]
    contracts["bread-crumbs-contracts"]
    dcm["dcmotorservo"]
    lmd["lmd18200"]
    lw["linux-wire"]
  end

  subgraph infra["bread-infra CI"]
    validate["validate-board"]
    kibot["kibot-ci"]
    case["build-case"]
    deploy["deploy-pages"]
  end

  dcmt --> bsc & crumbs & dcm & lmd
  rlht --> bsc & crumbs
  heat --> bsc
  contracts --> crumbs
  contracts --> lw
  crumbs -- "Linux HAL" --> lw

  every["Every board repository"]
  every -- "pull request and main" --> validate & kibot & case
  every -- "main" --> deploy
  validate & kibot & case --> kml["KiCad-Master-Lib"]
  case --> mech["bread-mechanical"]
  deploy -- "outputs.json" --> hub["feastorg.github.io"]
  every -- "docs/" --> hub
```

Firmware that talks on the Slice bus uses CRUMBS for its messages, and
bread-crumbs-contracts for what each message means. bread-slice-core is
deliberately independent of both: it provides the status LED, e-stop sampling
and watchdog, and a Slice's own firmware connects it to its commands. Many
boards still carry standalone Arduino sketches that use none of these libraries.

Every board repository calls the same reusable workflows from bread-infra, pinned
to a release. They resolve the board's parts against KiCad-Master-Lib, build its
printed case from bread-mechanical, and publish its outputs. This site imports
each board's `docs/` folder and reads the `outputs.json` its CI publishes.

## The technology underneath

| Layer | Technology |
|---|---|
| Hardware design | KiCad 10, KiBot |
| Mechanical | Printed cases built in CI from bread-mechanical |
| Slice firmware | C and C++ on AVR, built with Arduino and PlatformIO |
| Protocol | CRUMBS, a C11 library over I²C, with a Python binding |
| Host side | Linux, through linux-wire |
| CI | GitHub Actions, reusable workflows in bread-infra |
| Documentation | Jekyll and Just the Docs on GitHub Pages |

---
layout: page
title: Contributing
permalink: /contributing/
nav_order: 10
---

FEAST is built in the open, and contributions are welcome: bug reports, fixes,
documentation and new designs. Everything lives in the
[feastorg GitHub organization](https://github.com/feastorg).

## Where things live

- **Boards**: each Slice, Loaf or Grain has its own repository, named after the
  board, such as `Slice_DCMT`. It holds the KiCad project, the board's firmware
  and its `docs/` folder. The [Hardware](/hardware/) page links each one.
- **The standard**: [bread-infra](https://github.com/feastorg/bread-infra) holds
  the BREADS specifications, the RFCs, and the CI every board repository runs.
- **Firmware and software**: one repository per project, listed under
  [Firmware & software](/software/).
- **Design tools**: KiCad libraries and kits, listed under
  [Design tools](/design-tools/).
- **This site**: [feastorg.github.io](https://github.com/feastorg/feastorg.github.io).
  A board's documentation comes from its own repository's `docs/` folder, so fix
  board docs there, not here.

## How to contribute

1. **Open an issue first** for anything beyond a small fix, in the repository it
   belongs to, so the change can be agreed before you start.
2. **Read the repository's own guide.** Where there is a `CONTRIBUTING.md`, it
   lists how to build and test that project, as in
   [CRUMBS](https://github.com/feastorg/CRUMBS/blob/main/CONTRIBUTING.md) or
   [KiCad-Simulation-Examples](https://github.com/feastorg/KiCad-Simulation-Examples/blob/main/CONTRIBUTING.md).
3. **Open a pull request** against `main`, describing what changed and why.
4. **Get CI green.** On a board, the pull request runs the board's checks:
   validation against the standard, KiCad ERC and DRC, and the case build.

## Changing the standard

Changes to how boards fit together, such as the connector, the bus or the
messages on it, go through an RFC in
[bread-infra](https://github.com/feastorg/bread-infra/tree/main/rfcs). Read the
[current RFCs](/projects/bread-rfcs/) first.

## Hardware

Boards are designed in KiCad 10. Keep a change to the files the change needs: do
not commit your local KiCad project settings (`.kicad_prl`).

## Questions

Ask in an issue on the repository the question is about.

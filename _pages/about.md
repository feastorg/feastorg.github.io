---
layout: page
title: About
permalink: /about/
nav_order: 7
redirect_from:
  - /getting-started/
  - /getting-started/introduction/
  - /getting-started/concept/
  - /usage/
  - /usage/identifying-your-goal/
  - /usage/selecting-components/
  - /usage/composing-a-system/
  - /usage/deploying-your-system/
  - /usage/maintaining-your-system/
  - /usage/advanced-topics/
  - /usage/faqs/
---

FEAST (Flexible and Expandable Automation System Technology) is an open framework
for building modular automation systems from hardware, firmware and software that
are designed to work together. Everything is developed in public repositories in
the [feastorg GitHub organization](https://github.com/feastorg).

Its hardware core is BREAD: capability boards called [Slices](/hardware/#slice)
plug into a backplane called a [Loaf](/hardware/#loaf) and share one bus, so a
device grows one board at a time. How compatible parts fit together mechanically,
electrically and logically is the [BREADS standard](/standard/). BREAD began as an
academic project; its [history](/history/) has the papers it builds on.

## Principles

- **Modularity**: each component does one job, and components can be added,
  removed or replaced without redesigning the rest of the system.
- **Interoperability**: components talk through documented interfaces, such as
  the Slice bus and its CRUMBS messages, so parts made separately work together.
- **Scalability**: a system starts as one Slice on a bench and grows board by
  board.
- **Open standards**: specifications, designs and code are public, and change
  through proposals anyone can read and comment on, the
  [RFCs](/projects/bread-rfcs/).

## Who it is for

- Scientists and researchers who want full control over their lab and
  experimental setups
- Engineers building custom automation and data acquisition systems
- Students learning how automation systems are designed

## Building a system

1. **Start small**: bring up one Slice and its firmware on its own.
2. **Check each part**: test every board on the bench before connecting it to the
   others.
3. **Grow gradually**: add Slices one at a time.
4. **Follow the standard**: a board that meets BREADS works with the rest.
5. **Write it down**: record how the system is wired and configured.

Each board's page under [Hardware](/hardware/) has its specifications, design
files and documentation.

## Questions

**What does FEAST stand for?**
Flexible and Expandable Automation System Technology.

**Is FEAST open source?**
Yes. Specifications, hardware designs, firmware and software are developed in
public repositories. Licenses are set per repository.

To take part, see [Contributing](/contributing/).

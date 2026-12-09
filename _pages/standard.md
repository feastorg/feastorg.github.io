---
layout: default
title: Standard
permalink: /standard/
nav_order: 4
has_children: true
has_toc: false
---

# The BREADS standard

BREADS defines how compatible parts fit together mechanically, electrically and
logically: the Slice bus and its connectors, power, addressing, the manifests
each board carries, and what its firmware does. Every board in the
[hardware registry]({{ '/hardware/' | relative_url }}) is checked against it in
its own CI.

- [BREADS specifications]({{ '/projects/bread-infra/' | relative_url }}): the standard as it stands. Start with terminology.
- [RFCs]({{ '/projects/bread-rfcs/' | relative_url }}): proposed changes, reviewed before they reach the specifications.

{: .note }
RFC 0001, Slice Interface 2, is a draft under review. The specifications do not
change until it is accepted.

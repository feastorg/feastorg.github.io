---
layout: default
title: Home
nav_order: 1
description: "FEAST is an open framework of hardware, firmware and software for modular automation, built around BREAD: Slices on a shared bus."
redirect_from:
  - /projects/
  - /roadmap/
---

{%- assign hw = site.data.hardware -%}
{%- assign boards = hw.boards | default: empty -%}
{%- assign slices = boards | where: "kind", "slice" -%}
{%- assign loaves = boards | where: "kind", "loaf" -%}
{%- assign grains = boards | where: "kind", "grain" -%}

<section class="home-hero">
  <h1>Modular open hardware for automation</h1>
  <p>FEAST is an open framework of hardware, firmware and software. Its core is
  BREAD: capability boards called Slices plug into a backplane called a Loaf and
  share one bus, so a device grows one board at a time.</p>
  <p class="home-hero__actions">
    <a class="btn btn-primary" href="{{ '/hardware/' | relative_url }}">Browse {{ boards.size }} boards</a>
    <a class="btn" href="{{ '/standard/' | relative_url }}">Read the standard</a>
  </p>
  {%- assign hero = "Slice_DCMT,Slice_THRM_31856,Slice_RLAY,Slice_AQDO,Slice_SOLR" | split: "," %}
  <figure class="home-stack">
    <div class="home-stack__boards">
    {%- for r in hero %}{% assign b = boards | where: "repo", r | first %}{% if b.thumb %}
      <a href="{{ b.url | relative_url }}" title="{{ b.name }}"><img src="{{ b.thumb | relative_url }}" alt="{{ b.name }} ({{ b.repo }}), top of the board"></a>
    {%- endif %}{% endfor %}
    </div>
    <div class="home-stack__loaf"><span>Loaf · backplane</span><span>Slice bus · 10-pin</span><span>CRUMBS messages</span></div>
    <figcaption>{% for r in hero %}{% assign b = boards | where: "repo", r | first %}{{ b.name }}{% unless forloop.last %}, {% endunless %}{% endfor %}: five Slices as their own CI renders them, drawn on one Loaf.</figcaption>
  </figure>
</section>

{: .warning }
FEAST is in early development. Specifications, hardware, firmware and documentation may change at any time.

## A BREAD is built from three kinds of part

<div class="home-kinds">
  <a href="{{ '/hardware/' | relative_url }}#slice"><strong>Slices <span>{{ slices.size }}</span></strong>Capability modules: sensing, actuation, power, interface. Each is one board with its own firmware, docs and CI.</a>
  <a href="{{ '/hardware/' | relative_url }}#loaf"><strong>Loaves <span>{{ loaves.size }}</span></strong>Backplanes and controllers that hold Slices and carry power and the bus between them.</a>
  <a href="{{ '/hardware/' | relative_url }}#grain"><strong>Grains <span>{{ grains.size }}</span></strong>Shields, cards and adapters used in or beside a BREAD.</a>
</div>

## Some of the Slices

{%- assign featured = "actuation,sensing,power,interface" | split: "," %}
<div class="hw-grid">
{%- for cat in featured %}{% assign in_cat = slices | where: "category", cat %}{% for b in in_cat limit: 2 %}{% include hardware_card.html board=b %}{% endfor %}{% endfor %}
</div>

[All {{ boards.size }} boards]({{ '/hardware/' | relative_url }})

<div class="home-columns">
<div markdown="1">

## Firmware & software

What runs on a Slice and what talks to it.

{% include project_list.html projects=site.data.projects.software %}

</div>
<div markdown="1">

## Design tools

Libraries and kits the boards are made with.

{% include project_list.html projects=site.data.projects.tools %}

</div>
</div>

## The BREADS standard

How compatible parts fit together mechanically, electrically and logically.
Start with the [specifications]({{ '/projects/bread-infra/' | relative_url }}),
or read the [RFCs]({{ '/projects/bread-rfcs/' | relative_url }}) for what is
being proposed. RFC 0001, Slice Interface 2, is a draft.

## News

<ul class="home-news">
{%- for post in site.posts limit: 4 %}
  <li><time datetime="{{ post.date | date: '%Y-%m-%d' }}">{{ post.date | date: "%Y-%m-%d" }}</time> <a href="{{ post.url | relative_url }}">{{ post.title }}</a></li>
{%- endfor %}
</ul>

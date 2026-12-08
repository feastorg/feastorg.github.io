---
layout: default
title: Hardware
parent: Projects
nav_order: 1
permalink: /hardware/
redirect_from:
  - /slices/
  - /slices/actuation/
  - /slices/sensing/
  - /slices/integrated/
  - /slices/power/
  - /slices/interface/
  - /slices/template/
  - /slices/prototype/
  - /loaves/
  - /grains/
  - /grains/shield/
  - /grains/card/
  - /grains/adapter/
  - /grains/module/
---

# Hardware

Every Slice, Loaf and Grain in the organization, read from each repository's
`slice.yaml`, `loaf.yaml` or `grain.yaml`. Pictures are the board's own CI renders.

{% assign hw = site.data.hardware %}
{% if hw and hw.boards.size > 0 %}

<p class="hw-meta">{{ hw.total }} boards · generated {{ hw.generated | slice: 0, 10 }}</p>

<div class="hw-filter" role="group" aria-label="Filter by kind">
  <button type="button" data-kind="all" aria-pressed="true">All <span>{{ hw.total }}</span></button>
  {%- assign kinds = "slice:Slices,loaf:Loaves,grain:Grains" | split: "," -%}
  {%- for k in kinds -%}
    {%- assign pair = k | split: ":" -%}
    {%- assign n = hw.boards | where: "kind", pair[0] | size -%}
    <button type="button" data-kind="{{ pair[0] }}" aria-pressed="false">{{ pair[1] }} <span>{{ n }}</span></button>
  {%- endfor %}
</div>

<div class="hw-grid" id="hw-grid">
{%- for b in hw.boards %}{% include hardware_card.html board=b %}{% endfor %}
</div>

<script>
{
  const buttons = [...document.querySelectorAll('.hw-filter button')];
  const cards = [...document.querySelectorAll('#hw-grid .hw-card')];
  buttons.forEach((btn) => btn.addEventListener('click', () => {
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    cards.forEach((c) => { c.hidden = !(btn.dataset.kind === 'all' || c.dataset.kind === btn.dataset.kind); });
  }));
}
</script>

{% else %}

{: .warning }
The hardware index has not been generated. Run `python3 scripts/generate_hardware_index.py` before building.

{% endif %}

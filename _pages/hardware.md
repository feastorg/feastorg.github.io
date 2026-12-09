---
layout: default
title: Hardware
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
nav_order: 2
---

# Hardware

Every Slice, Loaf and Grain in the organization, read from each repository's
`slice.yaml`, `loaf.yaml` or `grain.yaml`. Pictures are the board's own CI renders.

{% assign hw = site.data.hardware %}
{% if hw and hw.boards.size > 0 %}

{%- assign by_status = hw.boards | group_by: "status" | sort: "size" | reverse %}
<p class="hw-meta">{{ hw.total }} boards:
{%- for g in by_status %} {{ g.size }} {{ g.name }}{% unless forloop.last %},{% endunless %}{% endfor %}.
Updated {{ hw.generated | slice: 0, 10 }}.</p>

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
  const show = (kind) => {
    const btn = buttons.find((b) => b.dataset.kind === kind) || buttons[0];
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    cards.forEach((c) => { c.hidden = !(btn.dataset.kind === 'all' || c.dataset.kind === btn.dataset.kind); });
  };
  // #slice, #loaf or #grain in the URL opens the page filtered.
  buttons.forEach((btn) => btn.addEventListener('click', () => {
    history.replaceState(null, '', btn.dataset.kind === 'all' ? location.pathname : '#' + btn.dataset.kind);
    show(btn.dataset.kind);
  }));
  window.addEventListener('hashchange', () => show(location.hash.slice(1)));
  show(location.hash.slice(1));
}
</script>

{% else %}

{: .warning }
The hardware index has not been generated. Run `python3 scripts/generate_hardware_index.py` before building.

{% endif %}

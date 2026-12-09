---
layout: default
permalink: /posts/
title: News
nav_order: 6
---

Below are our posts and announcements.

{% for post in site.posts %}

- [{{ post.title }}]({{ post.url }}) — {{ post.date | date: "%Y-%m-%d" }}

{% endfor %}

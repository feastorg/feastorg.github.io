# One page per protokit item in _data/protokit.json, at /projects/protokit/<item>/,
# laid out by _layouts/kit_item.html, and a card for each on protokit's own page
# (_layouts/kit_index.html). scripts/generate_protokit_items.py writes the data;
# without it there are no item pages and protokit's page stays as imported.
module Feast
  class KitPage < Jekyll::PageWithoutAFile
    def initialize(site, item)
      super(site, site.source, File.join("projects", "protokit", item["name"]), "index.html")
      data.merge!(
        "layout" => "kit_item",
        "title" => item["name"],
        "description" => item["summary"],
        "item" => item,
        "nav_exclude" => true,
        "search_exclude" => false
      )
    end
  end

  class KitPages < Jekyll::Generator
    safe true
    priority :low

    def generate(site)
      items = (site.data["protokit"] || {})["items"] || []
      return if items.empty?

      items.each { |i| site.pages << KitPage.new(site, i) }
      index = site.pages.find { |p| p.url == "/projects/protokit/" }
      index.data["layout"] = "kit_index" if index
    end
  end
end

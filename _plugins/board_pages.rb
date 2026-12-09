# One page per board in _data/hardware.json, at /hardware/<repo>/, laid out by
# _layouts/board.html. scripts/generate_hardware_index.py writes the data.
module Feast
  class BoardPage < Jekyll::PageWithoutAFile
    def initialize(site, board)
      super(site, site.source, File.join("hardware", board["repo"]), "index.html")
      data.merge!(
        "layout" => "board",
        "title" => board["name"],
        "description" => board["summary"],
        "board" => board,
        "nav_exclude" => true,
        "search_exclude" => false
      )
    end
  end

  class BoardPages < Jekyll::Generator
    safe true
    priority :low

    def generate(site)
      boards = (site.data["hardware"] || {})["boards"] || []
      boards.each { |b| site.pages << BoardPage.new(site, b) }
    end
  end
end

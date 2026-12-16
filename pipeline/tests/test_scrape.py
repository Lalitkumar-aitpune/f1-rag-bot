from scrape import clean_text, parse_article

HTML = """
<html><body><div class="mw-parser-output">
  <p>Monza is a historic race circuit located near the city of Monza, Italy.<sup class="reference">[1]</sup></p>
  <table><tr><td>infobox noise that should never be scraped into the text</td></tr></table>
  <div class="mw-heading mw-heading2"><h2>History</h2><span class="mw-editsection">[edit]</span></div>
  <p>The circuit was built in 1922 and is nicknamed the Temple of Speed by fans.[2]</p>
  <ul><li>The track hosted the first Italian Grand Prix in the year 1921 at Brescia.</li></ul>
  <div class="mw-heading mw-heading2"><h2>References</h2></div>
  <p>This reference paragraph must be skipped because it is in References section.</p>
</div></body></html>
"""


def test_clean_text_strips_citations():
    assert clean_text("Fast car.[12] Very fast[citation needed] indeed.") == "Fast car. Very fast indeed."


def test_parse_article_sections():
    recs = parse_article(HTML, "Monza_Circuit", "http://x/Monza_Circuit")
    sections = {r["section"]: r for r in recs}
    assert set(sections) == {"Introduction", "History"}
    assert "Monza is a historic race circuit" in sections["Introduction"]["text"]
    assert "[1]" not in sections["Introduction"]["text"]
    assert "infobox noise" not in sections["Introduction"]["text"]
    assert "Temple of Speed" in sections["History"]["text"]
    assert "[2]" not in sections["History"]["text"]
    assert "first Italian Grand Prix" in sections["History"]["text"]
    assert recs[0]["title"] == "Monza Circuit"


def test_parse_article_without_content_returns_empty():
    assert parse_article("<html></html>", "X", "u") == []

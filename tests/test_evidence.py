from swarmgate.evidence import check_output, extract_numbers, extract_urls


def test_extract():
    text = "see https://example.com/a and 1,250 items, 42.5% done"
    assert extract_urls(text) == ["https://example.com/a"]
    assert extract_numbers(text) == ["1250", "42.5"]


def test_traceable_output_passes():
    inputs = ["Source https://example.com/a reports 1250 signups."]
    rep = check_output("Per https://example.com/a there were 1250 signups.", inputs)
    assert rep.ok


def test_fabrication_detected():
    inputs = ["Source reports 1250 signups."]
    rep = check_output("There were 9999 signups, see https://invented.example/x.", inputs)
    assert not rep.ok
    assert rep.missing_numbers == ["9999"]
    assert rep.missing_urls == ["https://invented.example/x"]
    assert any("fabricated" not in r for r in rep.reasons())  # reasons are factual

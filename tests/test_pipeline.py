import pipeline

PINNED_ID = "UCv4lITEbkA1TKXX2uVnTvtw"


def test_channel_pinned():
    assert pipeline.CONFIG["channel_id"] == PINNED_ID
    assert pipeline.CONFIG["channel_handle"] == "@PastTheLimit123"
    assert pipeline.CONFIG["channel_name"] == "Past The Limit"


def test_space_whatif_is_core_lateagain_occasional():
    assert "space" in pipeline.CONFIG["niche"]["core"]
    assert pipeline.CONFIG["niche"]["core_share_target"] > 0.5
    core_titles = " ".join(t["title"].lower() for t in pipeline.CONFIG["seed_topics"])
    assert "lateagain" not in core_titles and "congress" not in core_titles
    occasional = pipeline.CONFIG["niche"]["occasional_series"][0]
    assert "LateAgain" in occasional["name"] and occasional["share_target"] < 0.5
    # LateAgain feeds must not feed the default (core) trend scan
    assert not any("stock" in u for u in pipeline.CONFIG["rss"])
    assert any("stock" in u for u in pipeline.CONFIG["occasional_rss"])


def test_space_script_and_seo_default():
    s = pipeline.script("What if Earth stopped spinning for one second?")
    assert s["series"] == "core"
    seo = pipeline.seo(s)
    assert "Earth stopped spinning" in seo["title"]
    assert "space" in seo["tags"]


def test_lateagain_occasional_still_honest():
    s = pipeline.script("Congress stock trades filed late — LateAgain data")
    assert s["series"] == "occasional"
    seo = pipeline.seo(s)
    assert "insider" in seo["description"] and "19,055" in seo["title"]


def test_upload_guard_blocks_missing_oauth(monkeypatch):
    for k in ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN", "YT_CHANNEL_ID"]:
        monkeypatch.delenv(k, raising=False)
    try:
        pipeline.upload_guard()
        assert False
    except SystemExit as e:
        assert "BLOCKED" in str(e) and "YT_CLIENT_ID" in str(e)


def test_upload_guard_blocks_channel_mismatch(monkeypatch):
    monkeypatch.setenv("YT_CLIENT_ID", "x")
    monkeypatch.setenv("YT_CLIENT_SECRET", "x")
    monkeypatch.setenv("YT_REFRESH_TOKEN", "x")
    monkeypatch.setenv("YT_CHANNEL_ID", "UCwrongchannel")
    try:
        pipeline.upload_guard()
        assert False
    except SystemExit as e:
        assert "mismatch" in str(e) and PINNED_ID in str(e)

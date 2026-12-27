import pipeline
def test_seo_honest():
    s=pipeline.seo({}); assert "insider" in s["description"] and "19,055" in s["title"]
def test_upload_guard_blocks_unpinned():
    try: pipeline.upload_guard(); assert False
    except SystemExit as e: assert "BLOCKED" in str(e)

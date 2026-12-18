import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.logic import research_brief, events_brief, review_repo_or_text, route_job

def test_route():
    assert route_job("SF meetup events") == "events"
    assert route_job("review https://github.com/fetchai/uAgents") == "review"
    assert route_job("Fetch.ai company") == "research"
    print("PASS routing")

def test_events():
    r = events_brief("AI Agents")
    assert r["count"] >= 1 and "data_label" in r
    print("PASS events", r["count"])

def test_review_text():
    r = review_repo_or_text("Built Python React SQL, shipped, led, launched 40% improvement")
    assert r["score"] >= 75, r
    print("PASS review text score", r["score"])

def test_research_live():
    r = research_brief("Fetch.ai")
    assert r["topic"] == "Fetch.ai" and r["summary"]
    print("PASS research live, words:", r["word_count"])

def test_review_github_live():
    r = review_repo_or_text("https://github.com/fetchai/uAgents")
    assert r["type"] == "github_repo" and r["score"] >= 50, r
    print("PASS github review score", r["score"], "stars", r.get("stars"))

if __name__ == "__main__":
    test_route(); test_events(); test_review_text(); test_research_live(); test_review_github_live()
    print("\nALL TESTS PASSED")

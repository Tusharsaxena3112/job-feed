from app import app, create_app
from jobfeed.feed import search

def job(**changes):
    base = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune",
            "experience": "Fresher", "posted_on": "2026-11-01"}
    return dict(base, **changes)

def test_city_matches_any_spelling():
    jobs = [job(city="bangalore")]
    assert search(jobs, city="Bengaluru")[0]["city"] == "Bengaluru"
    assert len(search(jobs, city="BANGALORE")) == 1
    assert search(jobs, city="Pune") == []

def test_role_is_a_case_insensitive_substring():
    jobs = [job(), job(title="Sales Executive")]
    assert [j["title"] for j in search(jobs, role_contains="ANALY")] == ["Data Analyst"]

def test_newest_first():
    jobs = [job(title="Old"), job(title="New", posted_on="2026-11-20")]
    assert [j["title"] for j in search(jobs)] == ["New", "Old"]

def test_senior_copy_does_not_hide_fresher_post():
    jobs = [job(experience="5+ years"), job(experience="Fresher")]
    assert [j["experience"] for j in search(jobs)] == ["Fresher"]

def test_fresher_only_can_be_turned_off():
    jobs = [job(experience="5+ years")]
    assert search(jobs) == []
    assert len(search(jobs, fresher_only=False)) == 1

def test_input_is_not_changed():
    jobs = [job(city="bangalore"), job(title="New", posted_on="2026-11-20")]
    before = [dict(j) for j in jobs]
    search(jobs)
    assert jobs == before

def test_jobs_endpoint():
    response = app.test_client().get("/jobs?city=Pune&q=analyst")
    assert response.status_code == 200
    found = response.get_json()
    assert found
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in found)

def test_blank_filters_are_ignored():
    jobs = [job()]
    assert len(search(jobs, city="  ", role_contains="  ")) == 1

def test_endpoint_with_its_own_data():
    client = create_app([job(city="bangalore")]).test_client()
    assert [j["city"] for j in client.get("/jobs?city=%20").get_json()] == ["Bengaluru"]

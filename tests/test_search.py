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

def numbered_client(count):
    jobs = [job(title=f"Role {n}", posted_on=f"2026-11-{n:02d}") for n in range(1, count + 1)]
    return create_app(jobs).test_client()

def test_pages_split_the_results():
    client = numbered_client(5)
    response = client.get("/jobs?page=2&per_page=2")
    assert [j["title"] for j in response.get_json()] == ["Role 3", "Role 2"]
    expected = {"X-Total-Count": "5", "X-Page": "2", "X-Per-Page": "2",
                "X-Total-Pages": "3", "X-Page-Range": "3-4"}
    assert {name: response.headers[name] for name in expected} == expected
    assert client.get("/jobs?page=3&per_page=2").headers["X-Page-Range"] == "5-5"
    past_end = client.get("/jobs?page=9&per_page=2")
    assert past_end.get_json() == []
    assert "X-Page-Range" not in past_end.headers

def test_without_page_parameters_everything_is_returned():
    assert len(numbered_client(25).get("/jobs").get_json()) == 25
    assert len(numbered_client(25).get("/jobs?page=1").get_json()) == 20

def test_bad_page_parameters_are_rejected():
    client = numbered_client(1)
    for query in ("page=0", "page=abc", "per_page=-1", "per_page="):
        response = client.get(f"/jobs?{query}")
        assert response.status_code == 400, query
        assert "positive" in response.get_json()["error"]

def test_home_page_and_its_files_are_served():
    client = app.test_client()
    for path in ("/", "/static/app.js", "/static/style.css"):
        response = client.get(path)
        assert response.status_code == 200, path
        response.close()

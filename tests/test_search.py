from jobfeed.feed import dedupe, is_fresher, load, min_years, search


def test_min_years_months_and_ranges():
    assert min_years("6 months") == 0
    assert min_years("6 months - 1 year") == 0
    assert min_years("18 months") == 1
    assert min_years("2+ years") == 2
    assert min_years("up to 2 years") == 0
    assert min_years("Fresher") == 0
    assert min_years("") is None
    assert min_years(None) is None
    assert is_fresher({"experience": "6 months"}) is True
    assert is_fresher({"experience": "up to 2 years"}) is True
    assert is_fresher({"experience": "2+ years"}) is False
    assert is_fresher({"experience": ""}) is False


def test_dedupe_preserves_identifying_query_params():
    a = {"company": "Acme", "title": "Analyst", "city": "Pune", "url": "https://x/job?id=123"}
    b = {"company": "Beta", "title": "Engineer", "city": "Pune", "url": "https://x/job?id=456"}
    c = {"company": "Gamma", "title": "Intern", "city": "Delhi", "url": "https://x/job?id=123&utm_source=feed"}
    res = dedupe([a, b, c])
    assert [j["company"] for j in res] == ["Acme", "Beta"]


def test_search_empty_filters_and_city_aliases():
    jobs = [
        {"company": "A", "title": "Data Analyst", "city": "bangalore", "experience": "Fresher", "posted_on": "2026-11-10"},
        {"company": "B", "title": "Data Analyst", "city": "Pune", "experience": "0-1 yrs", "posted_on": "2026-11-12"},
    ]
    assert len(search(jobs, city="", role_contains="")) == 2
    assert len(search(jobs, city="   ", role_contains="   ")) == 2
    res = search(jobs, city="  BENGALURU  ")
    assert len(res) == 1
    assert res[0]["company"] == "A"
    assert res[0]["city"] == "Bengaluru"


def test_search_role_contains_and_fresher_only():
    jobs = [
        {"company": "A", "title": "Senior  Data   Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-15"},
        {"company": "B", "title": "Junior Data Analyst", "city": "Pune", "experience": "1-3 years", "posted_on": "2026-11-10"},
        {"company": "C", "title": "Backend Engineer", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-20"},
    ]
    fresher_res = search(jobs, city="pune", role_contains="data   analyst")
    assert [j["company"] for j in fresher_res] == ["B"]

    all_res = search(jobs, city="pune", role_contains="data analyst", fresher_only=False)
    assert [j["company"] for j in all_res] == ["A", "B"]


def test_search_sorts_newest_first_and_handles_missing_fields():
    jobs = [
        {"company": "Old", "title": "Analyst", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-01"},
        {"company": "MissingDate", "title": "Analyst", "city": "Pune", "experience": "Fresher"},
        {"company": "New", "title": "Analyst", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-25"},
        {"company": "NoExp", "city": "Pune", "posted_on": "2026-11-28"},
    ]
    res = search(jobs, city="Pune", role_contains="analyst")
    assert [j["company"] for j in res] == ["New", "Old", "MissingDate"]


def test_search_real_data_dedupes_and_sorts():
    jobs = load("data/jobs.json")
    res = search(jobs, city="Pune", role_contains="analyst")
    assert len(res) > 0
    assert all(j["city"] == "Pune" for j in res)
    assert all("analyst" in j["title"].lower() for j in res)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)


def test_senior_post_does_not_hide_fresher_post():
    from jobfeed.feed import fresher_feed

    jobs = [
        {"company": "Orbit Retail", "title": "Backend Engineer", "city": "Delhi", "experience": "5+ years", "url": "https://x/1"},
        {"company": "Orbit Retail", "title": "Backend Engineer", "city": "Delhi", "experience": "Fresher", "url": "https://x/2"},
    ]
    res = fresher_feed(jobs)
    assert len(res) == 1
    assert res[0]["experience"] == "Fresher"
    assert res[0]["city"] == "New Delhi"

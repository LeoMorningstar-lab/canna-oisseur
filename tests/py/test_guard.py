from build.guard import floor_problems


def data(counts):
    strains = []
    for state, n in counts.items():
        strains += [{"key": f"{state}{i}", "states": [state]} for i in range(n)]
    return {"strains": strains}


def test_normal_build_passes():
    assert floor_problems(data({"nv": 500, "ca": 500}), data({"nv": 490, "ca": 520})) == []


def test_total_drop_over_20_percent_fails():
    assert floor_problems(data({"nv": 500, "ca": 500}), data({"nv": 300, "ca": 400}))


def test_losing_a_big_state_fails_even_if_total_holds():
    problems = floor_problems(data({"nv": 500, "ca": 2000}), data({"ca": 2100}))
    assert any("nv" in p for p in problems)


def test_small_state_changes_are_ignored():
    assert floor_problems(data({"nv": 50, "ca": 1000}), data({"ca": 1000})) == []


def test_no_previous_data_passes():
    assert floor_problems(None, data({"ca": 10})) == []


def terp_data(counts):
    strains = []
    for state, n in counts.items():
        strains += [{"key": f"{state}{i}", "states": [state], "terpStates": [state]} for i in range(n)]
    return {"strains": strains}


def test_losing_a_states_terpenes_fails_even_if_strains_remain():
    previous = terp_data({"ct": 600})
    current = {"strains": [{"key": f"ct{i}", "states": ["ct"], "terpStates": []} for i in range(600)]}
    problems = floor_problems(previous, current)
    assert any("terpene" in p and "ct" in p for p in problems)


def test_a_dated_exception_lets_one_state_shrink(tmp_path):
    from build.guard import load_exceptions
    path = tmp_path / "floor-exceptions.csv"
    path.write_text("state,until,reason\nct,2026-12-20,name cleanup\nnv,2026-12-01,expired\n", encoding="utf-8")
    allowed = load_exceptions(str(path), today="2026-12-19")
    assert allowed == {"ct"}
    assert floor_problems(data({"ct": 1000, "nv": 1000}), data({"ct": 300, "nv": 1000}), allowed) == []
    assert floor_problems(data({"ct": 1000, "nv": 1000}), data({"ct": 1000, "nv": 300}), allowed)

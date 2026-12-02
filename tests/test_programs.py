"""Programs lifecycle tests: create, publish, re-publish, missing fields."""


def _program_payload(**overrides) -> dict:
    """Build a valid program creation payload with optional overrides."""
    payload = {
        "code": "prg_test_1",
        "title": "Тестовая программа",
        "description": "Описание",
        "age_min": 6,
        "age_max": 10,
        "duration_minutes": 60,
        "scenario": "Сценарий",
        "tree_type": "сосна",
        "craft_type": "резьба",
        "required_tools": "лобзик",
        "safety_instructions": "Очки",
    }
    payload.update(overrides)
    return payload


def test_publish_lifecycle(client, auth_headers):
    """Draft is created, then published: status transitions correctly."""
    created = client.post("/api/v1/programs", json=_program_payload(), headers=auth_headers)
    assert created.status_code == 201
    program = created.json()
    assert program["status"] == "черновик"

    published = client.put(
        f"/api/v1/programs/{program['id']}/publish", headers=auth_headers
    )
    assert published.status_code == 200
    assert published.json()["status"] == "опубликована"


def test_publish_twice_conflict(client, auth_headers):
    """Publishing an already published program returns 409."""
    created = client.post("/api/v1/programs", json=_program_payload(code="prg_test_2"), headers=auth_headers)
    program_id = created.json()["id"]

    first = client.put(f"/api/v1/programs/{program_id}/publish", headers=auth_headers)
    assert first.status_code == 200

    second = client.put(f"/api/v1/programs/{program_id}/publish", headers=auth_headers)
    assert second.status_code == 409


def test_publish_missing_fields_bad_request(client, auth_headers):
    """Publishing with empty required fields returns 400 and lists them."""
    payload = _program_payload(
        code="prg_test_3",
        description="",
        scenario="",
        safety_instructions="",
    )
    created = client.post("/api/v1/programs", json=payload, headers=auth_headers)
    program_id = created.json()["id"]

    resp = client.put(f"/api/v1/programs/{program_id}/publish", headers=auth_headers)
    assert resp.status_code == 400
    assert set(resp.json()["detail"]["missing_fields"]) == {
        "description",
        "scenario",
        "safety_instructions",
    }

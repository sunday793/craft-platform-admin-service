"""Materials tests: attach to published program, reject drafts."""


def _create_program(client, auth_headers, code: str, publish: bool) -> str:
    """Helper: create a program and optionally publish it."""
    payload = {
        "code": code,
        "title": "Программа",
        "description": "Описание",
        "age_min": 6,
        "age_max": 10,
        "duration_minutes": 60,
        "scenario": "Сценарий",
        "safety_instructions": "Очки",
    }
    resp = client.post("/api/v1/programs", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    program_id = resp.json()["id"]
    if publish:
        assert (
            client.put(
                f"/api/v1/programs/{program_id}/publish", headers=auth_headers
            ).status_code
            == 200
        )
    return program_id


def test_material_to_draft_conflict(client, auth_headers):
    """Attaching a material to a draft program returns 409."""
    program_id = _create_program(client, auth_headers, "prg_mat_draft", publish=False)
    resp = client.post(
        "/api/v1/materials",
        json={
            "program_id": program_id,
            "name": "Презентация",
            "material_type": "презентация",
            "url": "https://example.com/pres.pptx",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 409


def test_material_to_published_success(client, auth_headers):
    """Attaching a material to a published program returns 201."""
    program_id = _create_program(client, auth_headers, "prg_mat_ok", publish=True)
    resp = client.post(
        "/api/v1/materials",
        json={
            "program_id": program_id,
            "name": "Видео",
            "material_type": "видео",
            "url": "https://example.com/v.mp4",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    
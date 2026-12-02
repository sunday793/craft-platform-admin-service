"""RBAC tests: non-admin users get 403 on admin endpoints."""


def test_non_admin_forbidden(client, specialist_token):
    """A specialist cannot create programs (403)."""
    resp = client.post(
        "/api/v1/programs",
        json={
            "code": "prg_rbac",
            "title": "X",
            "age_min": 6,
            "age_max": 10,
            "duration_minutes": 60,
        },
        headers={"Authorization": f"Bearer {specialist_token}"},
    )
    assert resp.status_code == 403


def test_stats_forbidden_for_non_admin(client, specialist_token):
    """A specialist cannot read stats (403)."""
    resp = client.get(
        "/api/v1/stats/overview",
        headers={"Authorization": f"Bearer {specialist_token}"},
    )
    assert resp.status_code == 403
    
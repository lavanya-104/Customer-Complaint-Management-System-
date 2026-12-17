
def test_ai_analyze_endpoint(client, admin_headers):
    payload = {
        "text": "The glass table was delivered completely shattered into pieces. This is terrible service."
    }
    res = client.post("/api/ai/analyze", json=payload, headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert "category" in data
    assert "priority" in data
    assert "sentiment" in data
    assert data["priority"] in ["High", "Urgent", "Medium", "Low"]


def test_internal_notes_lifecycle(client, admin_headers, customer_headers):
    # Customer creates a complaint
    c_res = client.post(
        "/api/complaints",
        json={"category": "Quality Issue", "description": "The stitching on the velvet cushion came undone after 2 days."},
        headers=customer_headers
    )
    complaint_id = c_res.json()["id"]

    # Customer tries to add internal note -> 403 Forbidden
    cust_note_res = client.post(
        f"/api/complaints/{complaint_id}/notes",
        json={"note": "Customer trying to add internal note."},
        headers=customer_headers
    )
    assert cust_note_res.status_code == 403

    # Admin adds internal note -> 200 or 201
    admin_note_res = client.post(
        f"/api/complaints/{complaint_id}/notes",
        json={"note": "Contacted logistics warehouse for batch quality inspection."},
        headers=admin_headers
    )
    assert admin_note_res.status_code in [200, 201]
    note_data = admin_note_res.json()
    assert "batch quality inspection" in note_data["note"]

    # Admin gets notes
    get_notes = client.get(f"/api/complaints/{complaint_id}/notes", headers=admin_headers)
    assert get_notes.status_code == 200
    assert len(get_notes.json()) >= 1

    # Customer tries to get notes -> 403 Forbidden
    cust_get_notes = client.get(f"/api/complaints/{complaint_id}/notes", headers=customer_headers)
    assert cust_get_notes.status_code == 403


def test_ai_recommendation_and_similar_cases(client, admin_headers, customer_headers):
    # Create complaint
    c_res = client.post(
        "/api/complaints",
        json={"category": "Delivery Issue", "description": "Package arrived 10 days late and courier was unresponsive."},
        headers=customer_headers
    )
    complaint_id = c_res.json()["id"]

    # Admin checks similar cases
    sim_res = client.get(f"/api/complaints/{complaint_id}/similar", headers=admin_headers)
    assert sim_res.status_code == 200
    assert isinstance(sim_res.json(), list)

    # Admin checks recommendation
    rec_res = client.get(f"/api/complaints/{complaint_id}/recommendation", headers=admin_headers)
    assert rec_res.status_code == 200
    rec_data = rec_res.json()
    assert "recommended_action" in rec_data or "recommendedAction" in rec_data

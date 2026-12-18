def create_flow(client):
    process = client.post("/api/processes", json={"name":"Purchase Flow"}).get_json()
    pid = process["id"]
    first = client.post(f"/api/processes/{pid}/activities",
        json={"name":"Submit","activity_type":"task"}).get_json()
    second = client.post(f"/api/processes/{pid}/activities",
        json={"name":"Approve","activity_type":"approval"}).get_json()
    third = client.post(f"/api/processes/{pid}/activities",
        json={"name":"Create Order","activity_type":"output"}).get_json()
    d1 = client.post(f"/api/processes/{pid}/dependencies",
        json={"predecessor_id":first["id"],"successor_id":second["id"]}).get_json()
    d2 = client.post(f"/api/processes/{pid}/dependencies",
        json={"predecessor_id":second["id"],"successor_id":third["id"]}).get_json()
    return pid, first, second, third, d1, d2

def test_edit_dependency_and_reject_cycle(client):
    pid, first, second, third, d1, d2 = create_flow(client)
    result = client.patch(f"/api/processes/{pid}/dependencies/{d2['dependency_id']}",
        json={"predecessor_id":first["id"],"successor_id":third["id"]})
    assert result.status_code == 200
    cycle = client.patch(f"/api/processes/{pid}/dependencies/{d1['dependency_id']}",
        json={"predecessor_id":third["id"],"successor_id":first["id"]})
    assert cycle.status_code == 409

def test_process_activity_and_scenario_delete(client):
    pid, first, second, third, d1, d2 = create_flow(client)
    scenario = client.post(f"/api/processes/{pid}/scenarios",
        json={"name":"Skip approval","changes":[{"target_type":"activity","target_id":second["id"],"change_type":"skip","new_value":True}]}).get_json()
    assert client.patch(f"/api/processes/{pid}/scenarios/{scenario['id']}",
        json={"name":"Skip manager","description":"Updated scenario"}).status_code == 200
    assert client.delete(f"/api/processes/{pid}/scenarios/{scenario['id']}").status_code == 200
    assert client.delete(f"/api/processes/{pid}/activities/{third['id']}").status_code == 200
    assert client.delete(f"/api/processes/{pid}").status_code == 200

def test_graph_and_csv_pages(client):
    pid, first, second, third, d1, d2 = create_flow(client)
    graph_page = client.get(f"/processes/{pid}/graph")
    assert graph_page.status_code == 200
    assert b"<svg" in graph_page.data
    report = client.get(f"/processes/{pid}/report.csv")
    assert report.status_code == 200
    assert b"Direct downstream" in report.data

def test_start_end_and_admin_page(client):
    pid, first, second, third, d1, d2 = create_flow(client)
    result = client.put(f"/api/processes/{pid}/endpoints",
        json={"start_activity_id":first["id"],"end_activity_id":third["id"]})
    assert result.status_code == 200
    assert client.get("/admin").status_code == 200
    assert client.get("/api/admin/errors").status_code == 200


def test_process_activity_crud_json_export_and_graph_highlight(client):
    process = client.post("/api/processes", json={
        "name": "Expense Approval", "description": "Expense workflow"
    }).get_json()
    pid = process["id"]

    first = client.post(f"/api/processes/{pid}/activities", json={
        "name": "Submit Expense", "activity_type": "task"
    }).get_json()
    second = client.post(f"/api/processes/{pid}/activities", json={
        "name": "Manager Review", "activity_type": "approval"
    }).get_json()
    third = client.post(f"/api/processes/{pid}/activities", json={
        "name": "Pay Expense", "activity_type": "output"
    }).get_json()

    assert client.patch(f"/api/processes/{pid}", json={
        "name": "Updated Expense Approval", "description": "Updated description"
    }).status_code == 200
    assert client.patch(f"/api/processes/{pid}/activities/{second['id']}", json={
        "name": "Finance Review", "activity_type": "approval", "description": "Review expense"
    }).status_code == 200

    d1 = client.post(f"/api/processes/{pid}/dependencies", json={
        "predecessor_id": first["id"], "successor_id": second["id"]
    }).get_json()
    d2 = client.post(f"/api/processes/{pid}/dependencies", json={
        "predecessor_id": second["id"], "successor_id": third["id"]
    }).get_json()
    assert client.put(f"/api/processes/{pid}/endpoints", json={
        "start_activity_id": first["id"], "end_activity_id": third["id"]
    }).status_code == 200

    exported = client.get(f"/api/processes/{pid}/export")
    assert exported.status_code == 200
    assert exported.get_json()["process"]["start_activity_key"]

    highlighted = client.get(f"/processes/{pid}/graph?activity_id={first['id']}")
    assert highlighted.status_code == 200
    assert b"Downstream activities are highlighted" in highlighted.data

    assert client.delete(f"/api/processes/{pid}/dependencies/{d1['dependency_id']}").status_code == 200
    assert client.delete(f"/api/processes/{pid}/activities/{second['id']}").status_code == 200


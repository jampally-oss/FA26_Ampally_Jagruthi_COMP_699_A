from process_simulator import repository as repo

def export_process(path, pid):
    process = repo.process(path, pid)
    if not process:
        raise LookupError("Process not found.")
    activities = repo.activities(path, pid)
    keymap = {a["id"]: f"activity_{a['id']}" for a in activities}
    process_data = {"name": process["name"], "description": process["description"]}
    if process.get("start_activity_id") in keymap:
        process_data["start_activity_key"] = keymap[process["start_activity_id"]]
    if process.get("end_activity_id") in keymap:
        process_data["end_activity_key"] = keymap[process["end_activity_id"]]
    return {
        "process": process_data,
        "activities": [
            {"key": keymap[a["id"]], "name": a["name"], "description": a["description"],
             "activity_type": a["activity_type"],
             "condition_expression": a.get("condition_expression", "")}
            for a in activities
        ],
        "dependencies": [
            {"from": keymap[d["predecessor_id"]], "to": keymap[d["successor_id"]],
             "condition_expression": d.get("condition_expression", "")}
            for d in repo.dependencies(path, pid)
        ]
    }

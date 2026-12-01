import json
import networkx as nx
from process_simulator import repository as repo

def _enabled(value):
    if value is None or value == "":
        return True
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() not in {"false", "0", "no", "off", "disabled"}

def simulate(path, pid, scenario_id=None):
    process = repo.process(path, pid)
    if not process:
        raise LookupError("Process not found.")
    activities = repo.activities(path, pid)
    dependencies = repo.dependencies(path, pid)
    activity_map = {a["id"]: dict(a) for a in activities}
    graph = nx.DiGraph()
    graph.add_nodes_from(activity_map)
    for dep in dependencies:
        graph.add_edge(dep["predecessor_id"], dep["successor_id"],
                        condition=dep.get("condition_expression", ""), dependency_id=dep["id"])
    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Cannot simulate a process with circular dependencies.")

    changed = {}
    removed_edges = set()
    added_edges = []
    if scenario_id is not None:
        scenario = repo.scenario(path, scenario_id)
        if not scenario or scenario["process_id"] != pid:
            raise LookupError("Scenario not found for this process.")
        for change in scenario["changes"]:
            value = json.loads(change["new_value"])
            target_type = change["target_type"]
            target_id = change["target_id"]
            change_type = change["change_type"]
            if target_type == "activity" and target_id in activity_map:
                changed.setdefault(target_id, {})
                if change_type == "skip":
                    changed[target_id]["skip"] = _enabled(value)
                elif change_type == "rename":
                    changed[target_id]["name"] = str(value)
                elif change_type == "condition":
                    changed[target_id]["condition"] = str(value)
            elif target_type == "dependency":
                dep = next((d for d in dependencies if d["id"] == target_id), None)
                if change_type == "remove" and dep:
                    removed_edges.add((dep["predecessor_id"], dep["successor_id"]))
                elif change_type == "condition" and dep:
                    graph[dep["predecessor_id"]][dep["successor_id"]]["condition"] = str(value)
                elif change_type == "add":
                    if not isinstance(value, dict) or "from" not in value or "to" not in value:
                        raise ValueError("Adding a dependency requires a JSON value with from and to activity IDs.")
                    added_edges.append((int(value["from"]), int(value["to"])))

    for source, target in removed_edges:
        if graph.has_edge(source, target):
            graph.remove_edge(source, target)
    for source, target in added_edges:
        if source not in graph or target not in graph or source == target:
            raise ValueError("The new dependency must connect two different activities in this process.")
        graph.add_edge(source, target, condition="")
    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("This scenario creates a circular dependency and cannot be simulated.")

    start_id = process.get("start_activity_id")
    starts = [start_id] if start_id in graph else [node for node in graph if graph.in_degree(node) == 0]
    executed = set()
    queue = list(starts)
    while queue:
        node = queue.pop(0)
        if node in executed or changed.get(node, {}).get("skip") is True:
            continue
        condition = changed.get(node, {}).get("condition", activity_map[node].get("condition_expression", ""))
        if not _enabled(condition):
            continue
        executed.add(node)
        if process.get("end_activity_id") == node:
            continue
        for successor in graph.successors(node):
            edge_condition = graph[node][successor].get("condition", "")
            if _enabled(edge_condition):
                queue.append(successor)

    modified_activities = {key: dict(value) for key, value in activity_map.items()}
    for activity_id, updates in changed.items():
        if "name" in updates:
            modified_activities[activity_id]["name"] = updates["name"]

    ordered_ids = [node for node in nx.topological_sort(graph) if node in executed]
    executed_activities = [modified_activities[node] for node in ordered_ids]
    skipped_activities = [modified_activities[node] for node in sorted(set(activity_map) - executed)]
    outputs = [modified_activities[node] for node in ordered_ids
               if modified_activities[node]["activity_type"] == "output"]
    return {
        "process": process,
        "scenario": repo.scenario(path, scenario_id) if scenario_id else None,
        "executed_activities": executed_activities,
        "skipped_activities": skipped_activities,
        "execution_order": executed_activities,
        "final_outputs": outputs
    }

def compare(path, pid, sid):
    original = simulate(path, pid)
    modified = simulate(path, pid, sid)
    old = {a["id"] for a in original["executed_activities"]}
    new = {a["id"] for a in modified["executed_activities"]}
    original_map = {a["id"]: a for a in original["executed_activities"]}
    modified_map = {a["id"]: a for a in modified["executed_activities"]}
    all_activities = {a["id"]: a for a in repo.activities(path, pid)}
    return {
        "original": original,
        "modified": modified,
        "executed_in_original_but_skipped": [all_activities[i] for i in sorted(old-new)],
        "newly_executed_in_modified": [modified_map[i] for i in sorted(new-old)],
        "original_outputs": original["final_outputs"],
        "modified_outputs": modified["final_outputs"]
    }

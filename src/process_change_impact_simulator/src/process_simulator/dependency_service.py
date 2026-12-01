from process_simulator import repository as repo
from process_simulator.graph import graph, check_acyclic

class DependencyError(ValueError):
    pass

def validate_edge(path, pid, predecessor_id, successor_id, ignore_dependency_id=None):
    if not repo.process(path, pid):
        raise LookupError("Process not found.")
    g = graph(path, pid)
    if predecessor_id not in g or successor_id not in g:
        raise LookupError("Both activities must exist in this process.")
    if predecessor_id == successor_id:
        raise DependencyError("An activity cannot depend on itself.")
    if g.has_edge(predecessor_id, successor_id):
        if ignore_dependency_id is None:
            raise DependencyError("This dependency already exists.")
        current = next((d for d in repo.dependencies(path, pid) if d["id"] == ignore_dependency_id), None)
        if not current or (current["predecessor_id"], current["successor_id"]) != (predecessor_id, successor_id):
            raise DependencyError("This dependency already exists.")
    if ignore_dependency_id is not None:
        current = next((d for d in repo.dependencies(path, pid) if d["id"] == ignore_dependency_id), None)
        if current:
            g.remove_edge(current["predecessor_id"], current["successor_id"])
    g.add_edge(predecessor_id, successor_id)
    try:
        check_acyclic(g)
    except ValueError as exc:
        raise DependencyError(str(exc)) from exc

def add_dependency(path, pid, predecessor_id, successor_id, condition=""):
    validate_edge(path, pid, predecessor_id, successor_id)
    did = repo.add_dependency(path, pid, predecessor_id, successor_id, condition)
    return {"dependency_id": did, "status": "created"}

def edit_dependency(path, pid, did, predecessor_id, successor_id, condition=""):
    current = next((d for d in repo.dependencies(path, pid) if d["id"] == did), None)
    if not current:
        raise LookupError("Dependency not found.")
    validate_edge(path, pid, predecessor_id, successor_id, did)
    if not repo.update_dependency(path, pid, did, predecessor_id, successor_id, condition):
        raise LookupError("Dependency not found.")
    return {"dependency_id": did, "status": "updated"}

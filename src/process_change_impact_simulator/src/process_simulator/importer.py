import networkx as nx
from process_simulator import repository as repo
from process_simulator.database import connect
from process_simulator.validators import ACTIVITY_TYPES

def validate(doc):
    errors=[]
    if not isinstance(doc,dict):
        return ["JSON root must be an object."]
    process=doc.get("process")
    activities=doc.get("activities")
    dependencies=doc.get("dependencies")
    if not isinstance(process,dict) or not isinstance(process.get("name"),str) or not process["name"].strip():
        errors.append("process.name is required.")
    if not isinstance(activities,list):
        errors.append("activities must be a list.")
    if not isinstance(dependencies,list):
        errors.append("dependencies must be a list.")
    if errors:
        return errors
    keys=set()
    graph=nx.DiGraph()
    for index,activity in enumerate(activities):
        if not isinstance(activity,dict) or not isinstance(activity.get("key"),str) or not activity.get("key","").strip() or not isinstance(activity.get("name"),str) or not activity.get("name","").strip():
            errors.append(f"activities[{index}] requires key and name.")
            continue
        if activity["key"] in keys:
            errors.append("Duplicate activity key: "+activity["key"])
        keys.add(activity["key"])
        if not isinstance(activity.get("activity_type","task"), str) or activity.get("activity_type","task") not in ACTIVITY_TYPES:
            errors.append(f"activities[{index}].activity_type is invalid.")
        for field in ('description','condition_expression'):
            if not isinstance(activity.get(field,''),str): errors.append(f'activities[{index}].{field} must be text.')
    if not isinstance(process.get('description',''),str): errors.append('Process description must be text.')
    for field in ('start_activity_key','end_activity_key'):
        value=process.get(field)
        if value is not None and (not isinstance(value,str) or value not in keys): errors.append(f'process.{field} must reference an activity.')
    graph.add_nodes_from(keys)
    for index,dependency in enumerate(dependencies):
        if not isinstance(dependency,dict) or not isinstance(dependency.get("from"),str) or not isinstance(dependency.get("to"),str) or dependency.get("from") not in keys or dependency.get("to") not in keys:
            errors.append(f"dependencies[{index}] must reference existing activity keys.")
        else:
            if graph.has_edge(dependency['from'],dependency['to']): errors.append('Duplicate dependency.')
            if not isinstance(dependency.get('condition_expression',''),str): errors.append('Dependency condition must be text.')
            graph.add_edge(dependency["from"],dependency["to"])
    if not errors and not nx.is_directed_acyclic_graph(graph):
        errors.append("Circular dependencies are not allowed.")
    return errors

def import_json(path,doc,created_by_user_id=None):
    errors=validate(doc)
    if errors:
        raise ValueError(" ".join(errors))
    with connect(path) as db:
        cur=db.execute("INSERT INTO processes(name,description,created_by_user_id) VALUES(?,?,?)",
                       (doc["process"]["name"].strip(),doc["process"].get("description",""),created_by_user_id))
        pid=cur.lastrowid
        keymap={}
        for activity in doc["activities"]:
            cur=db.execute(
                """INSERT INTO activities(process_id,name,description,activity_type,condition_expression)
                   VALUES(?,?,?,?,?)""",
                (pid,activity["name"].strip(),activity.get("description",""),
                 activity.get("activity_type","task"),activity.get("condition_expression","")))
            keymap[activity["key"]]=cur.lastrowid
        for dependency in doc["dependencies"]:
            db.execute(
                """INSERT INTO dependencies(process_id,predecessor_id,successor_id,condition_expression)
                   VALUES(?,?,?,?)""",
                (pid,keymap[dependency["from"]],keymap[dependency["to"]],
                 dependency.get("condition_expression","")))
        start_key=doc["process"].get("start_activity_key")
        end_key=doc["process"].get("end_activity_key")
        if start_key and start_key not in keymap:
            raise ValueError("process.start_activity_key must refer to an imported activity.")
        if end_key and end_key not in keymap:
            raise ValueError("process.end_activity_key must refer to an imported activity.")
        db.execute("UPDATE processes SET start_activity_id=?,end_activity_id=? WHERE id=?",
                   (keymap.get(start_key),keymap.get(end_key),pid))
    return {"process":repo.process(path,pid),"activities":repo.activities(path,pid),
            "dependencies":repo.dependencies(path,pid)}

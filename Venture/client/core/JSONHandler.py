import os, json, time, datetime
import DummyList 
from DataModels import Project, Task, Subtask, Tag, Status, Weight

class JSONHandler():
    def __init__(self):
        self.dir_script = os.path.dirname(os.path.abspath(__file__))       # client/core
        self.client_dir = os.path.dirname(self.dir_script)                      # client
        self.data_dir = os.path.join(self.client_dir, "data")

        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        self.projects_json_path = os.path.join(self.data_dir, "projects.json")

    def load_projects_from_json(self):
        """Loads projects from projects.json"""
        if not os.path.exists(self.projects_json_path):
            initial_projects = DummyList.get_initial_dummy_projects()
            self.save_projects_to_json(initial_projects)
            return initial_projects
        
        try:
            with open(self.projects_json_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
                projects = []
                for item in raw_data:
                    tags = [
                        Tag(
                            item["projectID"], 
                            t["tagID"], 
                            t["name"], 
                            t["desc"], 
                            t.get("textcolour", "#ffffff"),
                            t.get("bgcolour", t.get("colour", "#ff0000"))
                        ) 
                        for t in item.get("tags", [])
                    ]
                    
                    raw_status = item.get("status", "NOT_STARTED")
                    try: proj_status = Status[raw_status]
                    except KeyError: proj_status = Status.NOT_STARTED

                    tasks = []
                    for tk in item.get("tasks", []):
                        if isinstance(tk, dict):
                            subtasks_data = []
                            for sub in tk.get("subtasks", []):
                                if isinstance(sub, dict):
                                    sub_weight = sub.get("weight", "MEDIUM_PRIORITY")
                                    if isinstance(sub_weight, int):
                                        try: sub_weight = Weight(sub_weight)
                                        except ValueError: sub_weight = Weight.MEDIUM_PRIORITY
                                    elif isinstance(sub_weight, str):
                                        try: sub_weight = Weight[sub_weight]
                                        except KeyError: sub_weight = Weight.MEDIUM_PRIORITY

                                    subtasks_data.append(Subtask(
                                        parentID=sub.get("parentID", tk.get("taskID", item["projectID"])),
                                        subtaskID=sub.get("subtaskID", int(time.time())),
                                        name=sub.get("name", ""),
                                        desc=sub.get("desc", ""),
                                        tags=sub.get("tags", []),
                                        weight=sub_weight,
                                        status=sub.get("status", False)
                                    ))
                                else: subtasks_data.append(sub)

                            t_obj = Task(
                                parentID=tk.get("parentID", item["projectID"]),
                                taskID=tk.get("taskID", int(time.time())),
                                name=tk.get("name", ""),
                                desc=tk.get("desc", ""),
                                weight=tk.get("weight", Weight.MEDIUM_PRIORITY),
                                status=tk.get("status", False),
                                tags=tk.get("tags", []),
                                subtasks=subtasks_data,
                                progress=tk.get("progress", 0.0),
                                deadline=tk.get("deadline", "No Deadline")
                            )
                            tasks.append(t_obj)
                        else: tasks.append(tk)

                    proj = Project(
                        projectID=item["projectID"],
                        name=item["name"],
                        desc=item["desc"],
                        time_create=item["time_create"],
                        time_elapsed=item.get("time_elapsed", "0d 0h 0m"),
                        last_update=item["last_update"],
                        tasks=tasks,
                        tags=tags,
                        icon=item["icon"],
                        progress=item["progress"],
                        deadline=item["deadline"],
                        status=proj_status,
                        time_start=item.get("time_start", "")
                    )
                    if proj.status == Status.IN_PROGRESS and not proj.time_start:
                        proj.time_start = proj.time_create
                    proj.is_archived = item.get("is_archived", False)
                    projects.append(proj)
                return projects
        except (json.JSONDecodeError, IOError): return DummyList.get_initial_dummy_projects()

    def save_projects_to_json(self, projects_list):
        """Saves the given project objects list to projects.json."""
        raw_data = []
        if not projects_list:
            return

        for proj in projects_list:
            tags_data = [
                {
                    "tagID": t.tagID,
                    "name": t.name,
                    "desc": t.desc,
                    "textcolour": getattr(t, "textcolour", "#ffffff"),
                    "bgcolour": getattr(t, "bgcolour", "#ff0000")
                } for t in proj.tags
            ]
            
            tasks_data = []
            for tk in proj.tasks:
                if isinstance(tk, Task):
                    weight_val = tk.weight.name if isinstance(tk.weight, Weight) else str(tk.weight)
                    
                    subtasks_data = []
                    for sub in tk.subtasks:
                        if isinstance(sub, Subtask):
                            sub_weight_val = sub.weight.name if isinstance(sub.weight, Weight) else str(sub.weight)
                            subtasks_data.append({
                                "parentID": sub.parentID,
                                "subtaskID": sub.subtaskID,
                                "name": sub.name,
                                "desc": sub.desc,
                                "tags": sub.tags,
                                "weight": sub_weight_val,
                                "status": sub.status
                            })
                        elif isinstance(sub, dict):
                            subtasks_data.append(sub)

                    tasks_data.append({
                        "parentID": tk.parentID,
                        "taskID": tk.taskID,
                        "name": tk.name,
                        "desc": tk.desc,
                        "weight": weight_val,
                        "status": tk.status,
                        "tags": tk.tags,
                        "subtasks": subtasks_data,
                        "progress": tk.progress,
                        "deadline": getattr(tk, "deadline", "No Deadline")
                    })
                else:
                    tasks_data.append(tk)

            raw_data.append({
                "projectID": proj.projectID,
                "name": proj.name,
                "desc": proj.desc,
                "time_create": proj.time_create,
                "time_elapsed": getattr(proj, "time_elapsed", "0d 0h 0m"),
                "time_start": getattr(proj, "time_start", ""),
                "last_update": proj.last_update,
                "tasks": tasks_data,
                "tags": tags_data,
                "icon": proj.icon,
                "progress": proj.progress,
                "deadline": proj.deadline,
                "status": proj.status.name if isinstance(proj.status, Status) else "NOT_STARTED",
                "is_archived": getattr(proj, "is_archived", False)
            })
        
        try:
            with open(self.projects_json_path, "w", encoding="utf-8") as f:
                json.dump(raw_data, f, indent=4)
        except IOError as e:
            print(f"Error saving projects: {e}")

    @staticmethod
    def parse_deadline_to_readable(deadline_str):
        """Converts ISO or legacy deadline strings into a readable format like 'Feb 15 2027'."""
        if not deadline_str or deadline_str == "No Deadline":
            return "No Deadline"
        try:
            dt = datetime.date.fromisoformat(deadline_str)
            return dt.strftime("%b %d %Y")
        except ValueError:
            pass
        try:
            dt = datetime.datetime.strptime(deadline_str, "%b %d %Y").date()
            return dt.strftime("%b %d %Y")
        except ValueError:
            pass
        try:
            parts = deadline_str.split('/')
            if len(parts) == 3:
                dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
                return dt.strftime("%b %d %Y")
        except Exception:
            pass
        return deadline_str

    @staticmethod
    def parse_project_deadline(deadline_val) -> datetime.date | None:
        """Returns a standardized deadline format for comparisons"""
        if not deadline_val or not isinstance(deadline_val, str):
            return None
        s = deadline_val.strip()
        if not s or s.lower() == "no deadline":
            return None

        # ISO format: YYYY-MM-DD
        try:
            return datetime.date.fromisoformat(s)
        except ValueError:
            pass

        # Slash format used in projects.json: DD/MM/YYYY
        if "/" in s:
            parts = s.split("/")
            if len(parts) == 3:
                try:
                    day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
                    return datetime.date(year, month, day)
                except ValueError:
                    pass

        # Readable format fallback: "Feb 15 2027"
        try:
            return datetime.datetime.strptime(s, "%b %d %Y").date()
        except ValueError:
            return None
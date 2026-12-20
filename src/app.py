from flask import Flask, render_template, request, jsonify
from collections import deque

app = Flask(__name__)

def fail(message, code=400):
    return jsonify({"error": message}), code

def to_int(value, label):
    """Turn form input into a whole number, with a friendly error message."""
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a whole number.")

def parse_processes(data):
    processes = data.get("processes", [])
    if not isinstance(processes, list) or not processes:
        raise ValueError("Add at least one process.")
    result = []
    seen = set()
    for i, p in enumerate(processes):
        pid = str(p.get("pid", f"P{i+1}")).strip() or f"P{i+1}"
        if pid.lower() == "idle":
            raise ValueError("'Idle' is reserved for CPU idle time. Please use another process ID.")
        if pid in seen:
            raise ValueError("Process IDs must be unique.")
        seen.add(pid)
        at = to_int(p.get("at", 0), "Arrival time")
        bt = to_int(p.get("bt", 0), "Burst time")
        priority = to_int(p.get("priority", 1), "Priority")
        if at < 0 or bt <= 0:
            raise ValueError("Arrival time must be 0 or greater and burst time must be greater than 0.")
        result.append({"pid": pid, "at": at, "bt": bt, "priority": priority, "order": i})
    return result

def add_segment(gantt, pid, start, end):
    if end <= start:
        return
    if gantt and gantt[-1]["pid"] == pid and gantt[-1]["end"] == start:
        gantt[-1]["end"] = end
    else:
        gantt.append({"pid": pid, "start": start, "end": end})

def calculate_metrics(processes, completion):
    rows = []
    for p in processes:
        tat = completion[p["pid"]] - p["at"]
        wt = tat - p["bt"]
        rows.append({"pid": p["pid"], "at": p["at"], "bt": p["bt"],
                     "priority": p["priority"], "ct": completion[p["pid"]],
                     "tat": tat, "wt": wt})
    n = len(rows)
    return rows, round(sum(x["wt"] for x in rows) / n, 2), round(sum(x["tat"] for x in rows) / n, 2)

def non_preemptive(processes, mode):
    remaining = processes[:]
    time = 0
    gantt, completion = [], {}
    while remaining:
        ready = [p for p in remaining if p["at"] <= time]
        if not ready:
            next_at = min(p["at"] for p in remaining)
            add_segment(gantt, "Idle", time, next_at)
            time = next_at
            ready = [p for p in remaining if p["at"] <= time]
        if mode == "fcfs":
            chosen = min(ready, key=lambda p: (p["at"], p["order"]))
        elif mode == "sjf":
            chosen = min(ready, key=lambda p: (p["bt"], p["at"], p["order"]))
        else:
            chosen = min(ready, key=lambda p: (p["priority"], p["at"], p["order"]))
        start = time
        time += chosen["bt"]
        add_segment(gantt, chosen["pid"], start, time)
        completion[chosen["pid"]] = time
        remaining.remove(chosen)
    return gantt, completion

def srtf(processes):
    remaining = {p["pid"]: p["bt"] for p in processes}
    completion, gantt = {}, []
    time = 0  # start at 0 so an initial idle period is shown, like the other algorithms
    while len(completion) < len(processes):
        ready = [p for p in processes if p["at"] <= time and remaining[p["pid"]] > 0]
        if not ready:
            next_at = min(p["at"] for p in processes if remaining[p["pid"]] > 0)
            add_segment(gantt, "Idle", time, next_at)
            time = next_at
            continue
        chosen = min(ready, key=lambda p: (remaining[p["pid"]], p["at"], p["order"]))
        add_segment(gantt, chosen["pid"], time, time + 1)
        remaining[chosen["pid"]] -= 1
        time += 1
        if remaining[chosen["pid"]] == 0:
            completion[chosen["pid"]] = time
    return gantt, completion

def round_robin(processes, quantum):
    if quantum <= 0:
        raise ValueError("Time quantum must be greater than zero.")
    ordered = sorted(processes, key=lambda p: (p["at"], p["order"]))
    remaining = {p["pid"]: p["bt"] for p in processes}
    completion, gantt = {}, []
    queue, i = deque(), 0
    time = 0  # start at 0 so an initial idle period is shown, like the other algorithms
    while i < len(ordered) or queue:
        if not queue and i < len(ordered) and time < ordered[i]["at"]:
            add_segment(gantt, "Idle", time, ordered[i]["at"])
            time = ordered[i]["at"]
        while i < len(ordered) and ordered[i]["at"] <= time:
            queue.append(ordered[i])
            i += 1
        if not queue:
            continue
        p = queue.popleft()
        run = min(quantum, remaining[p["pid"]])
        add_segment(gantt, p["pid"], time, time + run)
        time += run
        remaining[p["pid"]] -= run
        while i < len(ordered) and ordered[i]["at"] <= time:
            queue.append(ordered[i])
            i += 1
        if remaining[p["pid"]] > 0:
            queue.append(p)
        else:
            completion[p["pid"]] = time
    return gantt, completion

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/cpu")
def cpu_api():
    data = request.get_json(silent=True) or {}
    try:
        processes = parse_processes(data)
        algorithm = str(data.get("algorithm", "fcfs")).lower()
        if algorithm == "fcfs":
            gantt, completion = non_preemptive(processes, "fcfs")
        elif algorithm == "sjf":
            gantt, completion = non_preemptive(processes, "sjf")
        elif algorithm == "priority":
            gantt, completion = non_preemptive(processes, "priority")
        elif algorithm == "srtf":
            gantt, completion = srtf(processes)
        elif algorithm == "rr":
            gantt, completion = round_robin(processes, to_int(data.get("quantum", 2), "Time quantum"))
        else:
            return fail("Unknown CPU scheduling algorithm.")
        rows, avg_wt, avg_tat = calculate_metrics(processes, completion)
        return jsonify({"algorithm": algorithm.upper(), "gantt": gantt, "metrics": rows,
                        "avg_wt": avg_wt, "avg_tat": avg_tat})
    except (ValueError, TypeError) as e:
        return fail(str(e))

@app.post("/api/banker")
def banker_api():
    data = request.get_json(silent=True) or {}
    try:
        allocation = data["allocation"]
        maximum = data["maximum"]
        available = data["available"]
        n, m = len(allocation), len(available)
        if n == 0 or len(maximum) != n or any(len(r) != m for r in allocation+maximum):
            return fail("Allocation and Maximum matrices must have the same number of processes and resource columns.")
        if any(int(x) < 0 for row in allocation+maximum for x in row) or any(int(x) < 0 for x in available):
            return fail("Resource values cannot be negative.")
        allocation = [[int(x) for x in row] for row in allocation]
        maximum = [[int(x) for x in row] for row in maximum]
        available = [int(x) for x in available]
        need = [[maximum[i][j]-allocation[i][j] for j in range(m)] for i in range(n)]
        if any(x < 0 for row in need for x in row):
            return fail("Maximum allocation cannot be smaller than current allocation.")
        work, finish, sequence, steps = available[:], [False]*n, [], []
        changed = True
        while changed:
            changed = False
            for i in range(n):
                if not finish[i] and all(need[i][j] <= work[j] for j in range(m)):
                    before = work[:]
                    work = [work[j]+allocation[i][j] for j in range(m)]
                    finish[i] = True
                    sequence.append(f"P{i}")
                    steps.append({"process": f"P{i}", "need": need[i], "work_before": before, "work_after": work[:]})
                    changed = True
        safe = all(finish)
        return jsonify({"safe": safe, "sequence": sequence if safe else [],
                        "need": need, "steps": steps,
                        "message": "System is in a SAFE state." if safe else "System is NOT in a safe state."})
    except (KeyError, TypeError, ValueError):
        return fail("Provide valid Allocation, Maximum and Available numeric matrices.")

QUIZ = [
    {"q":"Which scheduling algorithm gives each process a fixed time slice?", "options":["FCFS","Round Robin","SJF","Priority"], "answer":1, "why":"Round Robin cycles through ready processes and gives each a time quantum."},
    {"q":"Which synchronization tool is an integer value accessed only through wait() and signal()?", "options":["Mutex lock","Semaphore","Page table","Gantt chart"], "answer":1, "why":"A semaphore is an integer variable that can only be changed by the atomic wait() and signal() operations."},
    {"q":"Which algorithm is used for deadlock avoidance?", "options":["FIFO","Banker's Algorithm","Round Robin","FCFS"], "answer":1, "why":"Banker's Algorithm checks whether granting a request keeps the system in a safe state."},
    {"q":"Turnaround time is calculated as:", "options":["Completion − Arrival","Arrival − Burst","Burst − Waiting","Completion − Burst"], "answer":0, "why":"Turnaround time is the total time from arrival until completion."},
    {"q":"What does mutual exclusion guarantee for a critical section?", "options":["Processes always run in the order they arrived","Only one process can be inside the critical section at a time","Every process gets an equal share of CPU time","No process ever has to wait"], "answer":1, "why":"Mutual exclusion means that when one process is in its critical section, no other process may be in it."}
]

@app.get("/api/quiz")
def quiz_api():
    return jsonify([{"q":x["q"], "options":x["options"]} for x in QUIZ])

@app.post("/api/quiz")
def quiz_score():
    data = request.get_json(silent=True) or {}
    answers = data.get("answers", [])
    if not isinstance(answers, list) or len(answers) != len(QUIZ):
        return fail("Please answer all quiz questions.")
    details, score = [], 0
    for i, q in enumerate(QUIZ):
        correct = answers[i] == q["answer"]
        score += int(correct)
        details.append({"correct":correct, "answer":q["answer"], "why":q["why"]})
    return jsonify({"score":score, "total":len(QUIZ), "details":details})

if __name__ == "__main__":
    app.run(debug=True)
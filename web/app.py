from flask import Flask, render_template, request, jsonify
from collections import deque

app = Flask(__name__)

def fail(message, code=400):
    return jsonify({"error": message}), code

def parse_processes(data):
    processes = data.get("processes", [])
    if not isinstance(processes, list) or not processes:
        raise ValueError("Add at least one process.")
    result = []
    seen = set()
    for i, p in enumerate(processes):
        pid = str(p.get("pid", f"P{i+1}")).strip() or f"P{i+1}"
        if pid in seen:
            raise ValueError("Process IDs must be unique.")
        seen.add(pid)
        at, bt = int(p.get("at", 0)), int(p.get("bt", 0))
        priority = int(p.get("priority", 1))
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
    by_id = {p["pid"]: p for p in processes}
    completion, gantt = {}, []
    time = min(p["at"] for p in processes)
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
    completion, gantt = {}, {}
    gantt = []
    queue, i = deque(), 0
    time = ordered[0]["at"]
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
        algorithm = data.get("algorithm", "fcfs").lower()
        if algorithm == "fcfs":
            gantt, completion = non_preemptive(processes, "fcfs")
        elif algorithm == "sjf":
            gantt, completion = non_preemptive(processes, "sjf")
        elif algorithm == "priority":
            gantt, completion = non_preemptive(processes, "priority")
        elif algorithm == "srtf":
            gantt, completion = srtf(processes)
        elif algorithm == "rr":
            gantt, completion = round_robin(processes, int(data.get("quantum", 2)))
        else:
            return fail("Unknown CPU scheduling algorithm.")
        rows, avg_wt, avg_tat = calculate_metrics(processes, completion)
        return jsonify({"algorithm": algorithm.upper(), "gantt": gantt, "metrics": rows,
                        "avg_wt": avg_wt, "avg_tat": avg_tat})
    except (ValueError, TypeError) as e:
        return fail(str(e))

@app.post("/api/memory")
def memory_api():
    data = request.get_json(silent=True) or {}
    try:
        refs = [int(x.strip()) for x in str(data.get("references", "")).split(",") if x.strip()]
        frames_count = int(data.get("frames", 3))
        algorithm = str(data.get("algorithm", "FIFO")).upper()
        if not refs:
            return fail("Enter a comma-separated reference string.")
        if frames_count < 1 or frames_count > 10:
            return fail("Frame count must be between 1 and 10.")
        if algorithm not in ("FIFO", "LRU", "OPTIMAL"):
            return fail("Choose FIFO, LRU or OPTIMAL.")
        frames, trace, faults, queue = [], [], 0, []
        last_used = {}
        for idx, page in enumerate(refs):
            hit = page in frames
            replaced = None
            if not hit:
                faults += 1
                if len(frames) < frames_count:
                    frames.append(page)
                else:
                    if algorithm == "FIFO":
                        victim = queue.pop(0)
                    elif algorithm == "LRU":
                        victim = min(frames, key=lambda x: last_used.get(x, -1))
                    else:
                        future = refs[idx+1:]
                        distances = {x: (future.index(x) if x in future else float("inf")) for x in frames}
                        victim = max(frames, key=lambda x: distances[x])
                    replaced = victim
                    frames[frames.index(victim)] = page
                if algorithm == "FIFO":
                    if page not in queue:
                        queue.append(page)
            last_used[page] = idx
            trace.append({"page": page, "frames": frames[:], "hit": hit, "replaced": replaced})
        return jsonify({"algorithm": algorithm, "trace": trace, "faults": faults,
                        "hits": len(refs)-faults, "hit_ratio": round((len(refs)-faults)/len(refs)*100, 2)})
    except (ValueError, TypeError):
        return fail("Use whole numbers for pages and frame count.")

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
    {"q":"A page fault occurs when:", "options":["The CPU is idle","A requested page is not in main memory","A process terminates","The TLB has a hit"], "answer":1, "why":"A page fault means the requested page is not currently loaded in physical memory."},
    {"q":"Which algorithm is used for deadlock avoidance?", "options":["FIFO","Banker's Algorithm","LRU","FCFS"], "answer":1, "why":"Banker's Algorithm checks whether granting a request keeps the system in a safe state."},
    {"q":"Turnaround time is calculated as:", "options":["Completion − Arrival","Arrival − Burst","Burst − Waiting","Completion − Burst"], "answer":0, "why":"Turnaround time is the total time from arrival until completion."},
    {"q":"Which page replacement algorithm removes the page that has not been used for the longest time in the past?", "options":["FIFO","Optimal","LRU","Round Robin"], "answer":2, "why":"LRU (Least Recently Used) replaces the page whose last use was farthest in the past."}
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

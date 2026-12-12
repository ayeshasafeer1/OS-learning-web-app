#include "cpu_scheduler.h"
#include <algorithm>

// First-Come First-Served: run processes in order of arrival, to completion.
Result run_fcfs(std::vector<Process> procs) {
    Result res;
    std::stable_sort(procs.begin(), procs.end(),
        [](const Process& a, const Process& b) { return a.arrival < b.arrival; });

    int time = 0;
    for (auto& p : procs) {
        if (time < p.arrival) {                       // CPU idle until p arrives
            res.timeline.push_back({"IDLE", time, p.arrival});
            time = p.arrival;
        }
        p.start = time;
        time += p.burst;
        p.finish = time;
        res.timeline.push_back({p.pid, p.start, p.finish});
    }
    res.procs = procs;
    return res;
}

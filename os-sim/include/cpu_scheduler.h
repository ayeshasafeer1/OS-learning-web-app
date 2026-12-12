#pragma once
#include <vector>
#include "process.h"

// Each function takes the processes and returns the timeline + per-process times.
Result run_fcfs(std::vector<Process> procs);

// TODO (your tasks): implement these in src/cpu_scheduler.cpp
// Result run_sjf(std::vector<Process> procs);                 // non-preemptive
// Result run_srtf(std::vector<Process> procs);                // preemptive SJF
// Result run_priority(std::vector<Process> procs);            // non-preemptive
// Result run_rr(std::vector<Process> procs, int quantum);

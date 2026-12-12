#pragma once
#include <string>
#include <vector>

// One process as read from input.
struct Process {
    std::string pid;
    int arrival = 0;
    int burst = 0;
    int priority = 0;      // lower number = higher priority
    // Filled in by the scheduler:
    int remaining = 0;
    int start = -1;        // first time it got the CPU
    int finish = 0;        // completion time
};

// One block of the Gantt chart. pid == "IDLE" means the CPU was idle.
struct Segment {
    std::string pid;
    int start;
    int end;
};

struct Result {
    std::vector<Segment> timeline;
    std::vector<Process> procs;   // with start/finish filled in
};

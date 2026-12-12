// Usage:  ./bin/os_sim cpu <algo> [quantum] < input.txt
// Input lines: <pid> <arrival> <burst> <priority>
// Output: JSON on stdout (consumed by the web backend or by tests).
#include <iostream>
#include <iomanip>
#include <sstream>
#include <string>
#include <vector>
#include "cpu_scheduler.h"

static std::vector<Process> read_processes() {
    std::vector<Process> v;
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty() || line[0] == '#') continue;
        std::istringstream ss(line);
        Process p;
        if (ss >> p.pid >> p.arrival >> p.burst >> p.priority) {
            p.remaining = p.burst;
            v.push_back(p);
        } else {
            std::cerr << "Bad input line: " << line << "\n";
            exit(1);
        }
    }
    return v;
}

static void print_json(const Result& r) {
    double sw = 0, st = 0, sr = 0;
    int n = (int)r.procs.size();
    std::cout << "{\n  \"timeline\": [";
    for (size_t i = 0; i < r.timeline.size(); i++) {
        const auto& s = r.timeline[i];
        std::cout << (i ? ", " : "") << "{\"pid\":\"" << s.pid
                  << "\",\"start\":" << s.start << ",\"end\":" << s.end << "}";
    }
    std::cout << "],\n  \"per_process\": [";
    for (int i = 0; i < n; i++) {
        const auto& p = r.procs[i];
        int turnaround = p.finish - p.arrival;
        int waiting = turnaround - p.burst;
        int response = p.start - p.arrival;
        sw += waiting; st += turnaround; sr += response;
        std::cout << (i ? ", " : "") << "{\"pid\":\"" << p.pid << "\",\"wait\":" << waiting
                  << ",\"turnaround\":" << turnaround << ",\"response\":" << response << "}";
    }
    std::cout << std::fixed << std::setprecision(2);
    std::cout << "],\n  \"metrics\": {\"avg_wait\":" << (n ? sw / n : 0)
              << ",\"avg_turnaround\":" << (n ? st / n : 0)
              << ",\"avg_response\":" << (n ? sr / n : 0) << "}\n}\n";
}

int main(int argc, char** argv) {
    if (argc < 3 || std::string(argv[1]) != "cpu") {
        std::cerr << "Usage: " << argv[0] << " cpu <fcfs|sjf|srtf|priority|rr> [quantum] < input\n";
        return 1;
    }
    std::string algo = argv[2];
    auto procs = read_processes();
    if (procs.empty()) { std::cerr << "No processes given\n"; return 1; }

    Result r;
    if (algo == "fcfs") r = run_fcfs(procs);
    // else if (algo == "sjf") r = run_sjf(procs);   // add as you implement them
    else { std::cerr << "Unknown algorithm: " << algo << "\n"; return 1; }

    print_json(r);
    return 0;
}

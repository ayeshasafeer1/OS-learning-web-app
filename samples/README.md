# Samples

Each `*_input.json` file is exactly what the web page sends to the server, and the matching
`*_output.json` file is exactly what the server replies.

| Files | What they show |
| --- | --- |
| `cpu_fcfs`, `cpu_sjf`, `cpu_srtf`, `cpu_rr`, `cpu_priority` | The same three processes (P1 0/5, P2 1/3, P3 2/8) under each CPU scheduling algorithm (Round Robin uses quantum 2) |
| `banker_safe` | Classic 5-process, 3-resource example with Available 3, 3, 2: safe, sequence P1, P3, P4, P0, P2 |
| `banker_unsafe` | Same matrices with Available 0, 0, 0: not a safe state |

Check that every sample still produces its expected output: `python samples/run_samples.py` (or `make samples`).

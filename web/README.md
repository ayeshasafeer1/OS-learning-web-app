# OS Learning Hub

An interactive Operating Systems learning web app built with Python Flask, HTML, CSS and JavaScript for the Bahria University BSCS Semester 5 project.

## Included modules

1. **CPU Scheduling** — FCFS, SJF, SRTF, Round Robin and non-preemptive Priority. Shows a Gantt chart, completion time, turnaround time, waiting time and averages.
2. **Memory Management** — FIFO, LRU and Optimal page replacement. Shows frame-by-frame states, hits, faults and hit ratio.
3. **Deadlock Avoidance** — Banker's safety algorithm with Need matrix, safe sequence and work-vector steps.
4. **Knowledge Check** — Five multiple-choice questions with score and explanations.

## Requirements

- Windows 10/11, macOS or Linux
- Python 3.10 or newer
- A web browser
- Internet connection for the optional Google Fonts stylesheet. The app's core functionality runs locally.

## Setup on Windows (PowerShell)

1. Extract `OS_Learning_Hub.zip`.
2. Open the extracted `os_learning_hub` folder in VS Code.
3. Open Terminal > New Terminal.
4. Check Python:

   ```powershell
   py --version
   ```

5. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

6. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the current terminal and activate again:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

7. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

8. Start the application:

   ```powershell
   python app.py
   ```

9. Open this address in your browser:

   `http://127.0.0.1:5000`

10. Stop the server with `Ctrl + C` in the terminal.

## Project structure

```text
os_learning_hub/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## Suggested demo sequence

- CPU: Run the default three processes with FCFS, then compare with Round Robin (quantum 2) and SRTF.
- Memory: Use the default reference string with 3 frames. Compare FIFO, LRU and Optimal.
- Banker: Run the default matrices. The expected safe sequence is P1 → P3 → P4 → P0 → P2.
- Quiz: Complete all five questions and explain the score feedback.

## Important notes

- This is an educational simulator. It models algorithm behavior; it does not change the host computer's real process scheduler or memory.
- CPU scheduling assumes integer time units. SJF and Priority are non-preemptive; SRTF is preemptive.
- Lower numeric priority means higher priority.
- Banker input rows are processes P0, P1, ...; columns are resource types.
- For a real deployment, turn off Flask debug mode and use a production WSGI server.

## Testing checklist

- [ ] FCFS, SJF, SRTF, RR and Priority produce a Gantt chart.
- [ ] CPU waiting and turnaround times are displayed.
- [ ] FIFO, LRU and Optimal display frame traces and fault counts.
- [ ] Banker detects a safe sequence for the default data.
- [ ] Invalid input shows an error instead of crashing the app.
- [ ] Quiz score and explanations appear after submission.

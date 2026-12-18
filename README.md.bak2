# OS Learning Hub

An interactive web app for learning core Operating Systems concepts. Instead of only reading theory, you enter your own inputs, run the simulation, and see the result, such as a Gantt chart or a safe sequence, with a step-by-step explanation.

**Course:** Operating Systems (CSC320) · Bahria University, Islamabad
**Team:** [Ayesha safeer] · [Laiba Zainab]

## Features

| Module                            | What you can do                                                                                                                                                                                                                                                     |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **CPU Scheduling**                | Simulate FCFS, SJF (non-preemptive), SRTF, Round Robin and Priority (non-preemptive). Enter processes with arrival time, burst time and priority. See the Gantt chart, per-process completion, turnaround and waiting times, averages, and a step-by-step timeline. |
| **Deadlock & Banker's Algorithm** | Enter the Allocation, Maximum and Available matrices. The app computes the Need matrix, checks whether the system is in a safe state, and shows the safe sequence with each step.                                                                                   |
| **Process Synchronization**       | Interactive playground for a mutex lock, a counting semaphore, the Producer–Consumer problem, Readers–Writers, and Dining Philosophers.                                                                                                                             |
| **Knowledge Check**               | A 5-question multiple-choice quiz with scoring and an explanation for each answer.                                                                                                                                                                                  |

## Tech stack

- **Backend:** Python 3 with Flask. All scheduling, Banker's and quiz logic runs on the server.
- **Frontend:** HTML, CSS and vanilla JavaScript. The page sends inputs to the Flask API and draws the results.

## Project structure

```
OS-learning-web-app/
├── README.md
├── .gitignore
└── web/
    ├── app.py              # Flask app: routes and algorithm logic
    ├── requirements.txt    # Python dependencies
    ├── templates/
    │   └── index.html      # single-page interface
    └── static/
        ├── css/style.css
        └── js/app.js       # UI logic and calls to the API
```

## How to run

You need Python 3.10 or newer.

**1. Create and activate a virtual environment** (from the project's root folder)

Windows (PowerShell):

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

**2. Install the dependencies**

```
pip install -r web/requirements.txt
```

**3. Start the app**

```
cd web
python app.py
```

**4. Open the site** at <http://127.0.0.1:5000> in your browser.

## How to use

1. Pick a module from the sidebar.
2. Fill in the inputs (the defaults work as an example) and press **Run simulation** or **Check system safety**.
3. Read the results and the step-by-step explanation, then change one input at a time and run it again to see how the behaviour changes.

## API endpoints

| Method | Route         | Purpose                           |
| ------ | ------------- | --------------------------------- |
| GET    | `/`           | Main page                         |
| POST   | `/api/cpu`    | Run a CPU scheduling simulation   |
| POST   | `/api/banker` | Run the Banker's safety algorithm |
| GET    | `/api/quiz`   | Get the quiz questions            |
| POST   | `/api/quiz`   | Submit answers and get a score    |

## Notes

- Process IDs must be unique, and `Idle` is reserved for CPU idle time on the Gantt chart.
- For Priority scheduling, a **smaller number means higher priority**.
- Round Robin: processes that arrive during a time slice are queued before the process that was just preempted.

# Process Change Impact Simulator

**Developer:** Jagruthi Ampally


## 1. Project overview

The Process Change Impact Simulator is a web-based application that helps business analysts and managers understand how a proposed change to a business process may affect other activities, approvals, decisions and outputs. Instead of changing the original process directly, users can create a separate scenario, simulate the proposed change and compare the results with the original workflow.

The application represents activities as nodes and dependencies as directed edges. It uses graph traversal to identify downstream impacts and a simplified simulation model to determine which activities execute under a proposed change. Results are presented through readable summaries, dependency graphs and downloadable reports.

## 2. Problem statement and purpose

Business processes often contain connected tasks, decisions and approvals. Changing one activity can affect several later activities. Manual dependency tracing can be time-consuming and may overlook indirect effects. The purpose of this project is to provide a practical environment for evaluating such changes before they are applied to an operational process.

The system is a decision-support prototype, not a live business process execution or purchase authorization platform.

## 3. Aim and objectives

- Create, manage, import and export business process models.
- Identify direct and indirect downstream impacts and dependency paths.
- Store proposed changes separately from original process definitions.
- Compare original and modified execution results, including skipped activities and outputs.
- Present results through graphs and reports while enforcing role-based access.
- Verify core functionality through automated and manual testing.

## 4. Key features

| Feature | Description |
| --- | --- |
| Process modeling | Create, view, edit and delete process models and activities. |
| Activity types | Task, decision, approval and output. |
| Dependency management | Connect activities, edit or remove dependencies and define start/end activities. |
| Validation | Check required fields, references and circular dependencies. |
| JSON exchange | Import supported process definitions and export process models. |
| Impact analysis | Identify direct and indirect downstream activities and connecting paths. |
| Change scenarios | Save proposed activity or dependency changes separately. |
| Simulation | Evaluate original and modified execution using simplified conditions. |
| Comparison | Display executed, skipped and newly executed activities and output differences. |
| Visualization | Display a directed dependency graph with affected activities highlighted. |
| Reporting | Download a CSV analysis report. |
| Administration | Manage accounts, roles, activation status and stored data; view recorded errors. |

See Known limitations below for incomplete or insufficiently verified behavior.

## 5. Users and access permissions

| Role | Main responsibilities |
| --- | --- |
| Analyst | Manage owned process models, define dependencies, create scenarios, run analysis and simulation, export results. |
| Manager | Review stored processes, impact results, graphs and comparisons; download CSV reports. Process modification and process JSON export are restricted. |
| Administrator | Manage user accounts and roles, access stored processes, and perform administrative maintenance. |

There is no public registration or default password. The first administrator is created through a command-line setup command. Administrators create subsequent accounts through the Users page. Analysts are restricted to their own process models; managers and administrators have broader visibility. Manager Approval is a modeled activity, not an actual authorization performed by the manager account.

## 6. System architecture

The application uses a layered, modular monolith architecture with a browser-based client and a Flask backend.

```mermaid
flowchart TD
    U[Analyst / Manager / Administrator] --> B[Web browser]
    B -->|HTTP requests| F[Flask routes and authentication]
    F --> S[Process, dependency, impact and simulation services]
    S --> G[NetworkX graph processing]
    S --> R[Repository and database access]
    F --> R
    R --> D[(SQLite database)]
    F --> T[Jinja2 templates and JSON responses]
    T --> B
```

The presentation layer renders HTML pages and forms. Flask routes handle requests, permissions and responses. Service modules implement validation, modeling, analysis and simulation. The repository layer performs persistent database operations. NetworkX supports graph construction, cycle detection, reachability and topological ordering.

## 7. Technology stack

| Technology | Purpose |
| --- | --- |
| Python 3.13.0 | Development and application logic |
| Flask 3.1.2 | Web application and HTTP API |
| NetworkX 3.5 | Directed graphs and graph algorithms |
| SQLite | Local relational database, included with Python |
| HTML, CSS, Jinja2 | Browser interface and server-rendered templates |
| Werkzeug | Password hashing and Flask utilities |
| pytest 8.4.2 | Automated testing |
| pytest-cov | Optional coverage measurement |
| Visual Studio Code | Development environment |
| GitHub | Source control and project history |
| Windows PowerShell | Local setup and execution |

The pinned dependencies are listed in `requirements.txt`. Flask installs its supporting libraries automatically. No separate database server, Node.js, Java or Docker installation is required.

## 8. Source code structure

```text
Process_Change_Impact_Simulator/
├── app.py                         # Flask application, login and CLI setup
├── config.py                      # Environment-based configuration
├── requirements.txt               # Pinned dependencies
├── README.md
├── .env.example                   # Configuration example
├── .gitignore
├── instance/                      # Local database storage
├── examples/
│   ├── sample_process.json
│   └── invalid_process.json
├── docs/
│   ├── SYSTEM_DESIGN.md
│   └── FUNCTIONAL_REQUIREMENT_TRACEABILITY.md
├── src/process_simulator/
│   ├── __init__.py
│   ├── routes.py                  # Browser and API endpoints
│   ├── auth_service.py            # Account management and authentication
│   ├── security.py                # Session and access checks
│   ├── process_service.py         # Process and activity operations
│   ├── dependency_service.py      # Dependency operations
│   ├── impact_service.py          # Downstream impact analysis
│   ├── simulation_service.py      # Scenario execution and comparison
│   ├── graph.py                   # Graph processing
│   ├── validators.py              # Input validation
│   ├── importer.py                # JSON import
│   ├── exporter.py                # Export logic
│   ├── repository.py              # Data access
│   ├── database.py                # Connections and schema initialization
│   ├── schema.sql                 # Database tables
│   ├── templates/                 # Login, dashboard, process, graph and reports
│   └── static/css/style.css
└── tests/
    ├── conftest.py
    ├── test_auth.py
    ├── test_core.py
    ├── test_completion_features.py
    ├── test_dependency_integration.py
    ├── test_impact_integration.py
    ├── test_process_integration.py
    └── test_week3_extended.py
```

Generated folders such as `.venv`, `__pycache__`, `.pytest_cache` and coverage reports are not required source files. Testing evidence may be stored separately in an `evidence/` directory.

## 9. Installation and setup (Windows)

### 9.1 Install prerequisites

- Python 3.13: https://www.python.org/downloads/windows/ (the project was developed using 3.13.0; a current compatible 3.13 maintenance release is preferable).
- Visual Studio Code: https://code.visualstudio.com/download

During Python installation enable Add Python to PATH if offered. In VS Code, the Microsoft Python, Pylance and Python Debugger extensions are useful but not required for terminal execution.

### 9.2 Download and extract the project

Download the ZIP from the repository using Code > Download ZIP, or use the final project archive. Right-click the ZIP and select Extract All. Prefer a local folder outside OneDrive, for example `C:\Process_Change_Impact_Simulator`.

In VS Code select File > Open Folder and open the folder directly containing `app.py` and `requirements.txt`. Select Terminal > New Terminal and use PowerShell.

```powershell
Get-Location
Test-Path .\app.py
Test-Path .\requirements.txt
py -3.13 --version
py -3.13 -m pip --version
```

Both file checks must return `True`. If not, navigate to the actual project folder before continuing.

### 9.3 Create a virtual environment

If the extracted copy contains a `.venv` from another computer, remove that environment only after verifying the project location. Preserve `instance/`, database files and evidence.

```powershell
if (Test-Path .\.venv) { Remove-Item -Recurse -Force .\.venv }
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

The terminal should display `(.venv)`. If activation is blocked by organizational policy, use `.\.venv\Scripts\python.exe` instead of `python` in subsequent commands; do not change machine-wide policy.

### 9.4 Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -c "import flask, networkx, sqlite3, pytest; print('Dependencies ready')"
```

Optional coverage tool:

```powershell
python -m pip install pytest-cov
```

## 10. Configuration and database setup

Run the following in the activated PowerShell terminal:

```powershell
$env:PYTHONPATH = "src"
New-Item -ItemType Directory -Force -Path instance
Get-ChildItem .\instance -Force
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:HTTPS_ONLY = "0"
```

Choose one database option. For a new installation:

```powershell
$env:DATABASE_PATH = Join-Path (Get-Location).Path "instance\seminar_fresh.db"
Test-Path $env:DATABASE_PATH
```

For a truly fresh database the check should return `False`; choose another unused filename if necessary. To retain existing data, use the actual existing filename instead, for example `instance\final_demo.db`. Back up existing databases before starting the application because initialization can migrate older schemas.

| Variable | Purpose |
| --- | --- |
| `DATABASE_PATH` | SQLite database path; defaults to `instance/process_simulator.db`. |
| `SECRET_KEY` | Flask session signing secret; use a persistent random secret for stable sessions. |
| `HTTPS_ONLY` | Set to `1` for secure cookies behind HTTPS; use `0` for local HTTP. |
| `PYTHONPATH` | Makes the `src` package available to local tools. |

The `.env.example` file is a configuration reference. The application reads environment variables; it does not require a `.env` loader. Do not commit secrets or private databases. A newly generated secret invalidates previous login sessions but does not erase database records.

### 10.1 Create the initial administrator

For a database without an initial account, run:

```powershell
python -m flask --app app init-admin
```

Enter a username (for example `admin`), email, password of at least eight characters and password confirmation. Password input is hidden. Successful setup prints `Administrator created.`

If `Initial setup is already complete` appears, use the existing credentials or choose a separate unused database for a new demonstration. Do not delete the existing database. The initial setup command is not a password-reset command.

## 11. Run the application

```powershell
python app.py
```

Open **http://127.0.0.1:5000/** in Chrome or Edge on the same computer. Sign in at `/login` using the administrator account created during setup. Keep the terminal running. Press Ctrl+C to stop the server.

For subsequent sessions, reopen the project folder and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "src"
$env:DATABASE_PATH = Join-Path (Get-Location).Path "instance\seminar_fresh.db"
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:HTTPS_ONLY = "0"
python app.py
```

Replace the database filename with the one actually used during setup. No dependency reinstallation is necessary unless the environment or requirements change. For regular use, supply the same securely stored secret instead of generating a new one each time. Once dependencies are installed, local execution does not require internet access.

## 12. User guide and demonstration

### 12.1 Create user accounts

Sign in as administrator, open Users and create the following example accounts with unique passwords and active status.

| Username | Email | Role |
| --- | --- | --- |
| analyst1 | analyst1@example.com | Analyst |
| analyst2 | analyst2@example.com | Analyst |
| manager1 | manager1@example.com | Manager |

Log out and sign in as `analyst1`.

### 12.2 Create a process model

Create **Purchase Approval Workflow** with the description: Manage purchase requests from submission through verification, approval and purchase order generation.

| Activity | Type |
| --- | --- |
| Submit Purchase Request | Task |
| Check Purchase Request | Decision |
| Manager Approval | Approval |
| Create Purchase Order | Output |

Create dependencies between consecutive activities. Leave conditions blank or set them to `true`. Set the first activity as the start and the last as the end.

```mermaid
flowchart LR
    A[Submit Purchase Request] --> B[Check Purchase Request]
    B --> C[Manager Approval]
    C --> D[Create Purchase Order]
```

### 12.3 Impact analysis

Run impact analysis on Submit Purchase Request. Expected results for this linear model:

| Selected activity | Direct | Indirect | Total |
| --- | ---: | ---: | ---: |
| Submit Purchase Request | 1 | 2 | 3 |
| Check Purchase Request | 1 | 1 | 2 |
| Manager Approval | 1 | 0 | 1 |
| Create Purchase Order | 0 | 0 | 0 |

The graph uses yellow for the selected activity, red for affected downstream activities and blue for unaffected activities. The final manual testing evidence includes the first activity's 1 direct, 2 indirect and 3 total impacts.

### 12.4 Scenario simulation

Create a scenario with these values:

| Field | Value |
| --- | --- |
| Scenario name | Skip Manager Approval |
| Target type | Activity |
| Target activity | Manager Approval |
| Change type | skip |
| New value | true |

Save the scenario and open Compare. For the four-activity model above, the expected result is:

| Result | Original | Modified |
| --- | --- | --- |
| Executed activities | All four | Submit Purchase Request; Check Purchase Request |
| Executed count | 4 | 2 |
| Output | Create Purchase Order | None |

Skipped activities: Manager Approval and Create Purchase Order. Newly executed activities: none. The original model remains unchanged. If the modified execution is empty, check that the scenario does not skip the starting activity and that start conditions are enabled.

### 12.5 Additional demonstrations

- Attempt to connect Create Purchase Order back to Submit Purchase Request; the cycle should be rejected.
- Export the process as JSON or import `examples/sample_process.json`. Use `examples/invalid_process.json` to demonstrate validation.
- Sign in as manager to review results and download the CSV report; verify that editing and administrator access are restricted.
- Sign in as analyst2 to verify that analyst1's process is not visible.
- Sign in as administrator to review accounts and demonstrate activation/deactivation, then restore any account needed for the presentation.

## 13. Processing logic and data design

Impact analysis constructs a directed graph from the saved model. Immediate successors are direct impacts; other reachable downstream nodes are indirect impacts. The system identifies dependency paths and rejects cycles during validation.

Simulation builds a separate graph representation, applies the selected scenario, checks for cycles, and traverses enabled activities and dependencies from the configured start (or nodes without predecessors when no start is configured). Traversal stops at the configured end. Executed activities are returned in topological order. Output activities are collected, and original and modified activity sets are compared to identify skipped and newly executed activities.

SQLite stores eight main tables: `processes`, `activities`, `dependencies`, `scenarios`, `scenario_changes`, `users`, `application_errors` and `audit_logs`. Foreign keys are enabled on connections. Schema creation and limited migrations run during application initialization. No external dataset or external API is required.

## 14. API reference

Paths below use `{pid}`, `{aid}`, `{did}` and `{sid}` as numeric process, activity, dependency and scenario identifiers.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Health check |
| GET | `/api/csrf` | Session CSRF token |
| GET, POST | `/api/processes` | List or create processes |
| GET, PATCH, DELETE | `/api/processes/{pid}` | Retrieve, update or delete process |
| POST | `/api/processes/{pid}/activities` | Create activity |
| PATCH, DELETE | `/api/processes/{pid}/activities/{aid}` | Update or delete activity |
| POST | `/api/processes/{pid}/dependencies` | Create dependency |
| PATCH, DELETE | `/api/processes/{pid}/dependencies/{did}` | Update or delete dependency |
| PUT | `/api/processes/{pid}/endpoints` | Set start/end activities |
| GET | `/api/processes/{pid}/activities/{aid}/impact` | Impact analysis |
| POST | `/api/import` | Import process JSON |
| GET | `/api/processes/{pid}/export` | Export process JSON |
| GET, POST | `/api/processes/{pid}/scenarios` | List or create scenarios |
| PATCH, DELETE | `/api/processes/{pid}/scenarios/{sid}` | Update or delete scenario |
| POST | `/api/processes/{pid}/simulate` | Run simulation |
| GET | `/api/processes/{pid}/scenarios/{sid}/compare` | Compare simulation results |
| GET | `/api/admin/errors` | Administrator error records |
| GET | `/processes/{pid}/report.csv` | Download CSV report |

Authenticated API clients must retain session cookies and send the current token in the `X-CSRF-Token` header for write requests. Obtain a fresh token after login. Access restrictions apply to API endpoints as well as browser pages. Errors may return 400 (invalid request), 401 (authentication required), 403 (forbidden), 404 (not found) or 409 (conflict), depending on the endpoint and condition.

Check the running server without logging in:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/health
```

## 15. Testing and final evaluation

Automated tests cover process and activity operations, dependency validation, impact analysis, JSON import/export, scenario comparison, authentication, role restrictions, ownership and selected administrative functionality. Manual browser testing covers representative end-to-end workflows.

Run from the activated project environment:

```powershell
python -m pytest -v
```

Save a test report:

```powershell
New-Item -ItemType Directory -Force -Path evidence
python -m pytest -v --tb=short --junitxml=evidence/test_results.xml 2>&1 | Tee-Object -FilePath evidence/automated_test_results.txt
```

Run coverage (install pytest-cov first):

```powershell
python -m pytest --cov=process_simulator --cov=app --cov-report=term-missing --cov-report=html:evidence/coverage -v
Start-Process .\evidence\coverage\index.html
```

### Recorded final results

| Metric | Result |
| --- | --- |
| Automated tests | 19 |
| Passed | 19 |
| Failed | 0 |
| Test execution time | 13.81 seconds |
| Statement coverage | 71% |
| Coverage run | 19 passed in 20.51 seconds; 608 warnings |

Source: final system testing evidence document, automated test and coverage screenshots. These are historical results from the final project evaluation, not a new test run for this README. Timing and coverage may differ if the code or environment changes. Earlier 25-test results belong to a different development version. Test success does not establish that all requirements are fully implemented or that the system is production-ready.

## 16. Security and privacy

Passwords are hashed using Werkzeug. Session-based authentication, role checks, process ownership checks and CSRF validation protect application operations. Cookies use HttpOnly and SameSite=Lax; secure cookies can be enabled for HTTPS. Account status and session version checks support access revocation. The maximum request content length is 2 MiB. CSRF checks are disabled only in Flask testing mode.

Use synthetic business data for demonstrations. Keep credentials, database files and secrets out of public repositories. The development server binds to localhost with debug disabled; it is intended for local academic use, not public production deployment.

## 17. Known limitations and future work

- Dependency-addition scenarios have a documented validation defect. A corrected JSON scenario returned a comparison, but the unchanged activity list did not independently verify the added edge.
- Simulation uses simplified true/false conditions rather than a full business-rule or BPMN execution engine. It does not model real approvals, timing, resource utilization or complex gateways.
- Manager results are calculated on demand; a formal published-results approval workflow and report history are not included.
- Password change/reset through the browser is not included.
- Positive newly executed activity testing and some administrative operations were not independently verified in the final manual evidence. Manager CSV download and administrator access denial were reported but not captured in that screenshot set.
- Large-model performance, concurrent load and production security have not been established.

Priority improvements are correcting dependency-addition validation, expanding scenario and administrative tests, supporting richer business conditions, adding password management and report history, improving role-specific interface clarity and evaluating larger process models.

## 18. Troubleshooting

| Problem | Resolution |
| --- | --- |
| `python` not found | Check `py --version`; create and activate the virtual environment using `py -3.13 -m venv .venv`. |
| `Test-Path` returns False | Open the folder directly containing `app.py` and `requirements.txt`. |
| Old virtual environment fails | Recreate `.venv` on the current computer and reinstall requirements. |
| Missing Flask or NetworkX | Activate the correct environment and run `python -m pip install -r requirements.txt`. |
| Initial setup already complete | Use existing credentials or select a new unused database filename. |
| Previous processes missing | Verify `$env:DATABASE_PATH` points to the correct database and sign in with the appropriate account. |
| Invalid CSRF token | Reload the page and sign in again if needed; API clients must obtain a fresh token. |
| Modified execution empty | Check the selected scenario target, starting activity and conditions. |
| Browser cannot connect | Confirm `python app.py` is running and use `http://127.0.0.1:5000/` on the same computer. |
| Port 5000 already in use | Stop the previous application instance before restarting. |

## 19. References and resources

- Python documentation: https://docs.python.org/3.13/
- Flask documentation: https://flask.palletsprojects.com/en/stable/
- NetworkX documentation: https://networkx.org/documentation/stable/
- SQLite documentation: https://www.sqlite.org/docs.html
- pytest documentation: https://docs.pytest.org/
- Jinja documentation: https://jinja.palletsprojects.com/
- Werkzeug documentation: https://werkzeug.palletsprojects.com/
- VS Code Python documentation: https://code.visualstudio.com/docs/languages/python

## 20. Conclusion

The Process Change Impact Simulator provides a working academic prototype for modeling business processes, tracing downstream dependencies and comparing proposed changes without altering the original model. The final evaluation demonstrated core workflows and successful automated regression testing. The remaining limitations provide a clear direction for further development and evaluation.

Developed by Jagruthi Ampally as part of COMP 699-A. No project license is declared in the reviewed final archive; do not assume unrestricted redistribution rights.

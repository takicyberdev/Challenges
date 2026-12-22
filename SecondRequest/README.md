# SecondRequest

A small, self-hosted web security challenge about server-side URL fetching and request handling.

The lab provides a web interface and two URL-fetching endpoints. Investigate how the application processes the URLs you submit and see whether you can reach the provided internal target.

> **Challenge tip:** Try to solve the lab without reading the source code first. Treat the application as a black box, observe its responses, and use the behavior you can see through the interface.

## Challenge target

The internal service is available inside the lab at :

```text
http://127.0.0.1:9000/internal-endpoint
```

This is the intended target for the challenge.

## Requirements

- Python 3.10 or newer
- pip
- A modern web browser

## Project structure

```text
second-request/
├── app.py
├── internal_service.py
├── index.html
├── requirements.txt
├── run.py
└── .gitignore
```

## Setup

Clone the repository and enter the project directory:

```bash
git clone https://github.com/takicyberdev/Challenges/tree/main/SecondRequest SecondRequest
cd SecondRequest
```

Create and activate a virtual environment.

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell prevents activation, use Command Prompt:

```cmd
venv\Scripts\activate.bat
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the lab

Start all services with one command:

```bash
python run.py
```

The launcher starts the internal service, the Flask application, and the frontend server, then opens the interface in your browser.

| Component | Local address |
|---|---|
| Web interface | `http://127.0.0.1:8000` |
| Main application | `http://127.0.0.1:5000` |
| Internal target | `http://127.0.0.1:9000/internal-endpoint` |

Keep the terminal open while using the lab. Press `CTRL+C` to stop all services.


## How to approach the challenge

1. Start the lab and open the web interface.
2. Inspect the responses returned by the URL-fetching service.
3. Pay attention to how the application behaves after it receives the initial response.
4. Use the internal target shown above as the intended challenge target.
5. Try to complete the challenge before inspecting `app.py` or `internal_service.py`.

The README intentionally does not include the solution. The goal is to investigate the application's observable behavior.

## Safety notice

This project is an intentionally vulnerable educational lab. Run it only on your own machine or in an isolated environment that you control.

- Do not deploy the vulnerable application to a public server.
- Do not use it to send requests to systems you do not own or have permission to test.
- The URL filtering in this project is for demonstrating security concepts, not a complete production-grade SSRF defense.

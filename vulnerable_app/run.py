import subprocess
import sys
import time
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_PORT = 8000

SERVICES = [
    ("Internal service", [sys.executable, "internal_service.py"]),
    ("Main Flask application", [sys.executable, "app.py"]),
    (
        "Frontend",
        [
            sys.executable, "-m", "http.server",
            str(FRONTEND_PORT), "--bind", "127.0.0.1",
        ],
    ),
]

processes = []


def stop_services():
    print("\n[!] Stopping services...")
    for process in reversed(processes):
        if process.poll() is None:
            process.terminate()

    for process in reversed(processes):
        if process.poll() is None:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()

    print("[+] All services stopped.")


def main():
    print("=" * 46)
    print("             SSRF LAB LAUNCHER")
    print("=" * 46)

    try:
        for name, command in SERVICES:
            print(f"\n[+] Starting {name}...")
            process = subprocess.Popen(command, cwd=BASE_DIR)
            processes.append(process)
            time.sleep(1)

            if process.poll() is not None:
                raise RuntimeError(
                    f"{name} exited during startup. Check its output above."
                )

            print(f"[OK] {name} started.")

        frontend_url = f"http://127.0.0.1:{FRONTEND_PORT}/"
        print("\n" + "=" * 46)
        print("[+] LAB IS RUNNING")
        print("=" * 46)
        print("Internal : http://127.0.0.1:9000")
        print("Backend  : http://127.0.0.1:5000")
        print(f"Frontend : {frontend_url}")
        print("\nPress CTRL+C to stop all services.")

        webbrowser.open(frontend_url)

        while True:
            for (name, _), process in zip(SERVICES, processes):
                if process.poll() is not None:
                    raise RuntimeError(f"{name} stopped unexpectedly.")
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n[!] Shutdown requested.")
    except Exception as error:
        print(f"\n[ERROR] {error}")
    finally:
        stop_services()


if __name__ == "__main__":
    main()

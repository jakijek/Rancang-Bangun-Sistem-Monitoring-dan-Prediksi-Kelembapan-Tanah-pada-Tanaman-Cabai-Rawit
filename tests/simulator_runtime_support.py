"""Loopback-only test harness for subprocess CLI, Uvicorn and response-loss injection."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from threading import Lock, Thread
from time import sleep

import httpx

import test_phase01_runtime as backend_runtime
from simulator_support import DEVICE

ROOT = Path(__file__).resolve().parents[1]
INTERRUPT_WINDOWS = """
import ctypes, sys, time
kernel = ctypes.WinDLL('kernel32', use_last_error=True)
kernel.FreeConsole()
if not kernel.AttachConsole(int(sys.argv[1])):
    raise ctypes.WinError(ctypes.get_last_error())
try:
    if not kernel.SetConsoleCtrlHandler(None, True):
        raise ctypes.WinError(ctypes.get_last_error())
    if not kernel.GenerateConsoleCtrlEvent(0, 0):
        raise ctypes.WinError(ctypes.get_last_error())
    time.sleep(.15)
finally:
    kernel.FreeConsole()
"""


class RuntimeHarness:
    def setUp(self):
        backend_runtime.RuntimeAcceptanceTests.setUp(self)
        self.env["DEVICE_STALE_AFTER_SECONDS"] = "1"

    server = backend_runtime.RuntimeAcceptanceTests.server
    run_cli = backend_runtime.RuntimeAcceptanceTests.run_cli
    response = backend_runtime.RuntimeAcceptanceTests.response
    login = backend_runtime.RuntimeAcceptanceTests.login

    def setup_database(self, mode="SIMULATION"):
        for _ in range(2):
            self.assertEqual(self.run_cli("migrate"), f"{mode} schema version 0004.")
        for username in ("runtime-owner", "runtime-other"):
            result = self.run_cli("create-user", "--username", username, "--display-name", "Fixture",
                                  code=backend_runtime.PROVISION)
            self.assertEqual(result, "User provisioned.")

    def simulator_env(self, url, token, identifier=DEVICE):
        environment = {key: value for key, value in self.env.items()
                       if not key.upper().startswith("SIMULATOR_") and key != "PLANTIQ_TEST_PASSWORD"}
        environment.update(SIMULATOR_API_BASE_URL=url, SIMULATOR_DEVICE_ID=identifier, SIMULATOR_DEVICE_TOKEN=token)
        return environment

    def cli_command(self, scenario, count, additional):
        command = [sys.executable, "-B", "-m", "simulator", "run", "--scenario", scenario, "--interval", ".03"]
        if count is not None:
            command += ["--count", str(count)]
        return command + list(additional)

    def check_cli(self, stdout, stderr, code, expected, token):
        self.assertNotIn(token, stdout + stderr)
        self.assertEqual(code, expected, stderr)
        records = [json.loads(line) for line in stdout.splitlines() if line.strip()]
        summary = records[-1]
        self.assertEqual((summary["type"], summary["exit_code"]), ("summary", expected))
        return summary

    def scenario(self, url, token, scenario, count=1, *, expected=0, identifier=DEVICE, additional=()):
        result = subprocess.run(
            self.cli_command(scenario, count, additional), text=True, capture_output=True, timeout=15,
            env=self.simulator_env(url, token, identifier), cwd=ROOT,
        )
        return self.check_cli(result.stdout, result.stderr, result.returncode, expected, token)

    @contextmanager
    def simulator_process(self, url, token, scenario, count, additional, *, isolated_console=False):
        options = {}
        if isolated_console and os.name == "nt":
            startup_info = subprocess.STARTUPINFO()
            startup_info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup_info.wShowWindow = subprocess.SW_HIDE
            options.update(creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=startup_info)
        with subprocess.Popen(
            self.cli_command(scenario, count, additional), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env=self.simulator_env(url, token), cwd=ROOT, **options,
        ) as process:
            try:
                yield process
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)

    def interrupt_simulator(self, process):
        if os.name != "nt":
            process.send_signal(signal.SIGINT)
            return
        # Attach only to the simulator's separate hidden console before emitting Ctrl+C.
        sender = subprocess.run(
            [sys._base_executable, "-B", "-c", INTERRUPT_WINDOWS, str(process.pid)],
            creationflags=subprocess.DETACHED_PROCESS, capture_output=True, text=True, timeout=8,
        )
        self.assertEqual(sender.returncode, 0, sender.stderr)


@contextmanager
def lose_first_acknowledgement(backend: str):
    """Forward to the real loopback API, intentionally timing out after the first accepted POST."""
    records = []
    lock = Lock()
    with httpx.Client(base_url=backend, timeout=5, trust_env=False) as upstream:
        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args):
                pass

            def do_GET(self):
                self.forward()

            def do_POST(self):
                self.forward()

            def forward(self):
                content = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                headers = {key: self.headers[key] for key in ("Content-Type", "X-Device-Token") if key in self.headers}
                response = upstream.request(self.command, self.path, content=content, headers=headers)
                if self.command == "POST":
                    with lock:
                        records.append((content, response.status_code))
                        drop = len(records) == 1
                    if drop:
                        sleep(0.8)
                        self.close_connection = True
                        return
                self.send_response(response.status_code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(response.content)))
                self.end_headers()
                self.wfile.write(response.content)

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            server.daemon_threads = False
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                yield f"http://127.0.0.1:{server.server_port}", records
            finally:
                server.shutdown()
                worker.join(timeout=5)

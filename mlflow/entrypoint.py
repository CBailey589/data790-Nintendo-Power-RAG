import os
import signal
import subprocess
import sys
import threading
from pathlib import Path

from backup import restore, snapshot

MOUNT = Path('/mnt/mlflow')
INTERVAL = int(os.getenv('MLFLOW_BACKUP_INTERVAL', '60'))
stop_event = threading.Event()
server = None


def backup_loop() -> None:
    while not stop_event.wait(INTERVAL):
        try:
            snapshot()
        except Exception as exc:
            print(f'MLflow backup failed: {exc}', file=sys.stderr, flush=True)


def handle_stop(signum, frame) -> None:
    stop_event.set()
    if server is not None and server.poll() is None:
        server.terminate()


def main() -> int:
    global server
    if not os.path.ismount(MOUNT):
        raise RuntimeError(f'Azure Files is not mounted at {MOUNT}')
    (MOUNT / 'artifacts').mkdir(parents=True, exist_ok=True)
    restore()
    signal.signal(signal.SIGTERM, handle_stop)
    signal.signal(signal.SIGINT, handle_stop)
    server = subprocess.Popen([
        'mlflow', 'server', '--host', '0.0.0.0', '--port', '5000',
        '--workers', '1', '--backend-store-uri', 'sqlite:////tmp/mlflow.db',
        '--artifacts-destination', '/mnt/mlflow/artifacts',
    ])
    worker = threading.Thread(target=backup_loop, daemon=True)
    worker.start()
    try:
        return server.wait()
    finally:
        stop_event.set()
        worker.join(timeout=5)
        try:
            snapshot()
        except Exception as exc:
            print(f'Final MLflow backup failed: {exc}', file=sys.stderr, flush=True)


if __name__ == '__main__':
    sys.exit(main())

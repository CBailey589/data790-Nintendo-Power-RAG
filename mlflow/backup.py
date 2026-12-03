import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

LOCAL_DB = Path(os.getenv('MLFLOW_LOCAL_DB', '/tmp/mlflow.db'))
BACKUP_DB = Path(os.getenv('MLFLOW_BACKUP_DB', '/mnt/mlflow/mlflow-backup.db'))

def check_db(path: Path) -> None:
    with sqlite3.connect(path) as connection:
        result = connection.execute('PRAGMA quick_check').fetchone()[0]
    if result != 'ok':
        raise RuntimeError(f'SQLite integrity check failed for {path}: {result}')

def restore() -> None:
    if not BACKUP_DB.exists():
        print('No saved MLflow database; starting fresh.', flush=True)
        return
    LOCAL_DB.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=LOCAL_DB.parent) as directory:
        restored = Path(directory) / 'restored.db'
        shutil.copyfile(BACKUP_DB, restored)
        check_db(restored)
        os.replace(restored, LOCAL_DB)
    print('Restored MLflow SQLite database from persistent backup.', flush=True)

def snapshot() -> None:
    if not LOCAL_DB.exists():
        return
    BACKUP_DB.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=LOCAL_DB.parent) as directory:
        local_snapshot = Path(directory) / 'snapshot.db'
        with sqlite3.connect(LOCAL_DB, timeout=30) as source:
            with sqlite3.connect(local_snapshot) as destination:
                source.backup(destination)
        check_db(local_snapshot)
        temporary_share = BACKUP_DB.with_name(BACKUP_DB.name + '.tmp')
        try:
            shutil.copyfile(local_snapshot, temporary_share)
            os.replace(temporary_share, BACKUP_DB)
        finally:
            temporary_share.unlink(missing_ok=True)
    print('Saved MLflow SQLite backup.', flush=True)

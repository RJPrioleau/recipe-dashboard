import sqlite3
from pathlib import Path
from datetime import datetime
from contextlib import closing

project_folder = Path(__file__).resolve().parent
database_path = project_folder / "db.sqlite3"

if not database_path.is_file():
    raise FileNotFoundError(f"Database file not found: {database_path}")

backup_folder = project_folder / "backups"
backup_folder.mkdir(exist_ok=True)

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
backup_path = backup_folder / f"recipes_{timestamp}.sqlite3"

source_uri = database_path.as_uri() + "?mode=ro"

with closing(sqlite3.connect(source_uri, uri=True)) as source:
    with closing(sqlite3.connect(backup_path)) as destination:
        source.backup(destination)

print(f"Backup saved to: {backup_path}")

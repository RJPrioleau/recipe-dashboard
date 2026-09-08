Recipe Dashboard helps a household decide what to cook next by combining recipes, preferences, pantry awareness, and cooking history into a single decision-support application.

## Status

Product discovery is complete, and implementation has started. The project is bootstrapped with Python 3.14, Django 5.2 LTS, SQLite, Django templates, HTML, CSS, and limited JavaScript. Detailed application architecture and deployment remain open.

The local recipe library supports manual entry, operator-managed collections,
named variants, and preserved revision history. Shared online access from desktop
and Surface is planned on PythonAnywhere Free with SQLite; deployment, login
protection, and backup/restore remain unfinished. See the
[approved scope](docs/PRODUCT.md#first-useful-recipe-library--approved-2026-09-07).

## First Usable Version

The first usable version helps one operator decide what their household should cook next through a dashboard that suggests complete saved or imported meals and explains each suggestion.

The first usable workflow includes:

- Creating or importing recipes
- Organizing recipes into meals
- Scaling individual recipes
- Reviewing combined ingredients
- Exporting missing ingredients as a shopping list
- Moving freely through recipes and cooking steps
- Explicitly completing a cooking session
- Recording cooking history and optional meal ratings

Recipes are reusable building blocks, and meals are assembled from multiple recipes. The first version does not invent new recipe combinations, track pantry inventory automatically, or require artificial intelligence.

## Documentation

- [Product definition](docs/PRODUCT.md)
- [Plain-English data dictionary](docs/DATA_DICTIONARY.md)
- [Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)
- [Collaboration workflow](docs/COLLABORATION.md)

## Development

Create and activate a local virtual environment, then install the recorded dependency:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r .\requirements.txt
```

Apply database migrations:

```powershell
python .\manage.py migrate
```

With the development server running, open `http://127.0.0.1:8000/recipes/` (or
choose **Open Recipe Library** on the dashboard). Create a collection such as
Sauces, then choose **Add Recipe or Variant → New Recipe**. For the ranch trial,
use Homemade Ranch as the recipe and Wing Ranch as the default preparation.
Yield/servings and notes may be blank; ingredients and instructions accept
multiline text. Use **Add Variant** on the saved recipe for Half Batch.
**Edit Preparation** preserves the earlier content under **Revision History**.
Open an earlier revision and choose **Make This Revision Current** to copy its
preparation into a new current revision while retaining all existing history.

These entries are stored in this computer's ignored `db.sqlite3`; they do not
sync to another computer yet. The library is currently for local development.
No ranch recipe or collection is automatically seeded.

Run the Django development server:

```powershell
python .\manage.py runserver
```

Verify the Django configuration:

```powershell
python .\manage.py check
```

Read `AGENTS.md` and the repository documentation before making implementation or architectural decisions.

Run the dashboard and recipe regression tests with `python manage.py test`.

## Local database backups

From the project root, run with the project environment:

```powershell
.\.venv\Scripts\python.exe backup_database.py
```

The script opens the working database read-only and uses SQLite's backup API to
create a timestamped database in `backups/`. Both the working database and backup
files are ignored by Git. Run it after recipe-entry sessions to capture new data.
Entries saved after a backup need a later backup.

The first backup was opened separately, passed an integrity check, and matched
the recipe data at creation. Restoring into a separate test database is deferred;
no `restore_backup_test.py` exists yet. Backups currently remain on this computer;
an independent copy and tested recovery are still needed.

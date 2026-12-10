Recipe Dashboard helps a household decide what to cook next by combining recipes, preferences, pantry awareness, and cooking history into a single decision-support application.

## Status

Product discovery is complete, and implementation has started. The project is bootstrapped with Python 3.14, Django 5.2 LTS, SQLite, Django templates, HTML, CSS, and limited JavaScript. Detailed application architecture and deployment remain open.

The local recipe library supports manual entry, operator-managed collections,
named variants, and preserved revision history. The dashboard and recipe library
require sign-in. Everyday use is local on 2TEARS, and PythonAnywhere deployment
is paused. See the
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

Use your existing Django account to sign in. For a fresh local database, run
`python manage.py createsuperuser` after applying migrations to create an
operator account with admin access. Select **Log out** on the dashboard or in
the recipe library to end your session. Use HTTPS when hosting the app.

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

On Windows, you can also run **Open Recipe Dashboard.cmd** or use a Start
menu shortcut pointing to it. The launcher starts Django on
`http://127.0.0.1:8000/` and opens a dedicated Edge window. Closing that
window stops the server started by the shortcut. The window uses a separate
Edge profile, so it may ask you to sign in the first time. Stop any manually
started server on port 8000 before using the shortcut.

Verify the Django configuration:

```powershell
python .\manage.py check
```

Read `AGENTS.md` and the repository documentation before making implementation or architectural decisions.

Run the dashboard and recipe regression tests with `python manage.py test`.

### Saved meals

From the dashboard, select **Create a meal** under **Saved Meals**. Give it a
name, pick the entrée, and check one or more additional recipes. Selections use
each recipe's default preparation. Select a saved meal from the dashboard to
see its recipes and open their preparation pages. Select **Edit Meal** to
rename it, change its entrée, or add and remove recipes. Older meals without
recipes are also listed under **Saved Meals** and can be filled in there.
Editing a meal keeps its existing cooking history attached.

On a saved meal, **Ingredient Review** shows the current saved ingredient
lines grouped by preparation. Check the ingredients you already have. Checks
are kept in the current browser tab, including after reloading the page.
Amounts stay as saved and duplicate lines stay separate.

The **Shopping List** below Ingredient Review updates as you check or uncheck
ingredients. It shows only unchecked lines, grouped by recipe, with their saved
amounts and any duplicates kept separate.
Select **Copy Shopping List** to paste the current list into Notes, a message,
or another app as plain text.

### Cooking a saved meal

Select **Start Cooking** on an active saved meal with recipes. The cooking
view opens on the entrée. Select any recipe in the meal to see its current
ingredients and instructions as they were when you started cooking. Select
**Finish Cooking** to record the meal for today with those exact preparations
and return to the dashboard. Opening, browsing, or leaving the cooking view
does not record a meal. Open a date under **Cooking History** on the meal page
to see the recorded preparations and view their revisions. Repeated finishes
on the same day preserve the first recorded preparations.

On a cooking record, choose a **Meal Rating** from 1 to 5 and select
**Save Rating**. To remove a rating, choose the blank option and save again.
Use **View Cooking Record** under **Recently Cooked** to rate or revisit
your latest entry. Ratings are optional and do not affect meal suggestions.

### Half-batch preview

Open a recipe preparation and select **Preview Half Batch**. The preview
halves a single leading measurement in a recognized kitchen unit, including
fractions such as `½ tsp`. Counts, ranges, compound amounts, and lines such
as `salt to taste` stay as written. The preview shows the original yield and
instructions and does not save changes or create a recipe revision.

## PythonAnywhere production settings

The default development commands continue to use `config.settings`. For the
hosted app, select `config.production` by setting `DJANGO_SETTINGS_MODULE`
before loading Django in the PythonAnywhere Web tab's WSGI file. Use the same
settings and environment variables for the hosted management commands.

| Environment variable | Hosted value |
| --- | --- |
| `RECIPE_DASHBOARD_SECRET_KEY` | A separate generated Django secret, kept in the hosting environment. |
| `RECIPE_DASHBOARD_HOST` | The assigned hostname, without a scheme or port. |
| `RECIPE_DASHBOARD_DB_PATH` | An absolute SQLite path outside the Git checkout and web-served directories. Use a separate sample database for the initial deployment. |

Enable **Force HTTPS** on the PythonAnywhere Web tab. The host handles HTTP
redirects and Django sets secure session and CSRF cookies. Django's deployment
check will still flag the missing application-level redirect and HSTS. Check
the actual HTTP-to-HTTPS redirect on the hosted site before using it.

Run `python manage.py collectstatic` with production settings, then map
`/static/` to the checkout's `staticfiles` directory on the Web tab. Verify
the sample site's sign-in, sign-out, protected recipe links, and styling
before transferring any household data.

[PythonAnywhere Django setup](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/) ·
[Force HTTPS](https://help.pythonanywhere.com/pages/ForcingHTTPS/) ·
[Django static files](https://help.pythonanywhere.com/pages/DjangoStaticFiles/)

## Local database backups

From the project root, run with the project environment:

```powershell
.\.venv\Scripts\python.exe backup_database.py
```

The script opens the working database read-only and uses SQLite's backup API to
create a timestamped database in `backups/`. Both the working database and backup
files are ignored by Git. Run it after recipe-entry sessions to capture new data.
Entries saved after a backup need a later backup.

A local restore drill copied the preserved backup to the ignored
`backups/restore_test.sqlite3`, checked SQLite integrity and foreign keys, and
confirmed that the active database hash stayed the same. A verified timestamped
backup was also copied to **iCloud Drive → Cook Book → Recipe Dashboard Backups**.
Downloading and restoring that copy on the other computer remains unverified.
Keep the working database local and use iCloud Drive for completed snapshots.

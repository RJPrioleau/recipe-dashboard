# Repository Instructions

## Project context

- Project name: `Recipe Dashboard`
- Purpose: `A personal recipe discovery and pantry intelligence application that helps users find meals they will enjoy, reduce food waste, manage evolving recipes, and make better cooking decisions.`
- Primary run command: `python manage.py runserver`
- Primary verification command: `python manage.py check`

Replace every angle-bracket placeholder during project setup. Do not leave unresolved placeholders in the committed project copy.

## Collaboration context

Read `docs/COLLABORATION.md` before beginning substantial work. It describes the user's learning goals, preferred teaching style, division of responsibilities between PyCharm and PowerShell, browser ChatGPT update workflow, and relationship between the current project and the independent Developer Playbook repository.

## Requirements discovery before architecture

When product requirements are not yet established, guide the user through requirements discovery before proposing architecture, dependencies, frameworks, tools, or project structure.

Ask one focused question at a time and work backward from the project's intended outcome. Cover the categories that apply:

- **User:** Who operates the product, and who benefits from it?
- **Outcome:** What must the first useful version accomplish?
- **Inputs:** What information drives that outcome?
- **Output:** What does the user receive?
- **Sources:** Where does the product's content or data come from?
- **Lifecycle:** What can users create, view, change, archive, or delete?
- **History:** Which changes or prior states must be preserved?
- **Scope:** What is required now, approved for later, undecided, or only a parking-lot idea?
- **Experience:** Has the user interface been decided?
- **Architecture boundary:** Which technical decisions remain intentionally open?

Do not embed unapproved technical assumptions in the questions. Do not treat parking-lot ideas as requirements or roadmap commitments.

Summarize the resulting product baseline, separate approved requirements from open decisions and non-goals, and obtain explicit user approval before documenting it or proposing implementation architecture.

## Repository documentation

Before making architectural or data-contract changes, inspect the relevant files in `docs/` and the repository root.

- `docs/PRODUCT.md` — approved product definition, scope boundaries, later phases, and open decisions.

Common documents include:

- `README.md` — project purpose, setup, and usage.
- `ROADMAP.md` — project direction, milestones, and architecture when present.
- `docs/COLLABORATION.md` — the preferred teaching and collaboration workflow.

When code changes introduce or alter a durable contract, workflow, architectural boundary, or user-facing behavior, update the relevant project documentation.

## Working-tree safety

Existing and uncommitted changes belong to the user unless clearly established otherwise. Preserve unrelated work, inspect overlapping changes before editing, and never discard changes without explicit approval.

Use small, conceptually focused changes when practical. Verify each meaningful change in proportion to its risk before recommending a commit.

Do not commit or push unless the user explicitly approves it.

## End-of-session workflow

When the user indicates they are finished, asks to wrap up, or says they are switching computers:

1. Summarize the work completed and note unfinished items or known issues.
2. Run relevant tests or checks when practical, and report anything that was not verified.
3. Review `git status --short` and identify the files changed during the session without altering unrelated user changes.
4. Add a concise, self-contained entry to **Handoff details and continuity log** below. It must include the local date, time, and time zone; completed work; important decisions or architectural direction; unfinished work and the exact next task; known issues; and verification performed.
5. Preserve useful information from earlier entries while avoiding repetition of unchanged details.
6. Ask whether the user wants the session changes, including the continuity entry, committed and pushed to `origin`. Never commit or push without explicit approval.
7. After an approved push, report the branch, commit hash, and whether the local branch is synchronized with its upstream.
8. Provide a short continuation note the user can use on another computer, including the latest commit and next task when work remains.

## Machine-switch handoff

The repository documents must contain the handoff context; do not rely on the user remembering details from the previous chat or carrying a separate continuation note.

Before leaving the current computer:

1. Complete the end-of-session workflow above.
2. Ensure the newest handoff entry contains the decisions, unfinished work, exact next task, known issues, and verification needed to resume without the old transcript.
3. After the user approves the commit and push, verify the active branch is synchronized with its upstream.

On the receiving computer, before beginning new work:

1. Ask the user to confirm that the latest changes have been pulled from `origin` if synchronization has not been established.
2. Read this file and `docs/COLLABORATION.md`.
3. Inspect the newest handoff entry, current branch, `git status --short`, and latest commit.
4. Briefly summarize the recovered context, repository state, and proposed next task so the user can confirm the handoff succeeded.
5. Do not overwrite uncommitted work or assume that machine-specific environments, secrets, ignored files, virtual environments, or PyCharm settings transferred through Git.

The user should only need to pull the repository and tell the receiving agent:

> Read the latest handoff details in `AGENTS.md` and continue from there.

## Project-specific instructions

Add durable rules unique to this repository here as they are discovered. Keep reusable personal workflow standards in `docs/COLLABORATION.md`, and keep session-specific state in the continuity log.

- Do not introduce application architecture, dependencies, frameworks, tools, or structural changes without explicit approval; treat parking-lot ideas as unapproved.

## Handoff details and continuity log

This is the authoritative continuing handoff record for AI agents working on this repository from different computers. At every session end or computer switch, add a new entry directly below this explanation, with the newest entry first. Older entries preserve useful decision history. Keep entries concise but preserve decisions and context that cannot be recovered from the code alone. Do not use this section as a general development diary or duplicate information already clear from Git history.

### 2026-12-08 22:37 CST — Local meal workflow through ingredient review

- Completed: Verified local operation on 2TEARS, added Django sign-in and sign-out, and installed a personal Start menu shortcut that starts the app in a dedicated Edge window and stops Django when it closes. Added saved-meal creation and editing with history preserved, ranked dashboard suggestions and cycling, a read-only half-batch preview, and per-recipe ingredient checklists. Applied dashboard migration `0003_mealcomponent` locally after a backup and verified that existing data was preserved.
- Decisions and architecture: Use one computer at a time with a local SQLite working database. PythonAnywhere is paused and was never deployed. The production settings are available for future use. iCloud Drive holds completed backups. Ingredient Review uses saved amounts, keeps duplicates separate, and stores checks in the current browser tab. The 2TEARS shortcut, Edge profile, database, and venv are machine-local.
- Next steps: Confirm the smallest shopping-list workflow with the operator. A proposed first pass displays only unchecked lines from Ingredient Review, grouped by recipe, and keeps saved quantities and duplicates separate. Confirm the export format before implementing export. Resume setup on the other computer when the operator has access again.
- Known issues: Local Edge login works. The cloud recovery drill from the other device remains unverified. The earlier verified iCloud snapshot is in **Cook Book → Recipe Dashboard Backups**. Create a fresh snapshot from the current working database before the next device handoff. Scaling currently previews one half batch at a time and does not feed Ingredient Review.
- Verification: Final run passed 51 tests, Django system checks, and migration consistency checks with no household database change. Earlier Edge smoke tests exercised login and logout, saved-meal creation and editing, ranked suggestions, half-batch preview, and independent duplicate checkboxes that survive a reload. The local restore drill passed, and the iCloud copy matched the verified snapshot by SHA-256 on 2TEARS.

### 2026-09-07 21:04 EDT — Recipe entry finished for the night

- Completed: The operator added more recipes after implementation commit `57aa29a` was pushed. No code changes remained at this wrap-up. Created local backup `backups/recipes_2026-09-07_21-04-41_836667.sqlite3`, containing 4 collections, 15 recipes, 17 variants, and 20 revisions. Updated this handoff for the explicitly authorized commit/push.
- Decisions and architecture: Continue the teaching-focused pace described below. Manual entry remains local; PythonAnywhere Free with SQLite is the approved future shared-hosting direction. Git does not transfer the entered recipes or database backups.
- Next steps: Resume the deferred database restore exercise by guiding creation of `restore_backup_test.py` beside `manage.py`; use the newest available local backup, reject an existing destination, restore into `backups/restore_test.sqlite3`, and verify the restored content without touching the working database. Then plan an independent backup copy, login protection, and shared deployment. The backup named here is local to this computer and must not be assumed present on another machine.
- Known issues: No new application defect reported. Backups are on the same computer; the separate-database restore drill and off-machine recovery remain unverified. Shared hosting and automatic document import are not implemented. Earlier recipe-revision restoration is implemented and manually verified; it is distinct from the deferred database restore exercise.
- Verification: New backup passed SQLite integrity checking and exact row comparisons against all four recipe-library tables in the working database. Application code is unchanged since all 33 tests, Django checks, and migration consistency checks passed earlier tonight; those checks were not repeated for this handoff-only change.

### 2026-09-07 20:09 EDT — Recipe library and local backup; restore exercise deferred

- Completed: Built the approved `recipes` app with Collection, Recipe, Variant, and Revision models, migration, entry/browsing pages, collection creation/renaming, and a dashboard link. New Recipe saves a default preparation; Add Variant selects its parent and preserves independent preparation content. Edits retain prior revisions. Make This Revision Current copies earlier content into a new current revision without deleting history. The operator manually verified Wing Ranch and Half Batch entry, separate ingredients, edit history, and revision restoration. The operator wrote `backup_database.py` with guidance; it uses SQLite's backup API with a read-only source and timestamped files in ignored `backups/`. Updated product, dictionary, roadmap, README, changelog, and ignore rules.
- Decisions and architecture: Manual multiline entry is approved; yield/servings and notes are optional. The operator may classify a reduced batch as a variant without scaling math. PythonAnywhere Free with SQLite is approved for future shared browser access while the desktop is off; free-only budget, monthly renewal accepted, no deployment yet. Offline sync is only a possible later need. The session began hybrid but moved toward teaching: explain before changes, use smaller steps, and let the user write application code while the agent reviews and handles documentation. Do not resume rapid implementation without checking the desired pace.
- Next steps: The operator is continuing manual recipe entry locally and explicitly deferred the backup restoration exercise. When ready, resume by guiding creation of `restore_backup_test.py` beside `manage.py` (not created yet): select an existing backup, guard against a missing source or existing destination, restore into a separate ignored `backups/restore_test.sqlite3`, and verify content without overwriting the working database. Then address an independent backup copy, login protection, and deployment. Do not assume the local database or backups transferred with Git.
- Known issues: Recipes and additional entries remain in this computer's ignored `db.sqlite3`; Git only transfers code/docs. A fresh wrap-up backup was made at 20:11 EDT; entries added afterward need another backup. Same-computer backups do not protect against loss of the computer; a separate-database restore drill and off-machine backup are not yet verified. Shared hosting, access protection, document import, scaling, and archive controls remain unfinished. Recipe-revision restoration is implemented and browser-verified; database backup restoration is a separate unfinished task.
- Verification: All 33 Django tests passed at wrap-up; `manage.py check` passed; `makemigrations --check --dry-run` found no missing migrations; `git diff --check` passed. Recipes migration applied locally. The initial backup `recipes_2026-09-07_16-46-56_491220.sqlite3` passed SQLite integrity checking and exact comparison of 1 collection, 1 recipe, 2 variants, and 4 revisions at creation. Fresh backup `recipes_2026-09-07_20-11-56_605848.sqlite3` passed integrity checking and contains 6 recipes, 8 variants, and 11 revisions. Git ignores the database and backups. User-authorized commit/push resumed after a temporary tool usage-limit interruption.

### 2026-07-28 10:26 EDT — Mark-as-cooked workflow completed

- Completed: Finished the dashboard `Mark as Cooked` workflow from the prior WIP handoff. The form now posts to a dedicated POST-only endpoint, saves valid cooking-history entries, rejects and displays invalid submissions without saving, redirects after success, shows a confirmation naming the meal and date, and immediately recalculates recently cooked and suggested meals. Corrected the date default to use the callable `date.today`, added shared dashboard rendering for GET and invalid POST responses, styled confirmations/forms/errors, cleaned the WIP formatting issues, and added coverage for form action, success/update behavior, invalid future dates, and rejected GET requests. Manual browser verification passed for both a valid entry and a rejected future date.
- Decisions and architecture: Keep the approved separate `home` display view and `mark_as_cooked` mutation view. `mark_as_cooked` is protected by `@require_POST`; invalid forms render the dashboard with HTTP 400 and retain visible errors; valid forms use Django messages and the Post/Redirect/Get pattern. Builder-focused mode was used for this session to gain momentum. A names-first manual recipe catalog was recommended as the next usefulness-oriented slice, but the user ended the session before approving it, so it is not an approved requirement or architecture.
- Next steps: Begin with requirements discovery for the next vertical slice. Revisit whether the operator approves a names-first recipe catalog that supports manually entering a recipe name and primary collection, browsing saved names, and continuing to open existing PDF/Word instructions outside the app. Do not create recipe models, collections, source-document fields, or import architecture until that outcome and remaining requirements are explicitly approved.
- Known issues: No known defect in the completed mark-as-cooked slice. Local `db.sqlite3`, admin accounts, and locally entered meals/history remain ignored by Git and do not transfer between machines. Recipe and meal-component models are still intentionally absent, so real recipe documents and structured meal composition are not yet supported.
- Verification: `python .\manage.py test dashboard` passed all 14 tests; `python .\manage.py check` passed with zero issues; `git diff --check` passed; both dashboard migrations were applied locally; manual browser verification matched expected valid and invalid results. Implementation commit: `f82cb81 Complete mark-as-cooked dashboard workflow`.

### 2026-07-27 21:07 EDT — Mark-as-cooked workflow in progress

- Completed: Replaced the alphabetical dashboard suggestion placeholder with the approved recency rule; never-cooked active meals come first, otherwise the least-recently cooked active meal is selected, with alphabetical tie-breaking. Added tests and documentation for that rule. Added and applied migration `0002_cookinghistoryentry_unique_cooking_history_meal_date.py` so an exact meal/date cooking-history duplicate is invalid. Began the dashboard `Mark as Cooked` workflow: added `MarkAsCookedForm`, active-meal filtering, today default, past-date acceptance, future-date rejection, duplicate validation, dashboard form context, initial template rendering, and tests. The user manually entered local test meals and verified the new suggestion behavior in the browser. Updated the reusable collaboration rule so the user writes application code in teaching-focused mode while the agent handles documentation by default.
- Decisions and architecture: The dashboard form lists active meals only, preselects the current suggestion, permits another active meal, defaults the date to today, accepts past dates, rejects future dates and exact meal/date duplicates, and should redirect after success with a confirmation before recalculating the dashboard. A separate POST-only `mark_as_cooked` view and named URL were approved. Weekly meal planning was recorded only as a parking-lot idea. The existing source collection consists mostly of individual PDF/Word recipes; a names-only catalog may provide value before full structured import, but no new recipe/import architecture was approved in this session.
- Next steps: Resume the interrupted URL/view step. `dashboard/urls.py` now references `views.mark_as_cooked`, but that view does not exist. First add `redirect` and `require_POST` imports to `dashboard/views.py`, implement the minimal `mark_as_cooked` POST view using `MarkAsCookedForm(request.POST)`, save valid submissions, and redirect to `home`. Then change the template form action to `{% url 'mark_as_cooked' %}` and continue test-first development for invalid-form display, confirmation messages, and dashboard recalculation. Also change `MarkAsCookedForm.cooked_on` from `initial=date.today()` to the callable `initial=date.today`, clean the trailing blank line reported in `dashboard/tests.py`, and format the new URL pattern with trailing commas.
- Known issues: This handoff intentionally preserves a mid-step WIP state because the session ended abruptly. `python manage.py check` and the dashboard test suite currently fail during URL loading with `AttributeError: module 'dashboard.views' has no attribute 'mark_as_cooked'`. The template currently posts to `/`, invalid-form rendering and success messages are not implemented, and the new URL is incomplete until its view exists. Local `db.sqlite3` and its admin/test data are ignored by Git and will not transfer between machines.
- Verification: Before adding the unfinished URL, 10 dashboard tests passed and `python manage.py check` passed. Migration `0002` applied successfully to the local database. At handoff, both the check and tests fail at URL import for the documented missing view. `git diff --check` also reports a trailing blank line at EOF in `dashboard/tests.py`. Latest completed commits before this WIP handoff are `fe23ef2 Improve dashboard meal suggestions` and `b719a2d Prevent duplicate cooking history entries`.

### 2026-07-24 22:46 EDT — First data-backed dashboard slice

- Completed: Added the first Phase 2 data-backed dashboard slice. The dashboard now has `Meal` and `CookingHistoryEntry` models, Django admin registration, initial migration `dashboard/migrations/0001_initial.py`, real database-backed home-view queries, empty dashboard states, two focused dashboard tests, and a small stylesheet-backed layout. The user created local admin test data and manually verified the admin and dashboard page.
- Decisions and architecture: Approved first Phase 2 slice is admin-managed `Meal` plus `CookingHistoryEntry` feeding the home dashboard. `CookingHistoryEntry.meal` uses `models.PROTECT` so cooking history remains meaningful if deletion behavior is later considered. Suggestion behavior is intentionally simple for now: first active meal alphabetically, with a clear explanation that this is the current rule. No recipe models, meal components, ingredient review, shopping list, cooking session flow, or advanced recommendation logic have been approved yet.
- Next steps: Begin the next Phase 2 slice by replacing the temporary alphabetical suggestion rule with the smallest approved suggestion rule, likely "suggest the active meal cooked least recently and avoid suggesting the most recently cooked meal when another active meal exists." Confirm the rule with the user before changing code.
- Known issues: The suggestion algorithm is intentionally placeholder logic. Dashboard data entry currently depends on Django admin. Local `db.sqlite3` contains user-created dev data and is ignored by Git, so another machine will need its own local test data or fixtures later. Several product and technical decisions remain open, including recipe models, meal components, custom meals, import workflow, ingredient review, shopping-list export, and cooking sessions.
- Verification: `python .\manage.py check` passed with zero issues; `python .\manage.py test dashboard` passed two tests; `git diff --check` passed before the committed code changes; manual admin/browser verification confirmed `Meals`, `Cooking history entries`, recently cooked meal display, and suggested meal display. Latest completed commits before this handoff entry: `7ccfb9c Improve dashboard admin usability`, `fa26a29 Add meal history models for dashboard`, `4b03ff8 Add basic dashboard styling`, and `9d04891 Render dashboard summary from temporary data`.

### 2026-07-24 15:55 EDT — Template page and Surface setup

- Completed: Cloned the repository into the Surface Pro standard workspace at `C:\Users\ridin\Python-Projects`, recreated `.venv` with Python 3.14.6, installed Django 5.2.16, verified PyCharm uses the project interpreter, replaced the temporary home response with `dashboard/templates/dashboard/home.html`, updated the focused view test, and marked Phase 1 complete in the roadmap and changelog.
- Decisions and architecture: Phase 1 application bootstrap is complete. Continue using PowerShell for filesystem operations, Git, application commands, and verification; use PyCharm keyboard shortcuts for file navigation and editing. Keep `config` responsible for project routing and `dashboard` responsible for the home page. No domain models, new apps, or detailed Phase 2 architecture have been approved.
- Next steps: On the desktop, pull `main`, recreate or activate the machine-local virtual environment as needed, read this file and `docs/COLLABORATION.md`, then begin Phase 2 planning by reviewing `docs/PRODUCT.md` and `docs/DATA_DICTIONARY.md` and obtaining explicit approval for the smallest first usable-workflow vertical slice before changing models or application structure.
- Known issues: Detailed application architecture, data model, suggestion-selection behavior, and several product rules remain open. The current dashboard is intentionally minimal and has no styling or live data.
- Verification: `python -m py_compile .\dashboard\views.py .\dashboard\tests.py` completed silently; `python .\manage.py test dashboard` passed one test; `python .\manage.py check` passed with zero issues; `/` displayed `Recipe Dashboard` and `Choose what to cook next.` in the browser; `git diff --check` passed.

### 2026-07-23 22:44 EDT — First dashboard vertical slice

- Completed: Verified the default Django page, created and registered the `dashboard` app, added a project-to-app URL boundary, implemented a temporary home response at `/`, preserved the Django admin at `/admin/`, and added a focused home-view test. Added PyCharm file-navigation shortcuts to the independent Developer Playbook repository.
- Decisions and architecture: Keep `config` responsible for project-level routing and delegate dashboard routes to `dashboard/urls.py`. Refer to routes by name in tests so URL paths can change without rewriting callers. Continue with the user typing implementation changes for learning while the agent explains, reviews, and verifies.
- Next steps: Replace the temporary `HttpResponse` in `dashboard/views.py` with `render(request, "dashboard/home.html")`, create the first dashboard template, update the focused test to assert durable page behavior, and verify it in both the test suite and browser. Do not introduce domain models or additional apps without explicit approval.
- Known issues: The home page is temporary plain text and has no template, styling, dashboard data, or domain model. No admin user exists, which is expected. Detailed application architecture remains intentionally open.
- Verification: `python manage.py check` passed with zero issues; `python manage.py test dashboard` passed one test; `/` displayed `Recipe Dashboard is running.`; `/admin/` displayed the Django admin login; `Ctrl+C` stopped the development server; `git diff --check` passed before handoff preparation.

### 2026-07-22 22:27 EDT — Django bootstrap started

- Completed: Approved Django 5.2.16 LTS with Python 3.14.6, created `.venv`, recorded Django in `requirements.txt`, generated the Django `config` project and `manage.py`, created the ignored local SQLite database, and applied all built-in Django migrations. Updated `.gitignore` for Python, the virtual environment, SQLite, secrets, PyCharm, and private conversation exports.
- Decisions and architecture: Use Django 5.2 LTS, SQLite, Django templates, HTML, CSS, and limited JavaScript. Keep `config` limited to project configuration. Create only a `dashboard` app for the first vertical slice; do not create recipe or meal apps until their code ownership is intentionally designed. The user is typing commands and edits for learning while the agent guides and verifies; roles change only when the user requests it.
- Next steps: From the repository root with `.venv` activated, run `python manage.py runserver`, open `http://127.0.0.1:8000/`, confirm the default Django success page, and stop the server with `Ctrl+C`. Then create the `dashboard` app, one custom home page, one URL route, and one focused Django test.
- Known issues: The development server and browser page have not been verified. No Recipe Dashboard app, custom page, domain model, or application test exists yet. Detailed application architecture remains intentionally open beyond the approved bootstrap boundary.
- Verification: `python manage.py check` passed with zero issues. `python manage.py showmigrations --plan` showed all built-in `admin`, `auth`, `contenttypes`, and `sessions` migrations applied. `db.sqlite3`, `.venv`, `.idea`, and `docs/ChatGPT_Conversations` are ignored. No browser or server verification was performed.

### Entry format

```text
### YYYY-MM-DD HH:MM TZ — Short session title

- Completed: What changed during the session, including relevant files or commits.
- Decisions and architecture: Important agreements, boundaries, reasoning, or future direction.
- Next steps: Unfinished work and the exact first task for the next session.
- Known issues: Bugs, risks, blockers, unverified assumptions, or intentionally deferred work.
- Verification: Tests, commands, manual checks, and results; state clearly what was not tested.
```

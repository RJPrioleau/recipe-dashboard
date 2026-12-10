# Changelog

This file records meaningful changes to Recipe Dashboard.

## Unreleased

### Changed

- Dashboard suggestions prefer meals with recipes and use the existing
  recency rule within the preferred group.

### Added

- Added optional 1–5 ratings on cooking records.

- Cooking history now preserves the preparations selected at Start Cooking
  when the operator selects Finish Cooking.

- Added Start Cooking and Finish Cooking for saved meals. Browse recipes
  freely and record cooking history on explicit completion.

- Added Copy Shopping List to copy unchecked ingredients as plain text
  grouped by recipe.

- Added a shopping list that updates as ingredients are checked or unchecked,
  keeping saved amounts and duplicate lines separate within recipe groups.

- Added Ingredient Review on saved meals with separate, tab-local checkboxes
  for each recipe's saved ingredient lines.

- Added a half-batch preview that scales clear ingredient measurements
  without saving a revision.

- Added Suggest Another Meal to browse eligible meals in rank order without
  recording cooking history.

- Added Edit Meal for updating names and recipes, including filling in older
  meals while preserving their cooking history.

- Added saved meals with an entrée and at least one additional recipe, plus
  dashboard links to meal details and their preparations.

- Added separate production settings for PythonAnywhere with an external
  secret, an explicit host and SQLite path, secure cookies, and collected static files.

- Added Django sign-in and sign-out for the dashboard and recipe library,
  including protection for direct links and write actions.

- Added the user-written SQLite backup script with timestamped, Git-ignored
  local backups. Initial backup integrity/content verified; database restore
  exercise deferred while the operator continues recipe entry.

- Added Make This Revision Current to restore earlier preparation content as a
  new revision while preserving the entire variant history.

- Added the local recipe library with manual entry, collection creation/renaming,
  collection filtering, default/named variants, optional yield, and multiline
  preparation content. Edits preserve viewable revisions; stale edits are rejected.
- Added recipe-library regression tests and the initial recipes migration.
- Recorded the approved free PythonAnywhere/SQLite hosting direction; shared
  deployment and backup/restore remain unfinished.

- Initialized the local Git repository with `main` as the default branch.
- Created and connected the public GitHub repository.
- Added reusable AI collaboration instructions and workflow documentation.
- Defined the approved product baseline and scope boundaries.
- Added the initial repository README and roadmap.
- Completed product discovery and documented the approved Version 1 workflow and domain vocabulary.
- Approved Python, Django 5.2 LTS, SQLite, Django templates, HTML, CSS, and limited JavaScript.
- Added the initial Django project configuration, dependency record, and local environment ignore rules.
- Added the initial dashboard app, home route, and focused view test.
- Replaced the temporary home response with the first rendered dashboard template.

# Roadmap

This roadmap records approved product outcomes and implementation milestones. Approved technical direction is documented in `docs/PRODUCT.md`; detailed architecture still requires explicit approval.

## Phase 0 - Repository and Product Foundation

Status: Complete

- [x] Create the local Git repository.
- [x] Create and connect the public GitHub repository.
- [x] Add reusable AI collaboration documentation.
- [x] Define the initial product baseline.
- [x] Review and commit the initial documentation.
- [x] Document the proven GitHub CLI project-creation workflow in the Developer Playbook.

## Phase 1 - Application Bootstrap

Status: Complete

- [x] Approve Python, Django 5.2 LTS, SQLite, Django templates, HTML, CSS, and limited JavaScript.
- [x] Create and activate the local virtual environment.
- [x] Record Django 5.2.16 in `requirements.txt`.
- [x] Generate the Django project configuration.
- [x] Create the local SQLite database and apply built-in migrations.
- [x] Establish the initial run and verification commands.
- [x] Run the development server and verify the default Django page in a browser.
- [x] Create the `dashboard` app as the first vertical slice.
- [x] Replace the default page with a custom Recipe Dashboard page.
- [x] Add and run the first focused Django test.

## Phase 2 - First Usable Workflow

Status: In progress

The dashboard and Mark as Cooked slices are complete. The next approved
milestone is the first useful recipe library defined in `docs/PRODUCT.md`:

- [x] Manual recipe entry and collection creation/renaming (local).
- [x] Browse by collection and read complete recipes (local).
- [x] Default and named variants with viewable revision history (local).
- [x] Create a saved meal from existing recipes and open it from the dashboard (local).
- [x] Edit new and older meals while preserving cooking history (local).
- [x] Prefer meals with attached recipes in dashboard suggestions (local).
- [x] Browse other eligible suggestions in ranking order (local).
- [x] Preview a half batch of one recipe preparation without saving changes (local).
- [x] Review saved ingredients by recipe and check off available items (local).
- [x] Show unchecked ingredients in a shopping list grouped by recipe (local).
- [x] Copy the shopping list as plain text grouped by recipe (local).
- [x] Open a saved meal for cooking, switch recipes, and record explicit completion (local).
- [x] Preserve the recipe variants and revisions used in a completed meal (local).
- [x] View and edit an optional 1–5 rating on each cooking record (local).
- [ ] Shared online access from desktop and Surface with preserved recipe data.

PythonAnywhere's free plan with SQLite is approved for initial shared hosting.
The dashboard and recipe library require sign-in. The 2TEARS Start menu
launcher opens the local app in Edge and stops its server when the window closes.
The separate production settings were verified locally, and the operator paused
PythonAnywhere deployment while using the app locally. A local restore drill
passed and a verified backup was copied to iCloud Drive. Recovery on the other
computer remains unverified.
The approved `recipes` app and multiline preparation entry are implemented
locally. On 2026-09-07, the operator verified browser entry by copying and
pasting Wing Ranch, adding Half Batch as a variant, checking that each showed
its own ingredients, and editing notes to confirm earlier revisions remained
viewable.
A names-only catalog is no longer the proposed next slice. Document
import and the broader meal workflow follow; archive-and-restore is planned
later, and offline synchronization remains a possible future need.

Deliver the approved end-to-end Version 1 workflow documented in `docs/PRODUCT.md`, from an explainable complete-meal suggestion through ingredient review, cooking-session completion, and cooking history.

Build this phase as small vertical slices. Resolve remaining product and architectural decisions before implementing the behavior they affect.

## Phase 3 - Pantry Tracking

Status: Approved for later

Add basic pantry tracking after the first usable recipe-discovery version.

Detailed requirements have not been defined.

## Phase 4 - Food-Waste Guidance

Status: Approved for later

After pantry tracking exists, help the operator identify ingredients that should be used soon.

Detailed requirements have not been defined.

## Parking Lot

Parking-lot ideas and their non-commitment boundary are maintained in `docs/PRODUCT.md`.

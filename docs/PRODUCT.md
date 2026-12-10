# Product Definition

## Core Product Principle

Recipe Dashboard manages meals, not just recipes.

Recipes are reusable building blocks that each represent one prepared item.

Meals combine multiple recipes into a complete dining experience.

The dashboard, cooking history, meal suggestions, and future planning features operate primarily on meals.

## Product Philosophy

Recipe Dashboard is a decision-support application.

It recommends and organizes information, but the operator always decides what to cook.

Recommendations should assist decision-making rather than replace it.

Recipe Dashboard organizes cooking the way people naturally think about meals—not the way recipes are traditionally stored.

Recipe Dashboard is an assistant, not an autopilot.

The application helps the operator decide what to cook, organize recipes into meals, prepare ingredients, and track cooking progress.

At every stage, the cook remains in control.

The application never forces a cooking order, locks navigation, or assumes there is only one correct way to prepare a meal. The operator can move between recipes and cooking steps at any time.

The application provides organization, memory, and guidance while respecting the cook's experience and preferences.

## Purpose

Recipe Dashboard is a personal recipe discovery and pantry intelligence application that helps users find meals they will enjoy, reduce food waste, manage evolving recipes, and make better cooking decisions.

## Intended User

Recipe Dashboard has one operator and is used for the benefit of that operator's household.

Multi-user accounts and independent household-member access are not approved requirements.

## Primary Interface

The application's primary interface is a dashboard that helps the operator decide what to cook next. The dashboard presents recent cooking history, a suggested next meal, and the reasoning behind that suggestion.

## Home Dashboard

The application's primary interface is a dashboard intended to help the operator quickly decide what to cook next.

The dashboard displays:

- The most recently cooked meal.
- The date the meal was cooked.
- A suggested next meal.
- The last date the suggested meal was cooked.
- A brief explanation of why the meal was suggested.

### Current Dashboard Suggestion Rule

The current dashboard suggestion uses a simple, deterministic recency rule:

1. Consider active meals only.
2. If any active meals have recipes attached, choose from those meals. Otherwise, use the active name-only meals.
3. Within that group, prefer meals that have never been cooked.
4. When multiple meals have never been cooked, choose the first alphabetically.
5. Otherwise, choose the meal cooked least recently.
6. Break equal-date ties alphabetically.
7. When only one eligible meal exists, suggest it even if it is the most recently cooked meal.

**Suggest Another Meal** shows the next eligible meal in this order and
preselects it in Mark as Cooked. Browsing suggestions does not record a
cooking event. The dashboard indicates when the last eligible option is shown
and lets the operator return to the first suggestion.

This is the approved rule for the current dashboard slice, not the final
recommendation strategy. Future pantry and food-waste work may prioritize meals
that use recently purchased ingredients or ingredients that should be used
before they spoil.

## Cooking History

Opening or viewing a meal or recipe does not count as cooking it.

The operator explicitly records that a meal was cooked through an action such as `Mark as Cooked`.

The operator may mark any active meal as cooked, even when the meal was prepared
without first opening or following the dashboard suggestion. This allows
off-dashboard cooking to restart that meal's recency cycle accurately.

The cooking date defaults to today and remains editable so the operator can
record a meal cooked on an earlier date. Future cooking dates are rejected
because `Mark as Cooked` records an event that has already happened.

The dashboard's `Mark as Cooked` form lists active meals only. It preselects the
currently suggested meal while allowing the operator to choose any other active
meal.

After a valid submission, the application creates the cooking-history entry,
redirects to the dashboard, displays a confirmation naming the meal and cooking
date, and shows the recalculated recent meal and suggestion.

The application rejects an exact duplicate cooking-history entry for the same
meal and cooking date. Supporting multiple intentional cooking events for one
meal on one date may be reconsidered if a real use case arises.

Each cooking-history entry records at least:

- The meal that was cooked.
- The date it was cooked.

The information used to generate and explain meal suggestions will be defined during later product and technical planning.

## First Useful Recipe Library — Approved 2026-09-07

This is the next delivery milestone, before the broader meal workflow below.
It replaces the proposed names-only catalog with recipes the operator can cook
from. The broader approved product scope remains in place.

- Manually enter a recipe name, primary collection, ingredients, and
  instructions. Yield or servings and notes are optional.
- Create and rename collections. Every recipe belongs to exactly one primary
  collection; Drinks, Sauces, and Entrées are examples, not a fixed list.
- Browse by collection and open complete recipe details.
- Keep one default preparation and optional named variants, each with its own
  preparation content.
- Choose New Recipe or Variant of an Existing Recipe when entering content.
  For a variant, select the parent recipe and enter a variant name. Add Variant
  from a recipe's page preselects that parent. Variants inherit the collection
  from their recipe.
- The operator may save a reduced batch as a variant, such as Half Batch under
  Homemade Ranch. No exact scaling calculation or proportion comparison is
  required to classify it as a variant.
- Edit preparations while preserving earlier revisions for viewing. Improving
  ranch by adding dill is an update; keeping a thinner buttermilk salad ranch
  alongside a thicker wing dip is a separate variant. The operator's intent
  determines the distinction.
- Access the same saved recipes from both the desktop and Surface. Internet
  access is acceptable initially; separate machine-local recipe databases do
  not fulfill this outcome.
- Hosting must fit a free-only budget and keep the app accessible when the
  desktop is powered off. Hosting on the operator's desktop does not fulfill
  this requirement. PythonAnywhere's free plan with SQLite is approved as the
  initial hosting direction; deployment has not yet been performed.
- Preserve recipes, variants, and earlier revisions. Deletion is not part of
  this milestone. Archive-and-restore is planned for later; its detailed
  behavior remains open.

Manual entry, including copying from existing PDF/Word files, is sufficient.
Document import remains part of the broader workflow, not this milestone.
Offline access and synchronization are possible future needs, not a committed
implementation. Meal composition, scaling, shopping lists, and cooking sessions
are not prerequisites for this recipe-library milestone.

### Approved Initial Hosting Direction

Use PythonAnywhere's free plan with SQLite for the shared online app. Both
computers will access that app through a browser. Development remains local;
the hosted database will hold the shared recipe collection. A future hosting
or database upgrade may be considered if needed, but no paid upgrade is approved.

The operator accepted this starting direction after discussion of monthly free
web-app renewal, the shared 512 MiB disk allowance, SQLite performance limits,
and the need for independent downloadable backups and verified restoration.
Current provider references: [free account limits](https://help.pythonanywhere.com/pages/FreeAccountsFeatures),
[renewal policy](https://blog.pythonanywhere.com/129/), and
[database guidance](https://help.pythonanywhere.com/pages/KindsOfDatabases).

Access protection and backup and recovery implementation remain open. Provider
selection does not establish a deployed service. Verify hosting compatibility
and recovery before transferring the real recipe collection.

### Initial Recipe Library Implementation

The approved `recipes` Django app owns Collection, Recipe, Variant, and Revision.
Project routing exposes it at `/recipes/`; the dashboard links to the library.
Ingredients, instructions, and notes are multiline plain text, and yield is
optional free text. Structured ingredient quantities and scaling come later.

Creating a recipe saves its default variant and first revision together in one
database transaction. Named variants have separate revision histories. Editing
preparation content inserts a new revision; previous revisions remain viewable
without modifying those snapshots. Make This Revision Current on an earlier
revision copies its yield, ingredients, instructions, and notes into a new
current revision of the same variant. All prior revisions remain preserved.
Restoration uses a dedicated POST action; viewing history never restores it.
The current revision does not offer restoration.
Unchanged edit submissions do not add a revision. An edit
based on an outdated revision is rejected with the submitted text retained so
the operator can reconcile it with the current preparation.

The library supports collection creation/renaming and browsing by collection.
Variant names must be unique within their recipe. Saved parent records are
protected from deletion by dependent records, and the library exposes no
deletion action. Revision preservation applies to preparation content;
collection renames do not create preparation revisions. Recipe/variant renaming,
changing the default, history comparison, and archival controls are
not implemented in this slice.

This slice runs against the local development database and uses Django sign-in
for the dashboard and recipe library. Shared hosting and a tested downloadable
backup and restore workflow remain pending.

## First Usable Outcome

The first usable version provides one complete workflow:

1. Open the dashboard and receive an explainable suggestion for a complete saved or imported meal.
2. Accept the suggestion, request another eligible suggestion, browse saved meals, or assemble a custom meal.
3. Review the recipes and variants included in the selected meal.
4. Scale individual recipes when needed without changing the saved recipes.
5. Review combined ingredients and mark which ones are already available.
6. Export the missing ingredients as a shopping list.
7. Start a cooking session and move freely among the included recipes and cooking steps.
8. Explicitly complete the cooking session, record the meal in cooking history, and optionally rate it.
9. Decide whether a custom or modified meal should be saved for future use.

The first usable version also allows the operator to browse and filter recipes, open complete recipe details, create recipes manually, and import recipes from PDF or Word documents through a review-and-correct workflow.

The application suggests complete meals that already exist as approved meal combinations. It does not invent new combinations of recipes in the first usable version.

## Approved Meal Behavior

The local saved-meal slice lets the operator create a named meal from the
dashboard, designate an entrée, and choose at least one different recipe.
Each component references the recipe's default variant at creation. The
dashboard links to meal details and their preparations. The operator can
open any meal from Saved Meals and edit its name, entrée, and additional
recipes, including filling in a name-only meal. Edits update the existing
meal and preserve its history and active status.

- Meals are assembled from multiple reusable recipes.
- Each meal contains one entrée and at least one additional recipe.
- A saved meal may be modified for one cooking session without immediately changing the saved meal.
- The completed cooking record reflects the recipes and variants actually cooked.
- After cooking and review, the operator may approve saving a custom or modified combination as a reusable meal or updating an existing meal.
- Custom meals are never saved automatically.

## Approved Recipe Organization

- Every recipe belongs to exactly one primary recipe collection.
- Secondary organization uses tags rather than additional primary collections.
- Every recipe has one required default variant.
- Additional variants are optional.
- Meaningful improvements to a variant create revisions, while intentionally different preparations create variants.
- Prior revisions remain viewable.

## Approved Recipe Scaling

Scaling operates on individual recipes rather than automatically scaling an entire meal.

The operator may select a percentage or target yield. The same scale factor is applied consistently to all scalable ingredients in that recipe so its proportions remain balanced.

Calculated quantities are converted into practical standard kitchen measurements after scaling. Scaling creates a temporary cooking view and does not overwrite the saved recipe.

Some ingredients require special scaling behavior, including whole-unit ingredients, ingredients used to taste or as needed, and non-scalable ingredients. The exact normalization and exception rules remain open product decisions.

The initial **Half-batch preview** works on one saved preparation. It halves
clear leading measurements in recognized kitchen units and leaves ambiguous
or unmeasured lines as written. It shows the original yield and instructions
alongside the ingredient preview. Opening it creates no saved changes.

## Approved Ingredient Review and Shopping Behavior

The first local checklist appears on the saved-meal page. It shows each
preparation's current saved ingredient lines with separate checkboxes for what
is available. Checks are temporary to the browser tab. This slice keeps the
saved quantities and displays duplicate lines separately.

The **Shopping List** on the same meal page shows the unchecked lines, grouped
by recipe. It uses the same saved amounts and keeps duplicates separate.
The list updates when the operator changes a checkbox. **Copy Shopping List**
copies those same lines to the clipboard as plain text with recipe headings.

- Ingredient review combines the requirements from every selected recipe variant in the meal.
- The operator manually marks ingredients as already available or still needed; automatic pantry inventory is not required.
- Compatible duplicate ingredients are combined into one shopping total while preserving a breakdown showing which recipe uses each amount.
- Meaningfully different forms of an ingredient remain separate.
- Required seasonings always appear in ingredient review and shopping lists.

## Approved Cooking Session Behavior

The first local cooking view opens from an active saved meal with recipes.
It starts with the entrée, pins the selected variants and current revisions
for that cooking run, and lets the operator switch freely between them.
**Finish Cooking** records those preparations and the meal name for today and
returns to the dashboard. Browsing does not record history. The meal's
Cooking History links to past preparations, which remain available after
later edits. Finishing can add preparations to a same-day entry that had
none. A completed record retains its first captured preparations.

Each cooking record can have an optional 1–5 meal rating. The operator can
view, change, or clear that rating from the record. Ratings do not affect
the dashboard's current suggestion rule.

- A cooking session represents the active preparation of one selected meal.
- Cooking steps are displayed in a suggested order, but the operator may move freely among recipes and steps.
- Completing every checkbox is not required.
- The operator may complete a cooking session while steps remain unchecked.
- Cooking history is created only when the operator explicitly completes the session.

## Approved Recipe Import Behavior

The first usable version supports manual recipe creation and import from PDF and Word documents.

The operator's existing collection is primarily made up of PDF and Word
documents containing individual recipes. Some source documents may contain
multiple prepared items and require a later review decision about splitting
them into separate recipes.

An imported document is a source used to create a draft structured recipe. The operator reviews and corrects extracted names, yields, ingredients, instructions, notes, equipment, times, and source information before approving the recipe as ready to cook.

Perfect automatic extraction is not required. The original document remains attached or referenced for comparison.

## Approved Recipe Sources

The first usable version includes:

- A personal recipe collection
- External recipe sources

The external source and its access method have not been selected.

## Personal Recipe Capabilities

The first usable version allows the operator to:

- Add a personal recipe
- View a personal recipe
- Edit a personal recipe
- Create optional variants
- Access prior revisions after a recipe variant is meaningfully edited

Archiving and deletion behavior have not been approved.

## Approved Discovery Filters

The first usable version supports filtering based on:

- Household likes and dislikes
- Previous ratings or cooking history
- Preparation time or effort

The way this information is captured and stored remains undecided.

## Approved Later Phases

### Pantry Tracking

Add basic pantry tracking after the first usable recipe-discovery version.

### Food-Waste Guidance

After basic pantry tracking, help the operator identify ingredients that should be used soon.

## Parking-Lot Ideas

### Weekly Meal Planning

A future weekly planning view could suggest meals for the upcoming week so the
operator can plan a grocery trip. The operator could override any suggested day
by choosing a specific saved meal for that date, such as assigning a meal to
Wednesday.

This idea is not approved for the first usable version or committed to a
specific later phase. Detailed requirements, including how suggestions,
shopping lists, changes of plan, and completed cooking events interact, remain
open.

## Not Required in the First Usable Version

- Multiple user accounts
- Independent household-member access
- Automatic recipe ranking
- Pantry tracking
- Food-waste guidance
- Artificial intelligence
- Automatically generated recipe combinations
- Coordinated cooking timelines
- Forced sequential cooking steps
- Automatic timers
- Grocery-store integration
- Apple Notes integration
- Nutrition tracking
- Ingredient cost analysis
- Meal calendars
- Automatic ingredient substitutions
- Dietary-restriction or allergy filters
- Cuisine filters
- Meal-context filters

Items in this section are not automatically approved for later development.

## Open Product Decisions

- Detailed user-interface and interaction design
- External recipe source
- External recipe access method
- Recipe archiving behavior
- Recipe deletion behavior
- Whether recipe-level ratings belong in a later version
- Suggestion behavior beyond the current recency-based dashboard rule
- Recipe scaling normalization and exception rules
- Exact imported-document extraction and review behavior
- How an external or imported source becomes a complete suggestible meal and its component recipes
- Shopping-list export formats

## Open Technical Decisions

- Application architecture
- Detailed data model
- Exact dependency versions
- Project and application structure
- Document-extraction libraries
- Recipe-scaling implementation
- Deployment approach
- Run command
- Verification command

Technical decisions require explicit approval after the repository documentation has been reviewed.

## Approved Initial Technical Direction

- Language: Python
- Web framework: Django
- Initial database: SQLite
- Frontend: Django templates, HTML, CSS, and limited JavaScript
- Primary development environment: PyCharm
- Version control: Git and GitHub

SQLite is the initial local database. Moving to PostgreSQL may be considered later if deployment, concurrency, or multiple-user requirements justify it.

## Parking Lot

Items added here are ideas only. They are not approved requirements or roadmap commitments.

- Walmart integration
- ingredient cost tracking
- equipment awareness
- shopping optimization
- ingredient substitutions
- expiration awareness
- repeat cooldowns
- leftovers
- guided cooking mode
- coordinated meal timelines
- generated meal combinations

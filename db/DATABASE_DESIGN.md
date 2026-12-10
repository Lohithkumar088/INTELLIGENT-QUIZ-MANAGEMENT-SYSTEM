# Database design

## Authority and engine

The models in `users/models.py` and `quizzes/models.py` plus their Django migrations define the schema. The configured default is SQLite. `schema.sql` is a schema snapshot only and must not replace migration history.

## Relationships and normalization

- A Django user has at most one profile through a unique one-to-one relation.
- Category owns subcategories and legacy quiz records; each legacy quiz references one category and one subcategory; each legacy question belongs to one quiz.
- A learner has many quiz attempts, activities, and feedback records.
- An attempt has many user answers. Each answer points to one generated AI question.
- Feedback points to a user and generated question.
- Generated AI questions and attempts store category/subcategory labels as strings. These duplicate taxonomy names to support the current workflow without category foreign keys; this can create label drift and is a future schema consideration.

## Constraints

Django foreign keys use `CASCADE` on the current app relations. Profile's one-to-one field enforces one profile per user. Django auth tables enforce their own uniqueness, including usernames and permission mapping pairs. The app currently has no database-level uniqueness constraint preventing duplicate AIQuestion content, duplicate user feedback rows, or multiple answers for the same attempt/question; application logic reuses questions and updates answers where applicable.

## Normal forms and trade-offs

Taxonomy, quiz, question, user, attempt, and answer concepts are stored separately. Attempt/AI question category labels and JSON options are intentional denormalized/flexible fields. Storing the selected question manifest only in the session limits robust recovery after session loss. These are current design choices and limitations, not a claim of a fully normalized or concurrency-safe schema.

## Indexes

Foreign-key and Django auth indexes are present in SQLite. No custom index additions were made during this refactor; query-specific indexing should be based on measured production query plans and data volume.

## Table inventory

The local schema snapshot contains 20 tables: Django auth/admin/content-type/session/migration tables and application tables for profiles, categories, subcategories, quizzes, questions, generated questions, attempts, answers, activities, and feedback. `DATA_DICTIONARY.md` documents columns and indexes.

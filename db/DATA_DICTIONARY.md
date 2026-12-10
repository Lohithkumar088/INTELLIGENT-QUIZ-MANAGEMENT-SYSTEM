# Data dictionary

This inventory was generated from the current SQLite schema and Django model metadata. It contains no application rows. Django migrations remain authoritative.

SQLite storage types are shown. ORM defaults and validation rules are applied by Django unless a database constraint is listed.

## `auth_group`

Groups are a generic way of categorizing users to apply permissions, or

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `name` | `varchar(150)` | no | no | `—` | `—` | max length 150; unique |

Indexes: `sqlite_autoindex_auth_group_1` on (name) UNIQUE.

## `auth_group_permissions`

Group_permissions(id, group, permission)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `group_id` | `INTEGER` | no | no | `—` | `auth_group.id` | — |
| `permission_id` | `INTEGER` | no | no | `—` | `auth_permission.id` | — |

Indexes: `auth_group_permissions_permission_id_84c5c92e` on (permission_id); `auth_group_permissions_group_id_b120cbf9` on (group_id); `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` on (group_id, permission_id) UNIQUE.

## `auth_permission`

The permissions system provides a way to assign permissions to specific

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `content_type_id` | `INTEGER` | no | no | `—` | `django_content_type.id` | — |
| `codename` | `varchar(100)` | no | no | `—` | `—` | max length 100 |
| `name` | `varchar(255)` | no | no | `—` | `—` | max length 255 |

Indexes: `auth_permission_content_type_id_2f476e4b` on (content_type_id); `auth_permission_content_type_id_codename_01ab375a_uniq` on (content_type_id, codename) UNIQUE.

## `auth_user`

Users within the Django authentication system are represented by this

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `password` | `varchar(128)` | no | no | `—` | `—` | max length 128 |
| `last_login` | `datetime` | no | yes | `—` | `—` | blank allowed |
| `is_superuser` | `bool` | no | no | `False` | `—` | — |
| `username` | `varchar(150)` | no | no | `—` | `—` | max length 150; unique |
| `last_name` | `varchar(150)` | no | no | `—` | `—` | max length 150; blank allowed |
| `email` | `varchar(254)` | no | no | `—` | `—` | max length 254; blank allowed |
| `is_staff` | `bool` | no | no | `False` | `—` | — |
| `is_active` | `bool` | no | no | `True` | `—` | — |
| `date_joined` | `datetime` | no | no | `timezone.now` | `—` | — |
| `first_name` | `varchar(150)` | no | no | `—` | `—` | max length 150; blank allowed |

Indexes: `sqlite_autoindex_auth_user_1` on (username) UNIQUE.

## `auth_user_groups`

User_groups(id, user, group)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `user_id` | `INTEGER` | no | no | `—` | `auth_user.id` | — |
| `group_id` | `INTEGER` | no | no | `—` | `auth_group.id` | — |

Indexes: `auth_user_groups_group_id_97559544` on (group_id); `auth_user_groups_user_id_6a12ed8b` on (user_id); `auth_user_groups_user_id_group_id_94350c0c_uniq` on (user_id, group_id) UNIQUE.

## `auth_user_user_permissions`

User_user_permissions(id, user, permission)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `user_id` | `INTEGER` | no | no | `—` | `auth_user.id` | — |
| `permission_id` | `INTEGER` | no | no | `—` | `auth_permission.id` | — |

Indexes: `auth_user_user_permissions_permission_id_1fbb5f2c` on (permission_id); `auth_user_user_permissions_user_id_a95ead1b` on (user_id); `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` on (user_id, permission_id) UNIQUE.

## `django_admin_log`

LogEntry(id, action_time, user, content_type, object_id, object_repr, action_flag, change_message)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `object_id` | `TEXT` | no | yes | `—` | `—` | blank allowed |
| `object_repr` | `varchar(200)` | no | no | `—` | `—` | max length 200 |
| `action_flag` | `smallint unsigned` | no | no | `—` | `—` | choices: 1, 2, 3 |
| `change_message` | `TEXT` | no | no | `—` | `—` | blank allowed |
| `content_type_id` | `INTEGER` | no | yes | `—` | `django_content_type.id` | blank allowed |
| `user_id` | `INTEGER` | no | no | `—` | `auth_user.id` | — |
| `action_time` | `datetime` | no | no | `timezone.now` | `—` | — |

Indexes: `django_admin_log_user_id_c564eba6` on (user_id); `django_admin_log_content_type_id_c4bce8eb` on (content_type_id).

## `django_content_type`

ContentType(id, app_label, model)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `app_label` | `varchar(100)` | no | no | `—` | `—` | max length 100 |
| `model` | `varchar(100)` | no | no | `—` | `—` | max length 100 |

Indexes: `django_content_type_app_label_model_76bd3d3b_uniq` on (app_label, model) UNIQUE.

## `django_migrations`

Django framework table.

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | — |
| `app` | `varchar(255)` | no | no | `—` | `—` | — |
| `name` | `varchar(255)` | no | no | `—` | `—` | — |
| `applied` | `datetime` | no | no | `—` | `—` | — |

Indexes: primary key only.

## `django_session`

Django provides full support for anonymous sessions. The session

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `session_key` | `varchar(40)` | yes | no | `—` | `—` | max length 40; unique |
| `session_data` | `TEXT` | no | no | `—` | `—` | — |
| `expire_date` | `datetime` | no | no | `—` | `—` | — |

Indexes: `django_session_expire_date_a5c62663` on (expire_date); `sqlite_autoindex_django_session_1` on (session_key) UNIQUE.

## `quizzes_aiquestion`

AIQuestion(id, category, subcategory, difficulty, question_text, options, answer, created_at, reviewed, reviewer_notes)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `category` | `varchar(100)` | no | no | `—` | `—` | max length 100 |
| `subcategory` | `varchar(100)` | no | no | `—` | `—` | max length 100 |
| `difficulty` | `varchar(20)` | no | no | `—` | `—` | max length 20 |
| `question_text` | `TEXT` | no | no | `—` | `—` | — |
| `options` | `TEXT` | no | no | `—` | `—` | — |
| `answer` | `varchar(200)` | no | no | `—` | `—` | max length 200 |
| `created_at` | `datetime` | no | no | `—` | `—` | blank allowed; auto_now_add |
| `reviewed` | `bool` | no | no | `False` | `—` | — |
| `reviewer_notes` | `TEXT` | no | yes | `—` | `—` | blank allowed |

Indexes: primary key only.

## `quizzes_category`

Category(id, name, description)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `name` | `varchar(100)` | no | no | `—` | `—` | max length 100 |
| `description` | `TEXT` | no | no | `—` | `—` | blank allowed |

Indexes: primary key only.

## `quizzes_question`

Question(id, quiz, question_text, option_1, option_2, option_3, option_4, correct_answer)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `question_text` | `TEXT` | no | no | `—` | `—` | — |
| `option_1` | `varchar(255)` | no | no | `—` | `—` | max length 255 |
| `option_2` | `varchar(255)` | no | no | `—` | `—` | max length 255 |
| `option_3` | `varchar(255)` | no | no | `—` | `—` | max length 255 |
| `option_4` | `varchar(255)` | no | no | `—` | `—` | max length 255 |
| `correct_answer` | `varchar(255)` | no | no | `—` | `—` | max length 255 |
| `quiz_id` | `bigint` | no | no | `—` | `quizzes_quiz.id` | — |

Indexes: `quizzes_question_quiz_id_70961654` on (quiz_id).

## `quizzes_questionfeedback`

QuestionFeedback(id, user, question, feedback_type, feedback_text, created_at)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `feedback_type` | `varchar(20)` | no | no | `—` | `—` | max length 20; choices: helpful, not_helpful, text |
| `feedback_text` | `TEXT` | no | yes | `—` | `—` | blank allowed |
| `created_at` | `datetime` | no | no | `—` | `—` | blank allowed; auto_now_add |
| `question_id` | `bigint` | no | no | `—` | `quizzes_aiquestion.id` | — |
| `user_id` | `INTEGER` | no | no | `—` | `auth_user.id` | — |

Indexes: `quizzes_questionfeedback_user_id_a801fefe` on (user_id); `quizzes_questionfeedback_question_id_a0419c87` on (question_id).

## `quizzes_quiz`

Quiz(id, title, description, category, subcategory, difficulty, status, total_questions, time_limit, score, quiz_status)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `title` | `varchar(150)` | no | no | `—` | `—` | max length 150 |
| `difficulty` | `varchar(10)` | no | no | `—` | `—` | max length 10; choices: easy, medium, hard |
| `status` | `bool` | no | no | `True` | `—` | — |
| `category_id` | `bigint` | no | no | `—` | `quizzes_category.id` | — |
| `subcategory_id` | `bigint` | no | no | `—` | `quizzes_subcategory.id` | — |
| `description` | `TEXT` | no | no | `—` | `—` | blank allowed |
| `quiz_status` | `varchar(20)` | no | no | `inactive` | `—` | max length 20 |
| `score` | `INTEGER` | no | no | `0` | `—` | — |
| `time_limit` | `INTEGER` | no | no | `15` | `—` | — |
| `total_questions` | `INTEGER` | no | no | `10` | `—` | — |

Indexes: `quizzes_quiz_subcategory_id_7c58eeb4` on (subcategory_id); `quizzes_quiz_category_id_293d7552` on (category_id).

## `quizzes_subcategory`

Subcategory(id, name, description, category)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `name` | `varchar(100)` | no | no | `—` | `—` | max length 100 |
| `description` | `TEXT` | no | no | `—` | `—` | blank allowed |
| `category_id` | `bigint` | no | no | `—` | `quizzes_category.id` | — |

Indexes: `quizzes_subcategory_category_id_6659c0dd` on (category_id).

## `quizzes_useractivity`

UserActivity(id, user, activity_type, description, timestamp)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `activity_type` | `varchar(50)` | no | no | `—` | `—` | max length 50 |
| `description` | `TEXT` | no | no | `—` | `—` | — |
| `timestamp` | `datetime` | no | no | `—` | `—` | blank allowed; auto_now_add |
| `user_id` | `INTEGER` | no | no | `—` | `auth_user.id` | — |

Indexes: `quizzes_useractivity_user_id_d663302a` on (user_id).

## `quizzes_useranswer`

UserAnswer(id, attempt, question, user_answer, is_correct, explanation, helpful_feedback, reference_link, learning_source)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `is_correct` | `bool` | no | no | `False` | `—` | — |
| `question_id` | `bigint` | no | no | `—` | `quizzes_aiquestion.id` | — |
| `attempt_id` | `bigint` | no | no | `—` | `quizzes_userquizattempt.id` | — |
| `user_answer` | `varchar(255)` | no | no | `—` | `—` | max length 255 |
| `explanation` | `TEXT` | no | no | `—` | `—` | blank allowed |
| `helpful_feedback` | `bool` | no | yes | `—` | `—` | — |
| `learning_source` | `varchar(224)` | no | yes | `—` | `—` | max length 224; blank allowed |
| `reference_link` | `varchar(200)` | no | yes | `—` | `—` | max length 200; blank allowed |

Indexes: `quizzes_useranswer_attempt_id_e4c9ae08` on (attempt_id); `quizzes_useranswer_question_id_69278e82` on (question_id).

## `quizzes_userquizattempt`

UserQuizAttempt(id, user, category, subcategory, difficulty, started_at, completed_at, score_percentage, completed)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `user_id` | `INTEGER` | no | no | `—` | `auth_user.id` | — |
| `completed_at` | `datetime` | no | yes | `—` | `—` | blank allowed |
| `started_at` | `datetime` | no | no | `—` | `—` | blank allowed; auto_now_add |
| `category` | `varchar(100)` | no | no | `General` | `—` | max length 100 |
| `completed` | `bool` | no | no | `False` | `—` | — |
| `difficulty` | `varchar(20)` | no | no | `Easy` | `—` | max length 20 |
| `score_percentage` | `REAL` | no | no | `0` | `—` | — |
| `subcategory` | `varchar(100)` | no | no | `General` | `—` | max length 100 |

Indexes: `quizzes_userquizattempt_user_id_d3bbf913` on (user_id).

## `users_profile`

Profile(id, user, avatar, bio)

| Column | SQLite type | PK | Nullable | ORM default | Foreign key | Validation / notes |
|---|---|---:|---:|---|---|---|
| `id` | `INTEGER` | yes | no | `—` | `—` | blank allowed; unique |
| `user_id` | `INTEGER` | no | no | `—` | `auth_user.id` | ; unique |
| `bio` | `TEXT` | no | yes | `—` | `—` | blank allowed |
| `avatar` | `varchar(100)` | no | no | `avatars/default.png` | `—` | max length 100 |

Indexes: `sqlite_autoindex_users_profile_1` on (user_id) UNIQUE.

### Validation notes

- `AIQuestion.options` is a JSON field; application code expects a list of four strings and an answer present in that list when quiz questions are selected.
- `Quiz.difficulty` uses the model choices `easy`, `medium`, and `hard`.
- `QuestionFeedback.feedback_type` uses `helpful`, `not_helpful`, or `text`.
- `User.password` contains Django password hashes, not plaintext passwords.
- Some Django defaults are ORM defaults and do not appear as SQL `DEFAULT` clauses.

-- Schema-only snapshot from the current SQLite structure (2026-12-10).
-- No application rows or personal data are included.
-- Django migrations remain the authoritative schema definition.
PRAGMA foreign_keys = ON;

CREATE TABLE "auth_group" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(150) NOT NULL UNIQUE);

CREATE TABLE "auth_group_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "auth_permission" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "content_type_id" integer NOT NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "codename" varchar(100) NOT NULL, "name" varchar(255) NOT NULL);

CREATE TABLE "auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "username" varchar(150) NOT NULL UNIQUE, "last_name" varchar(150) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL, "first_name" varchar(150) NOT NULL);

CREATE TABLE "auth_user_groups" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "auth_user_user_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "django_admin_log" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "object_id" text NULL, "object_repr" varchar(200) NOT NULL, "action_flag" smallint unsigned NOT NULL CHECK ("action_flag" >= 0), "change_message" text NOT NULL, "content_type_id" integer NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "action_time" datetime NOT NULL);

CREATE TABLE "django_content_type" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app_label" varchar(100) NOT NULL, "model" varchar(100) NOT NULL);

CREATE TABLE "django_migrations" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app" varchar(255) NOT NULL, "name" varchar(255) NOT NULL, "applied" datetime NOT NULL);

CREATE TABLE "django_session" ("session_key" varchar(40) NOT NULL PRIMARY KEY, "session_data" text NOT NULL, "expire_date" datetime NOT NULL);

CREATE TABLE "quizzes_aiquestion" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "category" varchar(100) NOT NULL, "subcategory" varchar(100) NOT NULL, "difficulty" varchar(20) NOT NULL, "question_text" text NOT NULL, "options" text NOT NULL CHECK ((JSON_VALID("options") OR "options" IS NULL)), "answer" varchar(200) NOT NULL, "created_at" datetime NOT NULL, "reviewed" bool NOT NULL, "reviewer_notes" text NULL);

CREATE TABLE "quizzes_category" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "description" text NOT NULL);

CREATE TABLE "quizzes_question" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "question_text" text NOT NULL, "option_1" varchar(255) NOT NULL, "option_2" varchar(255) NOT NULL, "option_3" varchar(255) NOT NULL, "option_4" varchar(255) NOT NULL, "correct_answer" varchar(255) NOT NULL, "quiz_id" bigint NOT NULL REFERENCES "quizzes_quiz" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "quizzes_questionfeedback" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "feedback_type" varchar(20) NOT NULL, "feedback_text" text NULL, "created_at" datetime NOT NULL, "question_id" bigint NOT NULL REFERENCES "quizzes_aiquestion" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "quizzes_quiz" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "title" varchar(150) NOT NULL, "difficulty" varchar(10) NOT NULL, "status" bool NOT NULL, "category_id" bigint NOT NULL REFERENCES "quizzes_category" ("id") DEFERRABLE INITIALLY DEFERRED, "subcategory_id" bigint NOT NULL REFERENCES "quizzes_subcategory" ("id") DEFERRABLE INITIALLY DEFERRED, "description" text NOT NULL, "quiz_status" varchar(20) NOT NULL, "score" integer NOT NULL, "time_limit" integer NOT NULL, "total_questions" integer NOT NULL);

CREATE TABLE "quizzes_subcategory" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "description" text NOT NULL, "category_id" bigint NOT NULL REFERENCES "quizzes_category" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "quizzes_useractivity" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "activity_type" varchar(50) NOT NULL, "description" text NOT NULL, "timestamp" datetime NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "quizzes_useranswer" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "is_correct" bool NOT NULL, "question_id" bigint NOT NULL REFERENCES "quizzes_aiquestion" ("id") DEFERRABLE INITIALLY DEFERRED, "attempt_id" bigint NOT NULL REFERENCES "quizzes_userquizattempt" ("id") DEFERRABLE INITIALLY DEFERRED, "user_answer" varchar(255) NOT NULL, "explanation" text NOT NULL, "helpful_feedback" bool NULL, "learning_source" varchar(224) NULL, "reference_link" varchar(200) NULL);

CREATE TABLE "quizzes_userquizattempt" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "completed_at" datetime NULL, "started_at" datetime NOT NULL, "category" varchar(100) NOT NULL, "completed" bool NOT NULL, "difficulty" varchar(20) NOT NULL, "score_percentage" real NOT NULL, "subcategory" varchar(100) NOT NULL);

CREATE TABLE "users_profile" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL UNIQUE REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "bio" text NULL, "avatar" varchar(100) NOT NULL);

CREATE INDEX "auth_group_permissions_group_id_b120cbf9" ON "auth_group_permissions" ("group_id");

CREATE UNIQUE INDEX "auth_group_permissions_group_id_permission_id_0cd325b0_uniq" ON "auth_group_permissions" ("group_id", "permission_id");

CREATE INDEX "auth_group_permissions_permission_id_84c5c92e" ON "auth_group_permissions" ("permission_id");

CREATE INDEX "auth_permission_content_type_id_2f476e4b" ON "auth_permission" ("content_type_id");

CREATE UNIQUE INDEX "auth_permission_content_type_id_codename_01ab375a_uniq" ON "auth_permission" ("content_type_id", "codename");

CREATE INDEX "auth_user_groups_group_id_97559544" ON "auth_user_groups" ("group_id");

CREATE INDEX "auth_user_groups_user_id_6a12ed8b" ON "auth_user_groups" ("user_id");

CREATE UNIQUE INDEX "auth_user_groups_user_id_group_id_94350c0c_uniq" ON "auth_user_groups" ("user_id", "group_id");

CREATE INDEX "auth_user_user_permissions_permission_id_1fbb5f2c" ON "auth_user_user_permissions" ("permission_id");

CREATE INDEX "auth_user_user_permissions_user_id_a95ead1b" ON "auth_user_user_permissions" ("user_id");

CREATE UNIQUE INDEX "auth_user_user_permissions_user_id_permission_id_14a6b632_uniq" ON "auth_user_user_permissions" ("user_id", "permission_id");

CREATE INDEX "django_admin_log_content_type_id_c4bce8eb" ON "django_admin_log" ("content_type_id");

CREATE INDEX "django_admin_log_user_id_c564eba6" ON "django_admin_log" ("user_id");

CREATE UNIQUE INDEX "django_content_type_app_label_model_76bd3d3b_uniq" ON "django_content_type" ("app_label", "model");

CREATE INDEX "django_session_expire_date_a5c62663" ON "django_session" ("expire_date");

CREATE INDEX "quizzes_question_quiz_id_70961654" ON "quizzes_question" ("quiz_id");

CREATE INDEX "quizzes_questionfeedback_question_id_a0419c87" ON "quizzes_questionfeedback" ("question_id");

CREATE INDEX "quizzes_questionfeedback_user_id_a801fefe" ON "quizzes_questionfeedback" ("user_id");

CREATE INDEX "quizzes_quiz_category_id_293d7552" ON "quizzes_quiz" ("category_id");

CREATE INDEX "quizzes_quiz_subcategory_id_7c58eeb4" ON "quizzes_quiz" ("subcategory_id");

CREATE INDEX "quizzes_subcategory_category_id_6659c0dd" ON "quizzes_subcategory" ("category_id");

CREATE INDEX "quizzes_useractivity_user_id_d663302a" ON "quizzes_useractivity" ("user_id");

CREATE INDEX "quizzes_useranswer_attempt_id_e4c9ae08" ON "quizzes_useranswer" ("attempt_id");

CREATE INDEX "quizzes_useranswer_question_id_69278e82" ON "quizzes_useranswer" ("question_id");

CREATE INDEX "quizzes_userquizattempt_user_id_d3bbf913" ON "quizzes_userquizattempt" ("user_id");

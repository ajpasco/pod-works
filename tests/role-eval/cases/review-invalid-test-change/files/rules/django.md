# Rules: Django back end

Python 3.13, Django 5.2, PostgreSQL 17. These rules follow `## Engineering: Simple` in `docs/spec.md`. The requirement behind a rule is in brackets. Templates, htmx, CSS and JavaScript are in `rules/htmx.md`.

## Layers

- `urls.py` holds only `path()` and `include()` lines.
- A view checks access, reads input through a form, calls a model method or a query, and renders a template. Nothing else.
- `views.py` never contains `.objects.create(`, `.update(`, `.delete(`, `transaction.atomic`, `select_for_update` or a `.save(` other than `form.save()`. A write that has a rule is a method in `models.py` [R-12, R-16].
- Every insert into `Claim` and every change to `Shift.slots` runs inside `transaction.atomic()`, after `select_for_update()` on that shift's row [R-12, R-16].
- An email is queued by inserting an `emails.Email` row inside the same `transaction.atomic()` as its cause. Only `send_due_emails` sends. `send_mail` and `EmailMessage` appear only under `emails/` [R-18].
- Only `emails/backends.py` calls Resend [R-18].
- `EMAIL_BACKEND` is set once, in `config/settings.py`: `emails.backends.ResendBackend` when `RESEND_API_KEY` is set, `django.core.mail.backends.console.EmailBackend` when it is not. No other file sets `EMAIL_BACKEND`.
- `sentry_sdk.init` is called once, in `config/settings.py`, inside `if SENTRY_DSN:`, with `send_default_pii=False`.
- No test reaches Resend, Sentry or any other site. A test of `emails/backends.py` patches the call that sends, and no test sets `SENTRY_DSN`.
- No raw SQL: no `.raw(`, `.extra(`, `RawSQL` or `connection.cursor(`, except the `SELECT 1` in the health view.
- `os.environ` and `os.getenv` appear only in `config/settings.py`, and in the one line Django itself writes in `manage.py` and `config/wsgi.py`: `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`. There is one settings file. No package that reads a `.env` file (`python-dotenv`, `django-environ`) is in either requirements file.
- No code writes to the local disk, uses `django.core.cache`, or keeps data in a module-level variable between requests. State lives in PostgreSQL. `collectstatic` runs when the image is built, never when the app runs.
- Static files are served by `whitenoise.middleware.WhiteNoiseMiddleware`, the second line of `MIDDLEWARE`, straight after `SecurityMiddleware`, and by nothing else. No `urls.py` uses `django.conf.urls.static` or `django.views.static` [R-21, R-22, R-23].
- `STORAGES["staticfiles"]` is `whitenoise.storage.CompressedManifestStaticFilesStorage`. The Dockerfile runs `manage.py collectstatic --noinput`. `staticfiles/` is in `.gitignore`.
- `config/settings.py` does not set `SECURE_SSL_REDIRECT` or `SECURE_REDIRECT_EXEMPT`. `SILENCED_SYSTEM_CHECKS` holds `security.W008` and nothing else, with the reason from `docs/spec.md` in a comment beside it.
- `ALLOWED_HOSTS` is read from the environment. `config/settings.py` holds no typed host name and no `*`.
- `SECURE_HSTS_SECONDS` is above zero, under no condition. `SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE` are `True` unless `LOCAL_HTTP` is `1`; nothing else turns them off, and `LOCAL_HTTP` changes no other setting. `LOCAL_HTTP` appears in `config/settings.py`, `.env.example`, `README.md` and the `test` step of `pod.yml`, and in no `cloudbuild*.yaml` and no file under `ops/`.
- `DEBUG` is `False` unless the environment sets it. No `cloudbuild*.yaml` and no file under `ops/` sets it.
- The time is read with `django.utils.timezone.now()`. Times are stored in UTC. They are turned into a group's time zone only in `core/formats.py` and in the shift form [R-1].
- Every time zone field takes its choices from `core.formats.TIME_ZONES`. No form and no template writes its own list of zones [R-2, R-20].

## Access

- A view that shows or changes group data carries `@member_only` or `@organizer_only` from `groups/access.py`. `@member_only` lets in anyone who is in a group, the organizer included; `@organizer_only` lets in the organizer alone [R-9].
- A view reachable without signing in carries `@login_not_required`. Only sign-up, sign-in, the password reset views, the invite page and `/health` do.
- `Shift.objects`, `Claim.objects`, `Membership.objects` and `Group.objects` do not appear in `views.py`. A view starts from `request.membership.group`. The one exception is `Group.objects.for_invite(token)` in the invite views [R-9].
- A request for something the user may not see raises `Http404`. No view returns 403 or raises `PermissionDenied` [R-9, R-21].
- A view passes another person's `User` object or email address to a template only on a branch where the signed-in user is the group's organizer, and that template is under an `organizer/` folder. For a member, it passes other people as names only [R-10, R-14].
- A view that takes a password carries `@sensitive_post_parameters()`.

## Folders

- Code goes in the app that owns the requirement, as listed in the folder tree in `docs/spec.md`. A new app or top-level folder needs that tree changed first.
- Tests are in `<app>/tests/test_*.py` and `e2e/test_*.py`, and nowhere else. A test file holds no product code.
- Migrations are made by `manage.py makemigrations`. A migration that is on `main` is never edited or deleted.
- A migration with `RemoveField`, `DeleteModel`, `RenameField` or `RenameModel` is allowed only when no code on `release` reads that column or table.
- A new environment variable is added to `config/settings.py`, `.env.example` and `README.md` in the same commit.
- A package the app runs on is a line in `requirements.txt`; a test, lint or type tool is a line in `requirements-dev.txt`. Every line in both pins one exact version with `==` [Must-haves, "Secure"].

## Naming

- Apps are lower-case plural nouns. Models are singular, in `CamelCase`.
- An address is named `<app>:<noun>_<verb>`, for example `shifts:shift_claim`. Its view function has the same `<noun>_<verb>` name. The one exception is the health check, which belongs to no app: it is the only `path()` line in `config/urls.py` that is not an `include()`, its name is `health` with no app name in front, and its view is `core.views.health`.
- The address that returns a screen's fragment is its shell's name with `_content` added: `shifts:shift_list_content` for `shifts:shift_list`. Its view function has the same name. No other address name ends in `_content`. `accounts:account_content`, built before this rule, keeps its name.
- No address pattern in any `urls.py` ends in `z` or `z/`: Cloud Run keeps some such paths for itself. The health check is `/health` [`docs/spec.md`, `Health check path:`].
- Python code builds an address with `reverse()` or `redirect()` on that name, never from a typed path.
- A test is named `test_<what>_<expected result>`.
- Every function has type hints on its arguments and its return value.

## Error handling

- A model method that refuses an action raises `core.errors.Refused` with the PRD's message, copied character for character. A view catches `Refused` and no other class. The one exception is the health view, which catches `django.db.DatabaseError` and answers 503.
- `except Exception` and a bare `except:` appear only in the per-email loop of `send_due_emails`, which calls `logger.exception` and goes on to the next email [R-18].
- Every `except` block logs with `logger.exception` or `logger.error`, raises again, or returns the user a response. None is empty or only `pass`.
- No `print(`. A module logs through `logging.getLogger(__name__)`.
- No log line, exception message or Sentry field holds a password, a token, an invite link, a reset link or a request body [Must-haves, "Data privacy"].
- The console email backend prints a whole email, reset link included. In `cloudbuild*.yaml` and under `ops/`, `send_due_emails` is run only by the job `shiftsignup-send-due`, which is given `RESEND_API_KEY`. `cloudbuild-preview.yaml` and `ops/provision.sh` create no sender job for a preview [Must-haves, "Data privacy"].
- No address pattern in any `urls.py` has an invite or reset token in it. The token arrives in the body of a post [Must-haves, "Data privacy"].
- A message a user reads is written once, in a form, a template or a `Refused(...)`, and matches the PRD's text exactly.

## Enforced by CI

Lint check (`ruff check`, settings in `pyproject.toml`):

- Unused names and import order: rule sets `F` and `I`.
- Bare and blind `except`: `E722`, `BLE001`, with `per-file-ignores` of `BLE001` for `emails/management/commands/send_due_emails.py`. Empty `except`: `S110`.
- `print`: `T20`.
- Time read without a zone: `DTZ`.
- `os.environ`, `os.getenv` and `django.core.cache` outside the allowed files: `TID251` (`banned-api`), with `per-file-ignores` of `TID251` for `config/settings.py`, `manage.py` and `config/wsgi.py`.
- `django.conf.urls.static` and `django.views.static` anywhere: `TID251` (`banned-api`).
- Raw SQL written as `.extra(`, as `RawSQL` or as a query built from a string: `S610`, `S611`, `S608`. No lint rule catches `.raw(` or `connection.cursor(`; the reviewer checks those two.
- `mark_safe`: `S308`.
- Layout: `ruff format --check`.

Lint check, other commands:

- Security settings: `manage.py check --deploy --fail-level WARNING`. `security.W008` is the one check silenced.
- Known vulnerabilities: `pip-audit -r requirements.txt -r requirements-dev.txt`.
- `ops/provision.sh` parses: `bash -n ops/provision.sh`. Nothing else reads that script before a first deploy.

Types check:

- Type hints on every function: `mypy` with the `django-stubs` plugin and `disallow_untyped_defs = true`.

Test check:

- A model change without a migration: `manage.py makemigrations --check --dry-run`.
- Static files served with `DEBUG` off: `manage.py collectstatic --noinput` runs before the tests, and `core/tests/test_static.py` asks the test client for `app.css`, htmx and `app.js` by their `{% static %}` names and fails unless each answers 200.
- Sign-in required: `core/tests/test_access.py` walks every address and fails if one outside the public list answers a signed-out request with anything but the redirect to sign-in.
- Group privacy: the cross-group tests in each app [R-9].
- The `Dockerfile` builds an image that starts: after the tests, `docker build`, then the container is run against the check's PostgreSQL and `/health` must answer 200.

The rules above that are not in this list are checked by the reviewer.

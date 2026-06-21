# Amplify the Sound 🎵

A music-lesson booking site for the mentorship program between **Interlake High School**
and **Sherwood Forest Elementary**.

Three roles, three experiences:

| Role | Who | What they do |
|------|-----|--------------|
| 🎓 **Mentor** | Interlake high school student | Post availability + instruments, see who booked, write lesson notes |
| 👪 **Parent / Student** | Elementary family | Browse mentors, book an open time, view lesson notes |
| 🎼 **Music Teacher** | Sherwood Forest teacher | See all lessons, read/add lesson notes, suggest students for lessons |

Built with **Django 5.2** + **django-allauth** (Google sign-in), SQLite, and Tailwind (CDN).

---

## Run it locally

The toolchain is managed by [`uv`](https://docs.astral.sh/uv/). From the project root:

```bash
uv run python manage.py migrate     # set up the database
uv run python manage.py seed_demo   # load demo mentors/parents/teachers/lessons
uv run python manage.py runserver
```

Open **http://127.0.0.1:8000**.

### Try the three roles instantly

In `DEBUG` mode the home page shows **demo quick-login** buttons — click one to jump
straight into a role, no Google account needed. (These are disabled when `DEBUG=False`.)

### Admin

The Django admin gives teachers/staff a full data view at **/admin/**:

- username: `admin`
- password: `amplify-admin`  *(change this — see below)*

---

## Enabling Google sign-in

The "Sign in with Google" button works once you register OAuth credentials:

1. In the [Google Cloud Console](https://console.cloud.google.com/), create an
   **OAuth 2.0 Client ID** (type: Web application).
2. Add authorized redirect URI: `http://127.0.0.1:8000/accounts/google/login/callback/`
   (and your production URL later).
3. In Django admin → **Social applications** → add one:
   - Provider: Google
   - Client id / Secret: from step 1
   - Sites: select `example.com` (the default site)

New users pick their role (mentor / parent / teacher) on first sign-in.

---

## Before going to production

This is a fast demo. Real student data means a few must-dos before launch:

- [ ] Move `SECRET_KEY`, Google credentials, and `DEBUG` into environment variables
- [ ] Set `DEBUG = False` and configure `ALLOWED_HOSTS` (this also disables demo login)
- [ ] Change the admin password / create real staff accounts
- [ ] Switch the database from SQLite to Postgres
- [ ] Restrict mentor/teacher sign-up to school Google domains
- [ ] Review who can see student lesson notes (currently: that student's parent, the
      assigned mentor, and all teachers)

---

## Project layout

```
config/            Django project settings & root URLs
mentorship/        The app: models, views, forms, admin, urls
  management/commands/seed_demo.py   Demo data loader
templates/         Base layout + per-page templates
```

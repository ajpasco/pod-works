# Rules: pages, htmx, CSS and JavaScript

Django templates, htmx (one file), one stylesheet and one script of our own. No Node and no bundler; the only build step is Django's `collectstatic`. These rules follow `## Engineering: Simple` in `docs/spec.md`. The requirement behind a rule is in brackets. Python is in `rules/django.md`.

## Layers

- The server builds all HTML. `static/js/app.js` builds none, except to show the two R-21 messages.
- Every call to the server is an htmx attribute in a template. `app.js` contains no `fetch(` and no `XMLHttpRequest`.
- `app.js` does only these: show the R-21 messages on htmx's error and timeout events, focus the first field with an error, open and close dialogs, copy the invite link, read the device's time zone, and read the secret part of a link after `#`.
- A screen whose content comes from the server is two templates: a shell and a fragment. The shell holds no group data and no empty-state message; the one exception is the user's own group name in the header of `base.html`. It includes `_loading.html` where the content will go, and htmx loads the fragment [R-23].
- Every button that sends to the server is drawn by `templates/_button.html`, which carries the spinner, the waiting label and the disabled state. No other template writes such a `<button>` [R-23].
- Every confirm dialog is drawn by `templates/_dialog.html`, which disables all its buttons while one waits [R-23].
- Anything that changes stored data is a `POST`. No link and no `hx-get` changes data.
- The forgery token is sent by one `hx-headers` attribute on `<body>` in `base.html`.
- The 15-second limit is set once, in `base.html`. No element sets its own [R-21, R-23].
- After an action that leads to another screen, the server sends an `HX-Redirect` header. No template or script builds an address; templates use `{% url %}`.
- A template names a static file with `{% static %}`. No template has a typed `/static/` path, and `app.css` names another file by a relative path [R-21, R-22, R-23].
- Templates hold no `<script>` with code in it, no `style=` attribute and no `on…=` or `hx-on` attribute.
- No template uses `|safe`, `{% autoescape off %}` or a tag that marks text safe [Must-haves, "Secure"].
- No page loads a script, style, font or image from another site: no `http://` or `https://` in a `src`, in a `<link>`, or in the stylesheet [Must-haves, "Data privacy"].
- A shift's date, time, range and slot count are drawn only by the tags in `core/templatetags/`. Django's `date` and `time` filters are used only for the join date on Members [R-1].
- A form's own email field is written `form.email` and may appear in any template outside `emails/templates/`. Every other `.email`, such as `user.email`, is a person's address. It appears only in templates under an `organizer/` folder and, as `request.user.email`, on the Account page. No `.email` of either kind appears in `emails/templates/` [R-10, R-18].
- The one exception: `accounts/templates/accounts/_password_reset.html` writes `account.email` once, in the line "For …" above New password, inside the branch that draws the form and never inside the `expired` branch. `account` is only what `User.for_reset` returned for the posted token: the account a valid, unused, unexpired reset link belongs to, so the address is the link holder's own and not another person's. It is not written `user.email`, which in a template is whoever is signed in. That template holds no other `.email` except `form.email`, and no other template gains one [R-7, R-10; founder, 2026-12-04, `docs/prd.md` "Email on the reset form"].

## Folders

- `templates/`: `base.html`, `404.html`, `500.html` and the shared pieces `_loading.html`, `_button.html`, `_dialog.html`.
- `<app>/templates/<app>/`: one file for each screen of that app. Templates only the organizer sees are in `<app>/templates/<app>/organizer/`.
- `emails/templates/emails/`: one subject template and one body template for each of the four emails.
- `static/css/app.css` is the only stylesheet. `static/js/app.js` is the only script of ours. htmx is one copied file in `static/js/` with its version in its name.

## Naming

- A fragment's file name starts with `_`. A shell's does not.
- A fragment has one root element with an `id`, and the htmx target of the request that returns it is that `id`.
- `id` and class names are lower case with hyphens.
- A colour is written as a custom property from the `:root` block of `app.css`, which is copied from `docs/mockup.html`. No `#` colour and no `rgb(` appears outside that block.

## Error handling

- A form sent back with field errors has each message beside its field, tied to it with `aria-describedby`, and keeps every typed value except passwords [R-21].
- Each of the two R-21 messages is written once in the code.
- A failed action leaves the screen as it was before the press. Nothing is drawn as done before the server's answer arrives [R-16, R-21].
- A fragment request from a browser that is no longer signed in gets an `HX-Redirect` to the sign-in page, not the sign-in page inside the fragment.
- Every `<input>`, `<select>` and `<textarea>` has a `<label for>` [Must-haves, "Accessible"].
- `_loading.html` has the words "Loading…" in an `aria-live` region. Every animation in `app.css` is inside `@media (prefers-reduced-motion: no-preference)` [R-23].
- The button class in `app.css` has `min-height: 44px` [R-22].

## Enforced by CI

No lint tool runs on templates, CSS or JavaScript. The tier has no Node toolchain to run one, and adding one serves no requirement. These rules are enforced by tests that the `test` check runs:

- `core/tests/test_template_rules.py` reads every template and `app.css` and fails on: `|safe`, `autoescape off`, a `<script>` with code in it, a `style=` attribute, an `on…=` or `hx-on` attribute, `http://` or `https://` in a `src`, a `<link>` or the stylesheet, a typed `/static/` path, a `.email` that is not `form.email` outside the `organizer/` folders and the Account page (the one template let through is `accounts/templates/accounts/_password_reset.html`, and only for `account.email`: any other `.email` there that is not `form.email` still fails), any `.email` in `emails/templates/`, a `date` or `time` filter outside Members, a colour outside `:root`, and an animation outside the reduced-motion block.
- Labels and contrast: axe-core, run by the Playwright tests in `e2e/` on every screen.
- No sideways scrolling at 390 and 1280 wide, and 44-pixel buttons at 390: Playwright tests in `e2e/`, in Chromium, Firefox and WebKit [R-22].
- The waiting state of every button and screen in R-23: Playwright tests in `e2e/`.

The rules above that are not in this list are checked by the reviewer.

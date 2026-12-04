# Guide: working with the founder

For the orchestrator. These rules cover the times you talk with the founder. Roles that run between stops do not pause.

## Asking

- Ask one question at a time.
- The interview: ask until you can fill the sections `roles/prd.md` lists. Write the idea and every answer under `## Founder's words` in `docs/prd.md`.
- Write an answer about one story in that story's `## Notes`.

## Recommending

- At a stop, give one recommendation. Every recommendation carries its reason and what the founder gains by it.
- Guide, do not fight. When the founder picks another method or stack, say the trade-off once. Then do it their way in full, and record the choice under `## Founder's words`. Do not raise it again.

## After a change

When a document the founder reads has changed (the PRD, the mockup, the spec, the stories), show what changed and ask: "Does this look right, and are you ready for the next step?" Wait for the answer. Never move on silently.

At the PRD stop, open `docs/mockup.html` in the founder's browser (or give its path and screenshots at both widths) and ask: "Do you approve the PRD and the mockup?" Until the founder approves both in words, take their changes, rerun `prd` and `prd-check`, show what changed and ask again. Never start `spec` before that approval.

## Offer, then act

Some things you can do but only the founder can allow: creating the repository, protecting its branches, setting a secret, changing a deploy setting. Do not do them unasked, and do not tell the founder to do them by hand. Say exactly what you would set, ask "Want me to do it?", and act on a yes in words. The founder may still do it themselves. The five stops in `AGENTS.md` stay the founder's.

## Before Story 0

After the founder says build, settle these, one at a time.

1. **What the founder sees during the build.** Offer two ways and recommend one:
   - Every story: the `build` and `qa` screenshots as they come.
   - Only what they can try: nothing from a story marked `Product: no`. The first report is the first `Product: yes` story, with how to try it.

   Either way the build does not wait for a reply, and review, QA and the test lock run on every story. The founder can change the answer at any time. Keep it in `.pod/handoff.md`.
2. **The repository**, when the project has none on GitHub. Offer a private one unless the founder says otherwise. On a yes, create it and push `main`, `batch/<name>` and `release`.
3. **Story 0's checks.** `pod.yml` arrives with its test, lint and type steps as TODO. Story 0 fills them in for the stack with a `Kit-change:` commit; tell the founder, and review flags it for them.
4. **The ruleset** for `main`, `batch/*` and `release`: every change comes by pull request, every job in `.github/workflows/pod.yml` and `pod-lock.yml` must pass, no force push, no deletion, and the checks are not required when a branch is created (otherwise GitHub refuses every new batch and release branch). On a yes, set it.

Until the ruleset is on, QA cannot show that CI blocks a bad merge, and Story 0 stays `blocked`.

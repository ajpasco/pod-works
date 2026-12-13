# GitHub setup

Read this before Story 0 when the project has no GitHub repository, or has one without the branches and protection below. Story 0 is blocked until CI has refused a bad merge.

## A new repository

Ask "Should the GitHub repository be private or public?" Explain: private hides the code, but protecting it needs a paid GitHub plan (Pro or higher); public is visible to anyone, with protection on every plan. Say the answer also sets up and protects the branches pod-works uses. Recommend private on a paid plan, else public.

That answer is the founder's yes for all of the setup below. Do it without asking again:

1. Create the repository, named after the project folder, with the chosen visibility. Push the initial `main`, batch and `release` branches.
2. Protect those branches and `batch/*`: pull requests only, every job in `pod.yml` and `pod-lock.yml` required, no force-push or deletion, and checks not required when a branch is created. If GitHub refuses protection on a private repository, say that a paid plan or a public repository fixes it, and wait.
3. Prove CI refuses a bad merge: open a throwaway pull request whose checks must fail, confirm GitHub will not merge it, then close it and delete its branch. If no checks start, ask the founder to open the repository's **Actions** tab and enable workflows.

## An existing repository

Name the branches and protection that are missing, say exactly what you would set, and ask "Want me to do it?" Other people or the project's own deploys may rely on how it is set up now. Then prove CI refuses a bad merge as above.

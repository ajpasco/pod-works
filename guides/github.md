# GitHub setup

Read this before Story 0 when the project has no GitHub repository, or has one without the branches and protection below. Story 0 is blocked until CI has refused a bad merge.

## A new repository

Explain: private hides the code, but protecting it needs a paid GitHub plan (Pro or higher); public is visible to anyone, with protection on every plan. Say the answer also sets up and protects the branches pod-works uses, and proves CI refuses a bad merge with a throwaway pull request. Say GitHub will email the founder that its checks failed, and that this email is the safety test. Recommend private on a paid plan, else public. Propose the name `<owner>/<name>`: the signed-in GitHub account (`gh api user --jq .login`) and the project folder's name. Then ask, last: "Should the GitHub repository <owner>/<name> be private or public?"

That answer is the founder's yes for all of the setup below, and for the name unless they give another. Do it without asking again:

1. Create the repository with that name and the chosen visibility. Push the initial `main`, batch and `release` branches. If that name is taken, stop and treat it as an existing repository.
2. Protect those branches and `batch/*`: pull requests only, every job in `pod.yml` and `pod-lock.yml` required, no force-push or deletion, and checks not required when a branch is created. If GitHub refuses protection on a private repository, say that a paid plan or a public repository fixes it, and wait.
3. Prove CI refuses a bad merge: open a throwaway pull request whose checks must fail, confirm from its merge status that GitHub blocks it, and never try the merge. If GitHub would merge it, protection is not in force: say so as in step 2 and wait. Then close it and delete its branch. If no checks start, ask the founder to open the repository's **Actions** tab and enable workflows. Later, if jobs fail without starting because the Actions allowance is used up, tell the founder and wait; do not rerun a role.

## An existing repository

Name the branches and protection that are missing, say exactly what you would set, including the throwaway pull request that proves CI refuses a bad merge and the failure email GitHub sends for it, and ask "Want me to do it?" Other people or the project's own deploys may rely on how it is set up now. On a yes, do it as above.

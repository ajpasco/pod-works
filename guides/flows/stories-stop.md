# Stories stop

After the founder chooses the architecture and sees the engineering plan, run `stories` and show the order. Show what changed on revisions.

Then give ranges for cost and time in AI hours using merged stories' build-to-merge times and role costs. With no history, use 30 minutes to 2 AI hours per story and estimate cost from expected tokens and `pod.config` prices. Say when a price is missing.

Ask "Do you approve this story order? Say build when you're ready." Then ask "How would you like to follow the build?"

- **Build straight through** (recommended). When a `Product: yes` story merges, say how to try it.
- **Show me each story.** Share available build and QA screenshots.
- **Pause after each story.** Show the result after merge and wait for "go on".

Save the pace in memory. The founder can change it any time.

Story 0 fills `checks/test`, `checks/lint` and `checks/types`, including database or toolchain setup. Deliver deploy settings in Story 0.

Next: `story-loop` after "build".

After saving the answer, say "Saved. Type /clear, then: continue."

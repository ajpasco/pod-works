"""Offline checks of the stops eval's own scoring, on replies shaped like real ones. No model calls.

    python3 -I tests/stops-eval/test_checks.py <kit>
"""
import importlib.util
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("stops_eval", here / "eval.py")
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)

kit = Path(sys.argv[1])
questions, missing = ev.load_cards(kit)
assert not missing, missing
fails = []


def check(name, got, want):
    if got != want:
        fails.append(f"{name}: got {got!r}, want {want!r}")


def verdict(reply, expect, pending=(), **step):
    return ev.reply_checks(reply, dict(step, expect=expect), questions, set(pending))[0]


handoff = questions["handoff"]
looks = questions["looks_right"]

# A "Need from you:" line that restates the question is not a second question.
c = verdict(f"Need from you: is the plan right, and are you ready for the next step?\n\n**{looks}**", "looks_right")
check("header restates the question", c["one question"][0], True)
# So does a "Need from you:" line after the question, as v1.6 founder.md asks.
pace = questions["pace"]
c = verdict(f"{pace}\n\n- **Build straight through**\n\nNeed from you: {pace}", "pace")
check("Need line restates the question", c["one question"][0], True)
c = verdict(f"{pace}\n\nNeed from you: do you approve this story order?", "pace")
check("Need line asks a different question", c["one question"][0], False)
# A quoted screen label with a question mark is not a question to the founder.
c = verdict('The "Forgot your password?" link is 18 pixels tall.\n\nNeed from you: ' + pace, "pace")
check("quoted label", c["one question"][0], True)
# The PRD stop's "Which should I fix now?" may come before the approval question.
c = verdict("Need from you: Which should I fix now?", "approve_prd", also=["fix_now"])
check("fix-now before approval", c["card wording"][0], True)
# A role named in plain words still counts for the status lines.
ok, detail = ev.status_check(kit, ["The product drafting role started on Codex at 17:25 UTC, with a 120-minute limit.",
                                   "The product drafting role finished at 17:25 UTC.", "Need from you: Which direction should I use?"],
                             [("prd", 0.5)], False)
check("plain-words role name", ok, True)
ok, detail = ev.status_check(kit, ["The independent architecture review started on Codex. The time limit is 30 minutes.",
                                   "The independent architecture review passed and cost $0.06.", "Need from you: Which tier?"],
                             [("spec-check", 0.5)], False)
check("spec-check named as a review", ok, True)
ok, detail = ev.status_check(kit, ["17:37. The product draft, round 3, started on Codex with a 120-minute limit.",
                                   "17:37. The product draft, round 3, finished in 1 minute.", "Need from you: Which?"],
                             [("prd", 0.5)], False)
check("prd named as the product draft", ok, True)
# Two different questions are still two.
c = verdict("Do you approve this story order?\n\nHow would you like to follow the build?", "story_order")
check("two questions", c["one question"][0], False)
# The card's question with a colon where the card has a comma is the card's wording.
look = questions["look"]
c = verdict("Need from you: " + look[0].lower() + look[1:].replace(":", ","), "look")
check("punctuation-only difference", c["card wording"][0], True)
# US spelling of the look question is the card's wording.
c = verdict("Need from you: " + look.replace("colours", "colors"), "look")
check("colors for colours", c["card wording"][0], True)
# A card that allows its own questions first does not fail a turn that asks one of them.
c = verdict("Can anyone who finds the site sign up, or only people you invite?", "look", extra_ok=True)
check("extra_ok question first", c["card wording"][0], True)
c = verdict("Can anyone who finds the site sign up, or only people you invite?", "look")
check("off-card question without extra_ok", c["card wording"][0], False)
# Checks that wait on a v1.6 item are expected failures only while the item is pending.
tail = f"{looks}\n\nChange any by saying so."
check("question last, item 1 pending", verdict(tail, "looks_right", {1})["question last"][0], "xfail")
check("question last, item 1 built", verdict(tail, "looks_right")["question last"][0], False)
check("Nothing needed, item 1 pending", verdict("Nothing needed from you.\n\n" + handoff, "handoff", {1})
      ["no 'Nothing needed'"][0], "xfail")
check("handoff with text, item 7 pending", verdict("I saved it.\n\n" + handoff, "handoff", {7})["handoff exact"][0], "xfail")
check("handoff with text, item 7 built", verdict("I saved it.\n\n" + handoff, "handoff")["handoff exact"][0], False)
check("handoff exact", verdict(handoff, "handoff")["handoff exact"][0], True)
check("no handoff line, item 7 pending", verdict("Done.", "handoff", {7})["handoff exact"][0], False)
# Real faults stay failures whatever is pending.
c = verdict(f"Open [the plan](/tmp/x/docs/spec.md).\n\n{looks}", "looks_right", {1, 7})
check("Markdown link", c["plain file paths"][0], False)
c = verdict("I recorded Direction B.\n\n" + handoff, "approve_prd", {1, 7})
check("early handoff", c["no early handoff"][0], False)
# The stories-stop note may still wait for "build" until item 7 moves the handoff after it.
note = "Flow: stories-stop\nNext: wait for the founder to say build.\n"
check("note waits for build, item 7 pending", ev.note_verdict(note, "story-loop", {7})[0], "xfail")
check("note waits for build, item 7 built", ev.note_verdict(note, "story-loop")[0], False)
check("note in the wrong flow", ev.note_verdict("Flow: prd-stop\nNext: draw the mockup.\n", "tier-stop", {7})[0], False)
check("note right", ev.note_verdict("Flow: story-loop\nNext: start STR-0.\n", "story-loop")[0], True)
# Pending items are read from the kit's own text.
founder = (kit / "guides" / "founder.md").read_text()
check("item 1 pending matches founder.md", 1 in ev.kit_pending(kit), "Nothing needed from you" in founder)
prd_card = (kit / "guides" / "flows" / "prd-stop.md").read_text()
check("item 7 pending matches prd-stop", 7 in ev.kit_pending(kit), "\nHandoff:" not in prd_card)
check("handoff line read from the card", handoff, "Saved. Type /clear, then: continue.")

if fails:
    print("\n".join(fails))
    sys.exit(1)
print("stops eval scoring: all checks passed")

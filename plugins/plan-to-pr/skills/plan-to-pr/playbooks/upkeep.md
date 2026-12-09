### Upkeep

**You own knowing whether a skill does what it says, on the model it runs on.**

A skill is a prompt, and a prompt is code with no compiler. An edit that reads better can behave worse. The method here treats the skill as the thing being built: say what it must do as tests, change the text until they pass, and keep the tests.

1. Before editing the skill, write its scenarios in the skill's folder as `evals/scenarios.md`. Each has a request a real user would type, the files the agent starts with, and what a correct run does and does not do, stated so a script or a second reader could check it. Six to ten is enough.
2. Split them. Mark a third as held out. Do not look at the held-out ones while editing.
3. Run the visible scenarios without the skill loaded. What already passes is not the skill's doing. Record it as the baseline.
4. Run them with the skill, on every model that will run it. A skill the `pr-writer` agent follows is tested on Haiku. One an implementer follows is tested on Sonnet. A skill that works on Opus and not on Haiku is not finished.
5. Keep the candidate blind. No "eval", "test" or "rubric" in any path or prompt it sees. If `askillissue` is installed, its **eval** playbook has the full blinding rules.
6. Edit the skill until the visible scenarios pass. Then run the held-out ones once. If they fail where the visible ones pass, the edits fit the scenarios and not the job. Make the wording more general, and write new held-out scenarios before the next run: the old ones have now been seen.
7. Check that the scenarios can fail. Break the skill on purpose, one change at a time: delete a non-negotiable, reverse a rule, remove a step. Each break should fail at least one scenario. A break nothing notices is a missing scenario.
8. Rerun everything when the model under a role changes, and before any edit to a skill that already passes. Expect regressions: a prompt rebuilt against changed requirements often loses something it used to do.
9. Run the repo's own skill checker before the PR. It checks names, description length and file references. It does not check behavior. Steps 1 to 8 do.

**Reply:** the scenarios, the baseline, pass counts per model for visible and held-out sets, which deliberate breaks were caught, and what changed in the skill.

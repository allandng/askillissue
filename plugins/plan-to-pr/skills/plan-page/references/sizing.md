# Sizing

How much plan a piece of work gets, and how many questions.

## Why size at all

A plan that is too thin leaves decisions to whoever is typing. A plan that is too thick is not read, costs tokens on every turn it sits in context, and is out of date by the first commit. Heavy spec workflows have turned a small bug into four user stories and sixteen acceptance criteria. The fix every framework reached is the same: rigor follows blast radius and ambiguity, not habit.

## Tiers

**None.** The diff fits in one sentence: a typo, a copy change, a renamed variable, a one-line fix with an obvious test. Make the change and run the checks.

**Lite.** One feature in one subsystem. Budget: about 700 words. Technical sections: Approach, Reuse and libraries, Contracts, Failure list and tests, Files and tasks, Summary for the PR. The rest keep their headings with `n/a: <reason>` or are left out.

**Full.** Any one of these makes it Full:

- an API, event or data contract that something else depends on changes
- existing data migrates or changes shape
- it touches auth, permissions, money, privacy or security
- it adds a service, a queue, a job, or a dependency on something outside the repo
- it touches 8 or more files, or adds 2 or more modules
- another person or team has to change something for it to work

Budget: about 2,000 words. All ten technical sections.

**Too big.** If a Full plan will not fit its budget, it is more than one plan. Split it into slices that each ship on their own, plan the first, and list the rest in one line each. If it is a new product, use `swe-plan`.

The budgets are a judgment, not a measured optimum. The checker warns when a page goes over. Treat the warning as a question: is this one plan?

## The scope brake

When the survey shows a Lite plan growing past 8 files or 2 new modules, stop. Tell the user what grew and offer two things: the smaller version that stays Lite, and the Full plan. Do not drift into Full without saying so.

## Questions

At most five, in one round. Fewer is better. None is fine.

1. List everything you are unsure of.
2. Drop what the repo, the design record, the product context or an earlier plan already answers.
3. Drop what would not change the build. If both answers lead to the same code, do not ask.
4. Drop style and stack questions the codebase settles by example.
5. Score what is left: how much the answer changes the build, times how unsure you are. Keep the top five.
6. Give each a default. Write it so "defaults are fine" is a complete answer.

Everything dropped at step 5 becomes an assumption in the plan, `A-1`, `A-2`, with what changes if it is wrong. An assumption written down is cheap to correct. A question asked is the user's time.

Ask a second round only when an answer opened something new that would change the build. Say why.

Where to look for ambiguity, roughly in order of how often it changes a build: who the user is and what they are in the middle of, what happens on failure, what happens with nothing or with a great deal, who is allowed, what existing behavior must not change, what "done" looks like, the size of the data, the deadline.

## When the page is getting long

- A section restates another. Say each thing once.
- The Approach describes code line by line. That is the implementer's job. Say the shape and the contracts.
- The first half lists features the second half does not build. Move them to non-goals or to a later slice.
- A table has a row per file. Group by folder.
- Background nobody will act on. Cut it.

## What a good plan lets you do

- Copy a task, its contracts and its checks into a brief without rewriting them.
- Hand the first half to someone who does not code and have them tell you what is wrong with it.
- Give the plan and the diff to a reviewer who saw neither being made, and get back which acceptance checks are met.
- Write the PR's opening from the summary without adding anything.

If the page cannot do one of these, that is the part to fix.

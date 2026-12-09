# How far to trust simulated users

Short version: use them to find where a flow is broken or unclear. Do not use them to learn what people want.

## What the evidence says

Read in December 2026. Links are on the `plan-to-pr` skill's sources page.

**They are too positive.** Nielsen Norman Group found simulated users praise what they are shown and overstate what people do: they reported finishing courses that real learners dropped. Asked an opinion, a simulated user tends to agree.

**They are too alike.** In NN/g's comparison of simulated and human survey respondents, the simulated ones gave about a dozen distinct answers where people gave more than fifty, and used professional vocabulary more often than people do. Different persona descriptions produce less difference in behavior than the descriptions suggest.

**They are poor at preference.** A study across 29 preference tests and about 2,000 people found simulated personas picked the same first choice as humans about half the time. Adding more detail to the persona did not reliably help. Its authors advise against using them for attitudinal feedback. They work for a competing research vendor, so weigh that.

**They find real problems, and invent some.** In a heuristic evaluation of two mobile apps, a language model found more of the known issues than five experts pooled, and also flagged most of the confirmed non-issues as problems. Recall is good. Precision is not.

**They are too capable.** In a cognitive walkthrough study, models completed tasks more often than people did and found fewer points of failure. A simulated user gets through things a real person gives up on.

**Grounding helps, to a point.** Agents built from two-hour interviews with real people predicted those people's survey answers better than agents built from a short description, and still fell short of how consistently the people matched their own earlier answers.

**Nobody has tested this exact design.** No study was found that compares personas driving a real browser against real usability sessions. That is why the skill tells you to calibrate on your own product.

## What the skill does about each

| Problem | What the skill does |
|---|---|
| Too positive | Never asks for an opinion or a rating. Records actions and what the screen did |
| Too alike | One subagent per persona, separate contexts, IF/THEN rules that force different behavior |
| Poor at preference | Refuses preference, demand and pricing questions |
| Invents problems | Every finding needs an observed step and evidence. The lead reproduces the top ones |
| Too capable | A list of what the persona does not know, a patience budget, a give-up rule, no reading the page source |
| Ungrounded | Each trait is marked grounded or assumed, and the report says how many were assumed |
| Untested design | Calibrate on a flow with known problems. Record recall and false findings |

## What to say when asked

- "Did simulated users like it?" They were not asked. They did or did not finish the task.
- "It found nothing, so it is usable?" No. It means no blocking problem was found by a kind of user that finishes more often than people do.
- "Can this replace user testing?" No. It can make user testing cheaper by clearing the obvious problems first.
- "Can it tell us which version is better?" Only on whether each version can be completed, and where each one stalls. For which one people prefer or which converts, run an experiment.

## Signs a run should not be trusted

- Every persona completed every task in about the same number of steps.
- The findings read like a design review: "the hierarchy is unclear", "consider adding".
- A finding has no step number or no evidence.
- A persona used something its file says it does not know.
- All the personas were assumed and none was grounded.

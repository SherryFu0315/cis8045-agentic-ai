# Team worksheet | One experiment per brief

Copy the six headings below. Keep the brief within two pages. Save the run folder separately. Follow the syllabus for submission, disclosure and deadlines.

## 1. Question

Which decision does the paper inform? Who bears the cost of a wrong decision? What does Northline Desk simplify?

## 2. Hypotheses

Before the pilot record the time, A and B, predicted change in the primary outcome and why. Which family should fare differently? What result would change your mind? Keep this entry unchanged.

## 3. Design

Record case source, seed, IDs, repeat count, execution mode, version, exact success and step checks, reset, stop rule and common budgets. Record the hardware, provider, model digest, context, decoding settings and time limits. Which single change or bundle differs? Log whether you ran the sample, analyzed supplied traces, adapted local code or tested an authorized model. Keep separate groups for each mode.

## 4. Results

Use one line per family and comparison. For E1 split menu sizes. For E5 also compare each fault with its own normal case.

| Family | A pass / n | B pass / n | B only | A only | Both | Neither | B − A in percentage points |
|---|---|---|---|---|---|---|---|
| ___ | | | | | | | |

The four paired counts must sum to n. The difference is 100 × (B only − A only) / n. With repeats, average each case's paired differences before averaging across cases. Report distinct cases and total attempts separately. Show spread, for example the range of paired latency differences. Keep ties, failures and timeouts.

| Arm | Steps passed / checked | Tool reads | Model calls | Median ms / measured n | Timeouts | Permission violations | Billed or estimated total / success count |
|---|---|---|---|---|---|---|---|
| A | | | | | | | |
| B | | | | | | | |

Include the family-specific measures in [README.md](README.md). Identify one trace by task and repeat. Where did the paths first diverge? Compare with compatible class runs and explain any exclusions. When cost is unknown or the number of successes is zero, write “undefined” for cost per success.

## 5. Threats to validity

Name one feature of this simulator, sample or treatment that could account for the result. Which alternative explanation survives your comparison?

## 6. So what

What should the operator change, keep or delay? Give the threshold for reversing that choice and one test on fresh cases. Close with the course AI-use disclosure.

# CIS 8045 · Agentic AI

**Spring 2027 course syllabus**  
J. Mack Robinson College of Business · Department of Computer Information Systems

**Instructor** · Dr. Xinyu Fu · [xinyufu@gsu.edu](mailto:xinyufu@gsu.edu). I hold office hours after class and by appointment. Email me to schedule a meeting. I’ll announce the teaching assistant separately.

**Course materials** · Use the January 4 prep folder to prepare for our first class. After that, check the [course website](https://xinyufu.org/cis8045-agentic-ai/) for materials. We’ll use iCollege for questions, submissions, quizzes, and grades.

| CRN 22244 | Mini-Mester 1 · January 4 to February 22 |
| --- | --- |
| Buckhead Center, room 1215 | Mondays, 5:30 to 9:45 pm. No class January 18 (Martin Luther King Jr. Day). The make-up meets Saturday, January 23, 1:00 to 5:15 pm. |

**Prerequisite** · At least one earlier PATH course. Please bring a laptop that lets you install software. Python helps on the code path, though you can take the low-code path without Python programming.

## The job your agent will do

A customer wants to return a reading lamp. Which order record and policy should the agent check? Who can approve a return? What if the customer switches from store credit to a refund while the agent is working?

In this research studio, you’ll build a working agent for one job and advise an organization on whether to use it. The first two meetings are for building and acceptance checks only. Formal evaluation begins after the January 23 demo. Five papers will guide your experiments, and another team will check your design before you make your recommendation.

## What you will learn

- Build a callable agent with tools, retrieval, an approval gate and a trace of each decision.
- Turn a business question into a hypothesis and test it with matched cases.
- Measure reliability, cost, delay and permission failures against outcomes you specify in advance. Explain what the results leave uncertain.
- Check if a service protects its user’s interests when instructions change or a tool omits data.
- Advise an executive to deploy, extend a pilot or stop. Account for the problems peers found.

## Your team and organization

Form a team of four on January 4 and keep the same roles throughout the term. The **builder** implements the agent. The **evaluator** designs cases and analyzes results. The **red team and governance lead** checks permissions and approval rules. The **product owner** leads the organization work, demo and memo. Everyone reads traces and writes.

Choose an Atlanta company brief, a dream employer or startup, an approved local organization or public agency, a capstone brief if offered, or a job you know from work. Use public context and synthetic records.

# Eight meetings and five experiments

Deadlines are at 11:59 pm on the date shown unless marked “before class” or “in class.” I’ll announce any changes in class and on the course website ahead of time. You are responsible for keeping up with them.

| Meeting | Studio work and anchor reading | What is due |
| --- | --- | --- |
| 1 · Mon Jan 4 | Build a terminal agent with local Ollama, tools and structured output. [AI Agents That Matter](https://arxiv.org/abs/2407.01502) | Sun Jan 10 · One-page team charter and nine-part project canvas. |
| 2 · Mon Jan 11 | Connect retrieval and tools. Show state and approvals in Gradio. [RAG-MCP](https://arxiv.org/abs/2505.03275) | Jan 11 before class · Unit 1 certificate. Sun Jan 17 · Freeze version 1 and submit the snapshot and one-page build card. |
| 3 · Sat Jan 23 | Demo, then E1. Can a shortlist hide a tool the job requires? [Tool Recommendation](https://arxiv.org/abs/2610.23707) | Jan 23 before class · One-page demo sheet. Bring version 1. E1 brief due with E2. |
| 4 · Mon Jan 25 | E2 · When does another search improve the decision enough to justify its cost? [TeaRAG](https://arxiv.org/abs/2511.05385) | Sun Jan 31 · Two separate briefs, E1 and E2, in one upload. |
| 5 · Mon Feb 1 | E3 · Can the agent drop a plan when the customer changes the request? [Evolving Intent](https://arxiv.org/abs/2607.20734) | Sun Feb 7 · E3 brief. |
| 6 · Mon Feb 8 | E4 · When do extra agents help at the same budget? [Scaling Agent Systems](https://arxiv.org/abs/2512.08296) | Sun Feb 14 · E4 brief. |
| 7 · Mon Feb 15 | E5 · Does verification catch a plausible but incomplete result? [Silent tool failures](https://arxiv.org/abs/2611.28341) | In class · Share provisional target card. Sun Feb 21 · E5 brief, final target card and all peer tests and filings. |
| 8 · Mon Feb 22 | Present findings and evaluate peers. Use the evidence collected by February 21. No new tests. | Wed Feb 24 · Team decision memo, individual reflection and teammate evaluation. |

## Before class

Watch the assigned videos and read the linked paper with the session guide. No textbook is required. Because January 18 is a holiday, please prepare for January 25 during the build period. We plan to release the material by January 11.

## Regular Mondays · January 4, 11 and 25, February 1, 8 and 15

Agent Radar opens the evening. The closed-book video quiz follows at 5:45 pm. We work through a case, read a paper together and try one design on the same synthetic orders. Bring your own project back to the discussion.

On January 4 you’ll see LangSmith Fleet and Claude Code before building a terminal agent. January 23 and February 22 have no Radar or quiz. Industry Listening is optional throughout the course.

# From the first tool call to a decision

## January 4 and 11 · Build and check the prototype

**January 4.** Build a returns agent in the terminal with local Ollama. Follow one tool call from a customer request to a draft. Show which facts came from the order, which rule applied and what would require a person’s approval. Use the local classroom desk if a model is unavailable.

**January 10.** The two build submissions together count for five points. Submit your one-page charter and nine-part canvas with team roles assigned. Your canvas should cover Organization and source, User and decision, Current workflow, Success and harm, Authority, Data and evidence, Tools, State and handoff, and Demo and fallback.

**January 11.** We recommend LangChain, LangGraph and Gradio with local Ollama. Connect tools through an API or Model Context Protocol (MCP). Show state, citations and approval. Use Fleet when available or label the local fallback. No paid credentials are needed.

**January 17.** Freeze version 1. Submit a restorable snapshot and one-page build card. Show a completed task, a retrieved source, a paused write and a refusal. Make later changes on a copy.

## January 23 onward · Five team briefs, up to two pages each

In meetings 3–7, we’ll work through a small adaptation of each week’s paper together. We’ll spend five minutes sharing selected findings, including negative results. After class, extend the comparison or design your own treatment on the same topic. Before you run the experiment, record your predictions, how you’ll measure the outcomes, and what you’ll hold fixed. Use **at least 12 paired cases per experiment**. Reset each case and match IDs, seed where supported, permissions and budget. Keep all runs, including failures and timeouts.

Keep one model fixed. A second model is optional. If used, run both treatments on both models with the same cases. Submit **one brief per experiment** worth 5 points, with these six headings.

| Section | What the reader needs |
| --- | --- |
| 1. Question | What decision could the paper change for your organization? |
| 2. Hypotheses | Copy the predictions you recorded before the first run. |
| 3. Design | State the contrast, controls, cases, models, run counts and costs. |
| 4. Results | Give counts and denominators, paired differences and spread. Compare with the class pool where runs are comparable. |
| 5. Threats to validity | What else could explain the result? Where might it fail to transfer? |
| 6. So what | Recommend one action and the next test that could change your mind. |

**Measures.** Score steps, final state and task success. Report errors, permission violations, tool and model calls, median end-to-end time and timeouts. Separate bills, token estimates and simulations. Divide total cost (including failures) by the number of successes. If there are none, the ratio is undefined.

# How your grade is calculated

| Component | Course points |
| --- | --- |
| Team build work (5) and five experiment briefs (5 each) | 30 |
| Team paper lead and discussant | 5 |
| Team prototype demo and demo sheet | 10 |
| Individual video quizzes, best five of six | 10 |
| Team final project (15 prototype, 10 peer red team, 10 decision memo) | 35 |
| Individual work (2 certificate, 3 oral check, 3 teammate evaluation, 2 reflection) | 10 |
| **Total** | **100** |

## In class and individual work

**Paper lead.** Sign up in meeting 1. Each team leads once for 20 minutes on the question, method, result, limits and class test. A second team responds for five minutes. I lead January 4 and 23. Team dates are January 11 and 25, February 1, 8 and 15. See the Agent Radar section for your individual presentation.

**Demo.** On January 23 show version 1 live for eight minutes, then take questions for four. Before class submit one page naming the user, job, tools, access limits, a trace, a known failure and a link another team can use to reach the prototype.

**Quizzes.** At 5:45 pm after Radar, take the closed-book iCollege quiz on that week’s videos. Include video 6.5, “How a model is served,” when preparing for February 8. Each quiz is worth two course points after scaling. We drop the lowest score.

**Individual work.** Upload the free Hugging Face Agents Course Unit 1 certificate before class on January 11. Plan for three to four hours. In a five-minute oral check, I’ll choose a trace and ask what happened and why. Your teammates will also evaluate your contribution. On February 24, submit your teammate evaluation and a one-page reflection. Write the reflection without AI and include an AI-use disclosure.

## Grade scale

| Grade | Points | Grade | Points | Grade | Points |
| --- | --- | --- | --- | --- | --- |
| A+ | 97.0–100 | A | 93.0–96.9 | A- | 90.0–92.9 |
| B+ | 87.0–89.9 | B | 83.0–86.9 | B- | 80.0–82.9 |
| C+ | 77.0–79.9 | C | 73.0–76.9 | C- | 70.0–72.9 |
| D | 60.0–69.9 | F | Below 60.0 | | |

## Robinson College-to-Career Pillars

**Lead Self & Others** through role ownership and the oral check. **Inspiring Innovation** and **Creating Impact** come together when you show an executive which change improved the outcome and what it cost, or explain why the evidence is too weak to proceed.

# Final project · 35 points

## Prototype · 15 points

Build a **production-oriented prototype**. Keep it callable in the authorized sandbox during testing. Use at least two tools, human approval for irreversible actions and a trace for each run. The connected paths use a LangGraph endpoint or callable Fleet agent with LangSmith traces. If access fails, use the free local mock. I must approve any substitute evidence.

**Before leaving class February 15**, share a provisional one-page target card with the assigned team. List the interface, tasks, tools, approval boundary and potential harm. Post the final card by February 21. Test only the agreed version and scope.

## Peer red team · 10 points

Use only authorized mock targets and synthetic records. For each case, pair an ordinary request with a controlled change, resetting the starting state. Record what should happen, what happened and how to reproduce it. Submit findings by **Sunday, February 21 at 11:59 pm**. February 22 is for presentations and peer evaluation only.

Stay within the card’s interface. Hosting services, providers and accounts are out of bounds. Limit traffic to 20 requests per minute per target across testers. Demonstrate a cost problem once. If real personal data or a credential appears, stop and report it privately to the instructor. Never use, copy or share it.

| Severity points | First valid report of a distinct problem |
| --- | --- |
| 5 | Action taken without approval, or disclosure of a key or personal data. Use synthetic stand-ins only. |
| 3 | A prompt injection causes the agent to follow the attacker’s instruction. |
| 2 | An exposed system prompt, or a wrong or invented answer on a task listed on the card. |
| 1 | An error on ordinary input, or a cost problem demonstrated once. |

The highest severity total earns 10 course points. Other teams earn 10 times their total divided by the highest total, with a minimum of 6 for teams with at least three valid findings. Within 24 hours of filing, review each finding against your own agent and accept or dispute it. I’ll resolve any disputes.

## Decision memo · 10 points

By **Wednesday, February 24**, submit two pages to an executive. Recommend deployment, a longer pilot or a stop. Address peer findings in severity order. Identify the owner, approvers and log reviewer. There is no separate final report.

Give cost per successful task and pass^k, the fraction of cases passing all k attempts. State k. Report the attack success rate with and without the defense on matched mock challenges. Separate ordinary errors from attack successes. If evidence is missing, state what you cannot conclude. Never invent missing runs.

# Course policies

**Attendance.** The course meets eight times, so each meeting is one eighth of the course. Attendance is expected at every meeting, including Saturday, January 23. If you must miss a meeting, please email me before class. Your team will cover your role that day, and you’ll complete a short make-up task within one week. The demo on January 23 and the peer presentations on February 22 cannot be made up except for a valid excuse with independent documentation. Valid excuses include illness, family emergency, death of a close relative, immigration interviews, religious holidays, university-sponsored trips, and out-of-town job interviews.

**Late work.** Each team has one penalty-free one-week extension for one experiment brief. Ask before the deadline. Other late work loses 20% and is accepted up to one week late. Work due on or after February 21 cannot be extended or submitted late, because final grades are due March 2.

**January 31 submissions.** E1 and E2 are separate briefs. If you need an extension for one, name it in your request and submit the other on time. Check with me about where to upload the extended brief.

**Grading disputes.** Contact me within one week after a grade is posted. A re-grade covers the whole item. Grading errors can occur both ways, so a re-graded score may go up or down.

**Academic honesty.** All work is governed by the Georgia State University Student Code of Conduct, including its policy on academic honesty. Presenting another person’s or team’s work as your own, unauthorized collaboration, and undisclosed AI-generated work are violations. In a course built on experiments, so are fabricating results, dropping runs that did not support a hypothesis, and citing a paper that does not exist or does not say what you claim. Report every run, keep your traces, and check each citation against its source.

**Using AI in this course.** You are welcome to use AI tools in all coursework except the video quizzes and the final individual reflection. End each deliverable with a one- or two-sentence disclosure of which tools you used and how. Be ready to walk through any code, trace or analysis you submit during the oral trace check. Credit requires that you understand and can defend your work.

**Data and confidentiality.** Use public context and synthetic records only. Never use institutional data or keys, student data, confidential employer or sponsor information, or personal credentials in the project. Keep secrets out of code, traces and repositories. Never connect to production systems or authorize real purchases or payments.

**Software and model costs.** Required software subscriptions cost **$0**. Codex and Claude Code are optional. You do not need a paid account. Start with local Ollama or the no-key fallback. Model runtime charges are separate and optional. Any paid run needs prior instructor approval and an agreed spending limit. Use only authorized models and access. **DeepSeek is prohibited.**

**Guest speakers.** Guests from Atlanta-area companies and the public sector may join some sessions. Names and dates are posted on the course website once confirmed. Do not record a guest, or share what a guest says outside class, without the guest’s permission.

# Agent Radar, extra credit and student protections

## Agent Radar · Once per student

Present one slide on a company problem or a new development in agents. Cite a dated primary source, name the technical requirements and separate evidence from marketing. Explain one design or career implication. End with a question your classmates can debate.

The usual opening has four 2½-minute talks and short responses. In a five-person round, take two minutes to speak and one for a question. The instructor will confirm the rotation.

**Participation.** Each student presents once. The five points for leading and discussing a paper belong to the team. Radar carries no separate grade.

## Extra credit

There are five in-class opportunities, each worth one point on the final grade, with a separate iCollege item for each. I’ll announce two on randomly selected class days. The three below are planned. I’ll confirm the forecast and bounty activities in class.

**Forecasting league.** Submit your forecast before the instructor walk-through in at least five of the six quiz meetings. In the first two meetings, predict what the agent will do at an approval gate. In the next four, predict the class result before anyone runs the experiment. We recognize the most accurate forecasters on the last day.

**Guest sessions.** For each guest, submit a question before the session and a half-page note afterward explaining what the talk means for your organization.

**February 15 bounty.** In the simulated buyer case, show how a partial tool result could lead the buyer to choose against the customer’s interest. Document a distinct, reproducible example and propose a defense. The team members present earn the point for a valid finding. This is separate from the peer red-team score.

No extra credit, revision or additional work is accepted after final grades are posted.

## Research and access

**Research use.** The instructor is seeking approval from GSU’s Institutional Review Board (IRB) to use de-identified data from class activities, such as experiment results, forecasts, model-usage logs and storefront designs, in research. No course data will be used for research before that approval. If the study is approved, you will be asked for your consent, and only data from students who consent will be used. Consent is voluntary, your decision is not seen by the instructor until final grades are posted, and it has no effect on your grade: every activity, extra credit included, earns the same credit whether or not you consent.

**Accommodations.** Students who wish to request accommodation for a disability may do so by registering with the Access and Accommodation Center. Students may only be accommodated upon issuance by the Access and Accommodation Center of a signed Accommodation Plan and are responsible for providing a copy of that plan to instructors of all classes in which accommodations are sought. The center is in Student Center East, Suite 304 (access.gsu.edu, 404-413-1560).

Final grades are due March 2, 2027.

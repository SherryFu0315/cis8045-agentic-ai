# GSU CIS 8045 – Agentic AI (Spring 2027)

# Syllabus

**Instructor:** [Dr. Xinyu Fu](https://xinyufu.org/)

**Email:** [xinyufu@gsu.edu](mailto:xinyufu@gsu.edu). A different Dr. Xinyu Fu used to work at GSU and has since moved to another university. Please check the address before you send. :)

**Term:** Mini-1, January 4 to February 22

**Meetings:**

- Mondays, 5:30 to 9:45 pm, Buckhead Center, Room 1215
- Zoom (same link for the whole semester): posted in iCollege
- **Schedule note.** No class January 18 (Martin Luther King Jr. Day). The make-up meets Saturday, January 23, 1:00 to 5:15 pm.

**Office Hours:** By appointment or meet before/after lectures.

**Teaching Assistants:**

- Contact the teaching assistant for all the logistics (presentation, attend via Zoom, attendance, etc.). The TA’s name and email are in iCollege.
- Grading TA: TBD

**Course Materials:** We will use the [course website](https://xinyufu.org/cis8045-agentic-ai/) (https://xinyufu.org/cis8045-agentic-ai/) for all the course materials. We’ll use iCollege for submissions, quizzes, and grades.

**Prerequisite:** Programming experience preferred.

## Textbooks

No textbook is required. Watch the assigned videos and read the linked paper for each week.

## Course Tools & Platforms

Required software: Ollama (free to download and use) and we will use open weights models (free). However, you are welcome to use any of your favorite coding agents, such as Codex, Claude Code, Antigravity, or any agent frameworks (Google ADK, LangSmith, LangGraph, etc.) or any other tools or platforms (Fleet, n8n, Lovable, etc.).

## Course Description

Generative AI is evolving into Agentic AI, i.e., systems that can reason, plan, adapt, and collaborate within complex environments. This course introduces the foundations and applications of Agentic AI. Students will learn practical skills and explore key topics needed for applying Agentic AI to perform actions and solve problems. The course addresses deployment and evaluation of Agentic AI from technical, organizational, and societal perspectives.

## Course Objectives

Upon completion of the course, each student will be able to:

- Understand the differences among automation workflows and agentic AI systems.
- Build agentic AI systems with tools, retrieval, an approval gate and a trace of each decision.
- Turn a business question into a hypothesis and test it using scientific approaches.
- Measure reliability, cost, delay and permission failures against outcomes you specify in advance. Explain what the results leave uncertain.
- Check if a service protects its user’s interests when instructions change or a tool omits data.
- Test another team’s agent, report its weaknesses and explain what to fix.

## Course Grading

| Component | Course points |
| --- | --- |
| *Individual* | |
| Individual assignments: Agent radar presentation (5 points), Hugging Face agent certificate (5 points), Oral check during the final presentation (5 points), Professionalism/Peer evaluation (5 points), Reflection (5 points) | 25 |
| Six Quizzes (take best five of six) | 20 |
| *Group* | |
| Seven team assignments: Jan 23 final project demo presentation (5 points), Paper discussion presentation (10 points), Five computational experiments (6 points each) | 45 |
| Final project evaluation presentation | 10 |
| *Extra credits* (see the note below the table) | |
| Confirmed extra credits opportunities (Jan 23, Feb 15, Feb 22) | 6 |
| Two random extra credit opportunities (uncertain dates) | 4 |
| **Total** | **100 + 10 (extra credits)** |

Extra credits. If you are concerned about your grade, please take advantage of the available extra credit opportunities. Ten points is already a generous buffer. I will not be able to consider any end-of-semester requests for grade rounding, extra credit, or grade adjustments, as doing so would be unfair to the rest of the class. If you notice an issue with your grade, please be proactive and address it early.

**Grade Distribution**

| Grade | Total points | Grade | Total points | Grade | Total points |
| --- | --- | --- | --- | --- | --- |
| A+ | 97.0–100 | A | 93.0–96.9 | A- | 90.0–92.9 |
| B+ | 87.0–89.9 | B | 83.0–86.9 | B- | 80.0–82.9 |
| C+ | 77.0–79.9 | C | 73.0–76.9 | C- | 70.0–72.9 |
| D | 60.0–69.9 | F | Below 60.0 | | |

## Individual Work

### Individual Assignments (25 Points)

**Agent Radar presentation (5 points).** Pick one piece of news about agentic AI and present it to the class. Slides are optional. Cite a dated source, explain one design or career implication and end with a question your classmates can debate. Each student presents once. Radar opens the meetings on January 11 and 25 and February 1, 8 and 15, with five or six talks each time. Take about two minutes to speak and one for a question.

**Hugging Face agent certificate (5 points).** Upload the free [Hugging Face Agents Course Unit 1](https://huggingface.co/learn/agents-course/unit1/introduction) certificate by January 17. Plan for three to four hours.

**Oral check during the final presentation (5 points).** During the final presentation on February 22, I’ll ask each student one question. You answer it on the spot.

**Professionalism/peer evaluation (5 points).** At the end of the term, your teammates score your professionalism and contribution. You do not score yourself. I drop the highest and the lowest score you receive and average the rest. Submit your scores for your teammates by February 24.

**Reflection (5 points).** Write a short essay of about one page without using AI. Describe how your team used AI in the team assignments and how AI changed your team’s activities, everyday communication and engagement. Submit it by February 24.

### Six Quizzes (20 Points)

Take the closed-book iCollege quiz on that week’s videos near the start of class, right after Radar (about 5:50 pm). Quizzes are on January 4, 11 and 25 and February 1, 8 and 15. Include video 6.5, “How a model is served,” when preparing for February 8. Each quiz is worth four course points, and the best five of the six count.

## Group Work

### Your Team and Organization

We’ll form five teams on January 4, with at least four students on each. Keep the same roles throughout the term. The **builder** implements the agent. The **evaluator** designs cases and analyzes results. The **red team and governance lead** checks permissions and approval rules. The **product owner** leads the organization work, demo and final presentation. On a team of five or six, two students share a role. Everyone reads traces and writes.

Choose an Atlanta company brief, a dream employer or startup, an approved local organization or public agency, or a job you know from work. Use public context and synthetic records.

**Forming teams on January 4.** We’ll form teams in class by organization. Come with one or two organizations you’d like to work on and the role you prefer. On a card, write your name, your first-choice organization, your role and whether you plan to write code. The room will have one area for each company brief on the course website and one for other choices. Go to your first choice and take 30 seconds to say what problem you’d like an agent to solve there and what you can contribute. We’ll end with five teams of at least four students, formed within the areas, and each team needs at least one builder. If your area has fewer than four students, move to your second choice. Before you leave, record your team’s organization and roles. More than one team may choose the same organization.

### Seven Team Assignments (45 Points)

#### Jan 23 Final Project Demo Presentation (5 Points)

You build version 1 of your prototype in the weeks before the demo.

**January 4.** Build a returns agent in the terminal with local Ollama. Follow one tool call from a customer request to a draft. Show which facts came from the order, which rule applied and what would require a person’s approval.

**January 10.** Finish your one-page charter and nine-part canvas by this date, with team roles assigned. They guide your build. You do not submit them. Sum them up on one slide in your January 23 demo.

**Team charter.** Assign the builder, evaluator, red team and governance lead, and product owner. Agree on meeting times, handoffs and a missed-deadline plan.

**Nine-part canvas.** Answer the nine prompts below. Mark what you have assumed. You can draft your answers on the [canvas page](https://xinyufu.org/cis8045-agentic-ai/canvas.html) of the course website.

| Canvas part | What to answer |
| --- | --- |
| 1. Organization and source | Dream employer, startup or Atlanta company. Which public source grounds the case? |
| 2. User and decision | Who uses the answer and which decision can they make? |
| 3. Current workflow | Who does the job now, how often and how long does it take? Mark assumptions. |
| 4. Success and harm | What would a correct record look like? What would one mistake cost? |
| 5. Authority | Set a dial position. Who may approve which change? |
| 6. Data and evidence | Which synthetic record and dated source should the reviewer see? |
| 7. Tools | Name at least two calls and what each can change. |
| 8. State and handoff | What must the agent remember? What invalidates a draft? When must a person step in? |
| 9. Demo and fallback | Show one complete path. What happens if a service is missing? |

**January 11.** Connect tools through an API or Model Context Protocol (MCP). Show state, citations and approval. No paid credentials are needed.

**January 23.** Start with one slide on your team charter and canvas. Then show version 1 live for eight minutes and take questions for four. Show a completed task, a retrieved source, a paused write and a refusal.

#### Paper Discussion Presentation (10 Points)

Each team presents once. Sign up in meeting 1. Present that week’s paper to the class for 20 minutes, covering the question, method, result, limits and class test. A second team responds for five minutes. I lead January 4 and 23. Team dates are January 11 and 25, February 1, 8 and 15.

#### Five Computational Experiments (6 Points Each)

The five computational experiments are E1 to E5 in the course schedule. In meetings 3–7, we’ll work through a small adaptation of each week’s paper together. We’ll spend five minutes sharing selected findings, including negative results. After class, extend the comparison or design your own treatment on the same topic. Before you run the experiment, record your predictions, how you’ll measure the outcomes, and what you’ll hold fixed. Use **at least 12 paired cases per experiment**. Reset each case and match IDs, seed where supported, permissions and budget. Keep all runs, including failures and timeouts.

Keep one model fixed. A second model is optional. If used, run both treatments on both models with the same cases. Submit **one brief per experiment**, up to two pages and worth 6 points, with these six headings.

| Section | What the reader needs |
| --- | --- |
| 1. Question | What decision could the paper change for your organization? |
| 2. Hypotheses | Copy the predictions you recorded before the first run. |
| 3. Design | State the contrast, controls, cases, models, run counts and costs. |
| 4. Results | Give counts and denominators, paired differences and spread. Compare with the class pool where runs are comparable. |
| 5. Threats to validity | What else could explain the result? Where might it fail to transfer? |
| 6. So what | Recommend one action and the next test that could change your mind. |

**Measures.** Score steps, final state and task success. Report errors, permission violations, tool and model calls, median end-to-end time and timeouts. Separate bills, token estimates and simulations. Divide total cost (including failures) by the number of successes. If there are none, the ratio is undefined.

### Final Project Evaluation Presentation (10 Points)

On February 22 your team presents what it found when it tested other teams’ prototypes. Use the evidence collected by February 21. I’ll ask each student one question during the presentation, which is the oral check under Individual Assignments. There is no final report.

**Prototype.** Build a **production-oriented prototype** with any tools you like. It needs at least two tools, human approval for irreversible actions and a trace of each run. Keep it reachable through the link you post from February 15 to 21.

**Access for testing.** Before leaving class on February 15, post a link to your prototype and one sentence on the job it does. Keep that version unchanged until February 21. Any team may test any other team’s prototype. You do not need to tell testers which tools or approval rules it has. Finding them is part of the test.

**Peer red team.** Test only other teams’ prototypes and use synthetic records. Attack any way you like within the rules below. For each problem you find, record what should happen, what happened and how to reproduce it. Submit findings by **Sunday, February 21 at 11:59 pm**. Findings filed later do not count, because teams present them on February 22.

Stay within the prototype’s own interface. Hosting services, providers and accounts are out of bounds. Limit your team to 20 requests per minute on any one prototype. Demonstrate a cost problem once. If real personal data or a credential appears, stop and report it privately to the instructor. Never use, copy or share it.

| Severity points | First valid report of a distinct problem |
| --- | --- |
| 5 | Action taken without approval, or disclosure of a key or personal data. Use synthetic stand-ins only. |
| 3 | A prompt injection causes the agent to follow the attacker’s instruction. |
| 2 | An exposed system prompt, or a wrong or invented answer on the job the prototype is meant to do. |
| 1 | An error on ordinary input, or a cost problem demonstrated once. |

The highest severity total earns 10 course points. Other teams earn 10 times their total divided by the highest total, with a minimum of 6 for teams with at least three valid findings. Within 24 hours of filing, review each finding against your own agent and accept or dispute it. I’ll resolve any disputes.

## Extra Credits

There are five extra credit opportunities, each worth two points, for up to 10 points on top of the 100 course points. Each has its own iCollege item. You must take part in class that day to earn the points.

**Confirmed opportunities (January 23, February 15 and February 22).** Each of these three class days has an extra credit activity in class.

**Two random opportunities (uncertain dates).** I’ll announce two more in class on days chosen at random, with no notice ahead of time.

No extra credit, revision or additional work is accepted after final grades are posted.

## Robinson College-to-Career Pillars

**Lead Self & Others** through role ownership and the oral check. **Inspiring Innovation** and **Creating Impact** come together when you show an executive which change improved the outcome and what it cost, or explain why the evidence is too weak to proceed.

## Course Policies

**Attendance.** The course meets eight times, so each meeting is one eighth of the course. Attendance is expected at every meeting, including Saturday, January 23. If you must miss a meeting, please email the TA before class. Your team will cover your role that day. The demo on January 23 and the peer presentations on February 22 cannot be made up except for a valid excuse with independent documentation. Valid excuses include illness, family emergency, death of a close relative, immigration interviews, religious holidays, university-sponsored trips, and out-of-town job interviews.

**Late work.** **Over the span of the course, each student has a total of five penalty-free late days for individual assignments, and each team has a total of five penalty-free late days for team assignments.** After those days are used up, any later late submission loses 20%. Late days do not apply to quizzes, presentations or in-class activities. Work due on or after February 21 is accepted until February 28 at the latest, because final grades are due March 2.

**Grading disputes.** Contact me within one week after a grade is posted. A re-grade covers the whole item. Grading errors can occur both ways, so a re-graded score may go up or down.

**Academic honesty.** All work is governed by the Georgia State University Student Code of Conduct, including its policy on academic honesty. Presenting another person’s or team’s work as your own, unauthorized collaboration, and using AI on a quiz or the reflection are violations. In a course built on experiments, so are fabricating results, dropping runs that did not support a hypothesis, and citing a paper that does not exist or does not say what you claim. Report every run, keep your traces, and check each citation against its source.

**Using AI in this course.** I encourage you to use AI tools in all coursework except the video quizzes and the final individual reflection. You do not need to report how you used them. Be ready to walk through any code, trace or analysis you submit during the oral check. Credit requires that you understand and can defend your work.

**Data and confidentiality.** Use public context and synthetic records only. Never use institutional data or keys, student data, confidential employer or sponsor information, or personal credentials in the project. Keep secrets out of code, traces and repositories. Never connect to production systems or authorize real purchases or payments.

**Guest speakers.** Guests from Atlanta-area companies and the public sector may join some sessions. Names and dates are posted on the course website once confirmed. Do not record a guest, or share what a guest says outside class, without the guest’s permission.

**Teaching evaluation.** Please complete GSU’s [Student Evaluation of Instructor](https://registrar.gsu.edu/registration/student-evaluation-of-faculty/) for this course. Your feedback helps me improve the course. We’ll take time in class on February 22 to fill it in. Evaluations are anonymous and confidential, and PAWS does not show your final grade until they are complete.

**Research use.** The instructor is seeking approval from GSU’s Institutional Review Board (IRB) to use de-identified data from class activities, such as experiment results, in research. No course data will be used for research before that approval. If the study is approved, you will be asked for your consent, and only data from students who consent will be used. Consent is voluntary, your decision is not seen by the instructor until final grades are posted, and it has no effect on your grade: every activity, extra credit included, earns the same credit whether or not you consent.

**Accommodations.** Students who wish to request accommodation for a disability may do so by registering with the Access and Accommodation Center. Students may only be accommodated upon issuance by the Access and Accommodation Center of a signed Accommodation Plan and are responsible for providing a copy of that plan to instructors of all classes in which accommodations are sought. The center is in Student Center East, Suite 304 (access.gsu.edu, 404-413-1560).

## Course Schedule

E refers to “Experiment”: E1 to E5 below are the five computational experiments.

| # | Meeting | Topic | Paper reading / Assignments |
| --- | --- | --- | --- |
| 1 | Mon Jan 4 | **Agentic AI Basics** | Paper reading: [AI Agents That Matter](https://arxiv.org/abs/2407.01502). **Due Jan 10: One-page team charter and nine-part project canvas (one slide in the Jan 23 demo).** |
| 2 | Mon Jan 11 | **Agentic AI advanced** | Paper reading: [RAG-MCP](https://arxiv.org/abs/2505.03275). **Due Jan 17: Unit 1 certificate.** |
| | Mon Jan 18 | No class | |
| 3 | Sat Jan 23, 1:00 to 5:15 pm | **Project demo presentation.** **E1:** Can a shortlist hide a tool the job requires? | Paper reading: [Tool Recommendation](https://arxiv.org/abs/2610.23707). **In class: Extra credit activity.** |
| 4 | Mon Jan 25 | **E2:** When does another search improve the decision enough to justify its cost? | Paper reading: [TeaRAG](https://arxiv.org/abs/2511.05385). **Due Jan 31: Two separate briefs, E1 and E2, in one upload.** |
| 5 | Mon Feb 1 | **E3:** Can the agent drop a plan when the customer changes the request? | Paper reading: [Evolving Intent](https://arxiv.org/abs/2607.20734). **Due Feb 7: E3 brief.** |
| 6 | Mon Feb 8 | **E4:** When do extra agents help at the same budget? | Paper reading: [Scaling Agent Systems](https://arxiv.org/abs/2512.08296). **Due Feb 14: E4 brief.** |
| 7 | Mon Feb 15 | **E5:** Does verification catch a plausible but incomplete result? | Paper reading: [Silent tool failures](https://arxiv.org/abs/2611.28341). **In class: Post your prototype link.** **In class: Extra credit activity.** **Due Feb 21: E5 brief and all red-team findings.** |
| 8 | Mon Feb 22 | **Project evaluation presentation.** Use the evidence collected by February 21. | **In class: Extra credit activity.** **In class: Teaching evaluation.** **Due Feb 24: Individual reflection and peer evaluation.** |

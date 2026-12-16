# CIS 8045 · Agentic AI, Georgia State University (Spring 2027)

**Course site:** https://xinyufu.org/cis8045-agentic-ai/

This is the graduate course on agentic AI in the Master of Science in Information Systems at Georgia State University's J. Mack Robinson College of Business, taught by **Dr. Xinyu Fu** ([faculty profile](https://robinson.gsu.edu/profile/xinyu-fu/) · [personal site](https://xinyufu.org)). It runs for eight weeks in Spring 2027, Mini-Mester 1.

The undergraduate course, [CIS 4394](https://xinyufu.org/cis4394-agentic-ai/), focuses on building agents from first principles. This graduate course focuses on turning an agent into a dependable service that an organization can approve and run. Four questions anchor every week: what tools the loop may call, what it is allowed to touch, how we know it did the right thing reliably and not once in a demo, and what it costs, in money and in people's time, to find out.

## What is in this repository

The course site, as static HTML.

- `index.html`: the seven weekly themes, what each week covers, and how a class session runs.
- `project.html`: the team project. Each team turns an agent into a served endpoint with a golden set of at least twenty cases, pass^k results, an error analysis, a guardrail and governance memo, a cost per successful task, and a decision memo that a manager could sign.
- `logistics.html`: grading, the two lab tracks (Python, or LangSmith's no-code builder Fleet), and course policies.
- `week1.html` to `week8.html`: the page for each class session, which we work from directly in class instead of slides. Each one has the videos and reading to do before class, the run of the evening, the week's ideas with figures and questions for the room, the trace of the week, the lab in two tracks, the studio deliverable and the synthesis. Week 8 is the final presentations. Screenshots used as figures are in `assets/shots/`, each captioned with publisher and date.
- `market.html`: a running model-market case for weeks 1 to 6 built on OpenRouter's public models list, rankings, and State of AI reports.
- `videos.html` and `videos/`: twenty-one short pre-class videos, three per week, two and a half to four and a half minutes each, with captions and the full script under each one. The slides are HTML rendered to video and the narration is a synthetic voice.

## The seven themes

1. From Model Calls to Agent Loops
2. Tool Design, MCP, and Approval Gates
3. Context Engineering, Retrieval, and Memory
4. Evaluating Reliability and Error Analysis
5. Security, Guardrails, and Governance
6. Unit Economics, Observability, and SLAs
7. Multi-Agent Systems, Frontiers, and Limits

Week 8: Executive Review and Final Presentations.

## Tech

Dependency-free HTML and CSS, no build step. The video pipeline (slide specs, rendering, narration, captions) is kept outside this repository.

## License and reuse

© 2026 Xinyu Fu. Shared for educational use; contact the instructor for reuse or adaptation. The videos quote headlines and screenshots from news sites, company engineering blogs and papers for identification and commentary, with the publisher and date shown on the slide. Statistics are cited with their source and date; verify against the primary source before quoting.

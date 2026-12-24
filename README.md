# CIS 8045 · Agentic AI, Georgia State University (Spring 2027)

**Course site:** https://xinyufu.org/cis8045-agentic-ai/

This is the graduate course on agentic AI in the Master of Science in Information Systems at Georgia State University's J. Mack Robinson College of Business, taught by **Dr. Xinyu Fu** ([faculty profile](https://robinson.gsu.edu/profile/xinyu-fu/) · [personal site](https://xinyufu.org)). It runs for eight meetings in Spring 2027, Mini-Mester 1.

The undergraduate course, [CIS 4394](https://xinyufu.org/cis4394-agentic-ai/), focuses on building agents from first principles. This graduate course runs as a research studio. Each content week starts from a question raised by a published paper. Teams write hypotheses, run a small experiment on a shared harness, pool the numbers across the class, and turn the result into a recommendation for an Atlanta-area organization. Four questions anchor every week: what tools the loop may call, what it is allowed to touch, how we know it did the right thing reliably and not once in a demo, and what it costs, in money and in people's time, to find out.

## What is in this repository

The course site, as static HTML.

- `index.html`: the schedule of the eight meetings, what each one covers, and how a week works.
- `project.html`: the team work. Each team builds one agent for an organization, writes a weekly experiment brief, demonstrates a prototype, defends the agent in a red-team round on the last evening, and hands in a decision memo.
- `logistics.html`: grading, the two paths (Python, or LangSmith's no-code builder Fleet), model access, and course policies.
- `week1.html` to `week8.html`: the page for each meeting, which we work from directly in class instead of slides. A content week has the videos and paper to do before class, the run of the evening, the week's ideas with figures and questions for the room, a reading guide for the paper, the experiment on two paths, how we read the pooled results, the studio work and the synthesis. Week 3 is the prototype demo day and week 8 is the red-team final. Screenshots used as figures are in `assets/shots/`, each captioned with publisher and date.
- `market.html`: a running model-market case built on OpenRouter's public models list, rankings, and State of AI reports.
- `origins.html`: where the word "agentic" comes from.
- `videos.html` and `videos/`: the short pre-class videos, three to five for each content week, with captions and the full script under each one. The slides are HTML rendered to video and the narration is a synthetic voice.

## The eight meetings

1. Agents, harnesses, and tools
2. Context, retrieval, MCP, and serving
3. Prototype demo day
4. Evaluation, error analysis, and cost
5. Security, guardrails, and governance
6. Multi-agent systems and model choice
7. Selling to agents: agent-facing business and agent markets
8. Red-team final

## Tech

Dependency-free HTML and CSS, no build step. The video pipeline (slide specs, rendering, narration, captions) is kept outside this repository.

## License and reuse

© 2026 Xinyu Fu. Shared for educational use; contact the instructor for reuse or adaptation. The videos quote headlines and screenshots from news sites, company engineering blogs and papers for identification and commentary, with the publisher and date shown on the slide. Statistics are cited with their source and date; verify against the primary source before quoting.

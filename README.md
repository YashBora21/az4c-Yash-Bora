# AZ4C Campus Challenge — Yash Bora

This repository contains my Level 5 support agent and Level 4 HR handbook assistant. Each folder has its own setup instructions, tests and research notes. Run commands from the folder for the level you want to review.

| Project | What it does | Start here |
| --- | --- | --- |
| [Level 5 — Support agent](level-5/) | Tracks orders, checks refund policy and asks for approval before issuing a refund | [README](level-5/README.md) · [Research](level-5/RESEARCH.md) · [Video](https://drive.google.com/file/d/1JsKkysW1GB1B_u0haprZKuHHIks5G_BG/view?usp=sharing) |
| [Level 4 — HR assistant](level-4/) | Answers from the current handbook and cites the supporting section | [README](level-4/README.md) · [Research](level-4/RESEARCH.md) · [Video](https://drive.google.com/file/d/1GvVzr7cWbZmO9ThrmRuZ-dUmdVelIDgr/view?usp=sharing) |

Both projects use Python and a configurable OpenAI-compatible model endpoint. I developed them with Groq's `openai/gpt-oss-120b`. Copy the `.env.example` in the chosen folder to `.env` and add your own key. Keys, generated assignment data and local model-response caches are excluded from Git.

The folder READMEs explain how to generate the assignment data using the invitation email, run the browser demo and reproduce the tests. The reported results are local checks; hidden-test performance is unknown.

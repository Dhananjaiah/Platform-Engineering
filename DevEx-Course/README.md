# 09 - DevEx Course: Platform Engineering & Developer Experience (Udemy)

> Part of the [Platform-Engineering](../README.md) repo. Modules 00-08 are the Staff-interview track (markdown, hand-typed labs); this folder is the **Udemy course** track: beginner-friendly HTML slides and labs, one running story, one growing cluster.

## Build an Internal Developer Platform

A hands-on course for Udemy. One running story — **Priya's first weeks at Fastbite**, a 40-developer food-delivery
startup — and one growing artifact: the `fastbite-platform` cluster. Every module has:

- **`Slides.html`** — a keyboard-driven deck (← → to move, Ctrl+P for PDF) built around the day's story
- **`demo.html`** — a step-by-step lab with copy-ready commands and **real captured output**
- (coming per module) a lecture script and quiz

## Modules

| # | Module | Status | Slides | Lab |
|---|---|---|---|---|
| 1 | The Platform Engineering Mindset | ✅ built & verified (rebuilt on pinned versions, 2026-12-04) | [slides](Module01-Platform-Mindset/Slides.html) | [lab](Module01-Platform-Mindset/demo.html) |
| 2 | DevEx Fundamentals (DORA, SPACE, friction audit) | ✅ built & verified | [slides](Module02-DevEx-Fundamentals/Slides.html) | [lab](Module02-DevEx-Fundamentals/demo.html) |
| 3 | Platform Architecture & Reference Design | ✅ built & verified | [slides](Module03-Platform-Architecture/Slides.html) | [lab](Module03-Platform-Architecture/demo.html) |
| 4 | Infrastructure Foundations (OpenTofu, Crossplane) | ✅ built & verified | [slides](Module04-Infrastructure-Foundations/Slides.html) | [lab](Module04-Infrastructure-Foundations/demo.html) |
| 5 | Backstage: Your Developer Portal | ✅ built & verified | [slides](Module05-Backstage-Portal/Slides.html) | [lab](Module05-Backstage-Portal/demo.html) |
| 6 | Software Templates & Golden Paths | ✅ built & verified | [slides](Module06-Templates-Golden-Paths/Slides.html) | [lab](Module06-Templates-Golden-Paths/demo.html) |
| 7 | CI/CD: A Pipeline in Every Golden Path | ✅ built & verified | [slides](Module07-CICD-Pipelines/Slides.html) | [lab](Module07-CICD-Pipelines/demo.html) |
| 8 | GitOps & Progressive Delivery (Argo CD, Rollouts) | ✅ built & verified | [slides](Module08-GitOps-Progressive-Delivery/Slides.html) | [lab](Module08-GitOps-Progressive-Delivery/demo.html) |
| 9 | Developer Environments & Preview Envs | ✅ built & verified | [slides](Module09-Developer-Environments/Slides.html) | [lab](Module09-Developer-Environments/demo.html) |
| 10 | Platform APIs & Self-Service (CRDs, CLI) | ✅ built & verified | [slides](Module10-Platform-APIs-CLIs/Slides.html) | [lab](Module10-Platform-APIs-CLIs/demo.html) |
| 11 | Observability as a Platform Capability | ✅ built & verified | [slides](Module11-Observability/Slides.html) | [lab](Module11-Observability/demo.html) |
| 12 | Security, Policy & Compliance | ✅ built & verified | [slides](Module12-Security-Policy/Slides.html) | [lab](Module12-Security-Policy/demo.html) |
| 13 | Operating the Platform as a Product | ✅ built & verified | [slides](Module13-Platform-As-A-Product/Slides.html) | [lab](Module13-Platform-As-A-Product/demo.html) |
| 14 | AI in Platform Engineering & DevEx | ✅ built & verified | [slides](Module14-AI-Platform-Engineering/Slides.html) | [lab](Module14-AI-Platform-Engineering/demo.html) |
| 15 | Capstone | ✅ built & verified | [slides](Module15-Capstone/Slides.html) | [lab](Module15-Capstone/demo.html) |
| 16 | Career & Next Steps | ✅ built & verified | [slides](Module16-Career-Next-Steps/Slides.html) | [lab](Module16-Career-Next-Steps/demo.html) |

**Versions:** every tool is pinned to the current stable release, checked against official sources — see [VERSIONS.md](VERSIONS.md). Builds abort if your tools differ.

Rebuild any module with `python3 build/m01_lab.py` (needs Docker, kind, kubectl, helm; set `PE_BIN` to a directory holding them if they are not on `PATH`). Open `Module01-Platform-Mindset/demo.html` in a browser to start. See [SANDBOX-NOTES.md](SANDBOX-NOTES.md) for how the
labs were verified.

## Video
- Module 1 video (about 14 min): [Module01-Video.mp4](Module01-Platform-Mindset/Module01-Video.mp4), with [captions](Module01-Platform-Mindset/Module01-Video.srt) and [chapters](Module01-Platform-Mindset/Module01-Video-chapters.txt). A teacher-style explanation over the real slides, and a terminal where each lab command is typed and the real captured output appears.
- [Spoken-Transcript.html](Module01-Platform-Mindset/Spoken-Transcript.html): the exact words said in the video, with timestamps, written as speech.
- The voice is synthetic (Piper, `en_US-ryan-high`). Generator and script: `build/video/`.

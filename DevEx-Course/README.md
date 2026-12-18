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

## Lesson workspace (15-minute lessons)
`workspace/index.html` is a single-page lesson screen: a situation/task/action/result card, step tabs with commands, a terminal that **replays** real captured lab output (it does not execute anything), a walkthrough with diagrams, a Pitfalls & FAQ tab, full file views, and a quiz. A time box (10, 15, 20, 30 minutes) resets the timer; 10 minutes keeps only the core steps. `workspace/transcript.html` is the matching instructor talk track with minute marks. Modules 1 and 2 are built (six lessons each, numbered 1 to 12); rebuild with `python3 build/workspace/build.py` (data in `build/workspace/lessons_m01.py` and `lessons_m02.py`; to add a module, copy `lessons_m02.py` and register it in `build.py`). Other modules are marked "coming".

To run the labs for real, use GitHub Codespaces (`.devcontainer/` at the repository root installs Docker, kind, kubectl and Helm at the pinned versions) or install the same tools on your own machine. Lesson 1 walks through both.

## Video
Every module has a narrated video (about 12–25 min each: Module 1 is about 25, Module 2 about 19, the rest 12–16): a teacher-style explanation over the real slides, and a terminal where each lab command is typed and the real captured output appears. Each comes with captions, chapters and a spoken transcript. Voice is synthetic (Piper TTS).

| Module | Video | Captions | Chapters | Spoken transcript |
|---|---|---|---|---|
| Module01-Platform-Mindset | [mp4](Module01-Platform-Mindset/Module01-Video.mp4) | [srt](Module01-Platform-Mindset/Module01-Video.srt) | [chapters](Module01-Platform-Mindset/Module01-Video-chapters.txt) | [transcript](Module01-Platform-Mindset/Spoken-Transcript.html) |
| Module02-DevEx-Fundamentals | [mp4](Module02-DevEx-Fundamentals/Module02-Video.mp4) | [srt](Module02-DevEx-Fundamentals/Module02-Video.srt) | [chapters](Module02-DevEx-Fundamentals/Module02-Video-chapters.txt) | [transcript](Module02-DevEx-Fundamentals/Spoken-Transcript.html) |
| Module03-Platform-Architecture | [mp4](Module03-Platform-Architecture/Module03-Video.mp4) | [srt](Module03-Platform-Architecture/Module03-Video.srt) | [chapters](Module03-Platform-Architecture/Module03-Video-chapters.txt) | [transcript](Module03-Platform-Architecture/Spoken-Transcript.html) |
| Module04-Infrastructure-Foundations | [mp4](Module04-Infrastructure-Foundations/Module04-Video.mp4) | [srt](Module04-Infrastructure-Foundations/Module04-Video.srt) | [chapters](Module04-Infrastructure-Foundations/Module04-Video-chapters.txt) | [transcript](Module04-Infrastructure-Foundations/Spoken-Transcript.html) |
| Module05-Backstage-Portal | [mp4](Module05-Backstage-Portal/Module05-Video.mp4) | [srt](Module05-Backstage-Portal/Module05-Video.srt) | [chapters](Module05-Backstage-Portal/Module05-Video-chapters.txt) | [transcript](Module05-Backstage-Portal/Spoken-Transcript.html) |
| Module06-Templates-Golden-Paths | [mp4](Module06-Templates-Golden-Paths/Module06-Video.mp4) | [srt](Module06-Templates-Golden-Paths/Module06-Video.srt) | [chapters](Module06-Templates-Golden-Paths/Module06-Video-chapters.txt) | [transcript](Module06-Templates-Golden-Paths/Spoken-Transcript.html) |
| Module07-CICD-Pipelines | [mp4](Module07-CICD-Pipelines/Module07-Video.mp4) | [srt](Module07-CICD-Pipelines/Module07-Video.srt) | [chapters](Module07-CICD-Pipelines/Module07-Video-chapters.txt) | [transcript](Module07-CICD-Pipelines/Spoken-Transcript.html) |
| Module08-GitOps-Progressive-Delivery | [mp4](Module08-GitOps-Progressive-Delivery/Module08-Video.mp4) | [srt](Module08-GitOps-Progressive-Delivery/Module08-Video.srt) | [chapters](Module08-GitOps-Progressive-Delivery/Module08-Video-chapters.txt) | [transcript](Module08-GitOps-Progressive-Delivery/Spoken-Transcript.html) |
| Module09-Developer-Environments | [mp4](Module09-Developer-Environments/Module09-Video.mp4) | [srt](Module09-Developer-Environments/Module09-Video.srt) | [chapters](Module09-Developer-Environments/Module09-Video-chapters.txt) | [transcript](Module09-Developer-Environments/Spoken-Transcript.html) |
| Module10-Platform-APIs-CLIs | [mp4](Module10-Platform-APIs-CLIs/Module10-Video.mp4) | [srt](Module10-Platform-APIs-CLIs/Module10-Video.srt) | [chapters](Module10-Platform-APIs-CLIs/Module10-Video-chapters.txt) | [transcript](Module10-Platform-APIs-CLIs/Spoken-Transcript.html) |
| Module11-Observability | [mp4](Module11-Observability/Module11-Video.mp4) | [srt](Module11-Observability/Module11-Video.srt) | [chapters](Module11-Observability/Module11-Video-chapters.txt) | [transcript](Module11-Observability/Spoken-Transcript.html) |
| Module12-Security-Policy | [mp4](Module12-Security-Policy/Module12-Video.mp4) | [srt](Module12-Security-Policy/Module12-Video.srt) | [chapters](Module12-Security-Policy/Module12-Video-chapters.txt) | [transcript](Module12-Security-Policy/Spoken-Transcript.html) |
| Module13-Platform-As-A-Product | [mp4](Module13-Platform-As-A-Product/Module13-Video.mp4) | [srt](Module13-Platform-As-A-Product/Module13-Video.srt) | [chapters](Module13-Platform-As-A-Product/Module13-Video-chapters.txt) | [transcript](Module13-Platform-As-A-Product/Spoken-Transcript.html) |
| Module14-AI-Platform-Engineering | [mp4](Module14-AI-Platform-Engineering/Module14-Video.mp4) | [srt](Module14-AI-Platform-Engineering/Module14-Video.srt) | [chapters](Module14-AI-Platform-Engineering/Module14-Video-chapters.txt) | [transcript](Module14-AI-Platform-Engineering/Spoken-Transcript.html) |
| Module15-Capstone | [mp4](Module15-Capstone/Module15-Video.mp4) | [srt](Module15-Capstone/Module15-Video.srt) | [chapters](Module15-Capstone/Module15-Video-chapters.txt) | [transcript](Module15-Capstone/Spoken-Transcript.html) |
| Module16-Career-Next-Steps | [mp4](Module16-Career-Next-Steps/Module16-Video.mp4) | [srt](Module16-Career-Next-Steps/Module16-Video.srt) | [chapters](Module16-Career-Next-Steps/Module16-Video-chapters.txt) | [transcript](Module16-Career-Next-Steps/Spoken-Transcript.html) |

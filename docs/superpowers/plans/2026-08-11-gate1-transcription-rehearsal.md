# Gate 1 Transcription Rehearsal Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Run the course manual's sample audio through the real Feishu-to-Hermes workflow and produce a complete, reviewable rehearsal package for Gate 1.

**Architecture:** Feishu private-chat messages enter the existing long-connection bridge and are forwarded to the isolated Hermes profile. Hermes downloads and transcribes the public audio, writes Markdown into `作业材料/`, and replies in Feishu; browser screenshots and a submission guide record the evidence.

**Tech Stack:** Hermes Agent, Feishu bot/CLI, Python bridge, yt-dlp, Whisper-compatible transcription, Markdown, browser screenshots.

## Global Constraints

- Use sample URL `https://www.xiaoyuzhoufm.com/episode/6a49649f3fb7233cbf43c439`.
- Execute through the actual Feishu private-chat bot, not a simulated local request.
- Store deliverables under `作业材料/` and do not commit downloaded audio.
- Mark this as a rehearsal because the formal assignment requires the learner's own audio/video material.
- Do not submit the homework automatically.

---

### Task 1: Restore and verify the runtime

**Files:**
- Modify: `.venv/` (untracked local runtime only)
- Verify: `tests/`

**Interfaces:**
- Consumes: `pyproject.toml` dependency definitions.
- Produces: a working Python runtime for the Feishu bridge.

- [x] **Step 1:** Recreate `.venv` with the installed Python 3.14 runtime.
- [x] **Step 2:** Install the project and development dependencies with `pip install -e .[dev]`.
- [x] **Step 3:** Run `python -m pytest -q`; expect 20 passing tests and zero failures.

### Task 2: Run the real Feishu-to-Hermes transcription

**Files:**
- Create: `作业材料/转录结果.md`
- Create: `作业材料/01-飞书运行截图.png`

**Interfaces:**
- Consumes: the configured Hermes profile, Feishu bridge, and sample URL.
- Produces: a transcript and visible Feishu execution evidence.

- [x] **Step 1:** Start the Hermes gateway and Feishu bridge, then verify both are healthy.
- [x] **Step 2:** In Feishu private chat, send the manual's download/transcribe/save instruction and wait for the execution plan response.
- [x] **Step 3:** Send `继续`, wait for completion, and capture the bot input/output screenshot.
- [x] **Step 4:** Verify the Markdown transcript exists, is non-empty, and matches the source audio topic.

### Task 3: Capture boundaries and prepare homework evidence

**Files:**
- Create: `作业材料/02-转录结果截图.png`
- Create: `作业材料/03-能力边界截图.png`
- Create: `作业材料/关卡1作业.md`

**Interfaces:**
- Consumes: the verified transcript and Feishu conversation.
- Produces: a ready-to-review rehearsal package matching the manual's evidence categories.

- [x] **Step 1:** Ask the bot `你能总结一下你的能力边界吗？你现在能做什么，不能做什么吗` and capture its answer.
- [x] **Step 2:** Render the actual transcript and capture a readable content screenshot.
- [x] **Step 3:** Write `关卡1作业.md` with source, execution result, evidence links, gains, blockers, and the formal-submission caveat.
- [x] **Step 4:** Run tests, inspect every artifact, scan tracked output for secrets, and report exact file paths.

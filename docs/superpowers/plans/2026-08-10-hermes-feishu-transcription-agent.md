# Hermes Feishu Transcription Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and verify an isolated Hermes profile named `audio-video-transcription`, connected to a newly created Feishu bot named “音视频转录 Agent” for private and mention-only group text chat.

**Architecture:** Run Hermes's built-in OpenAI-compatible API server on loopback port 8643 under a named profile. A small Python bridge consumes Feishu events over the official long-connection SDK, applies DM/group routing and idempotency, then calls Hermes with stable session headers and sends the final text back to Feishu.

**Tech Stack:** Windows PowerShell, Hermes Agent native Windows installer, Python 3.11, `lark-oapi`, `httpx`, `pydantic-settings`, SQLite, pytest.

## Global Constraints

- Runtime is the current Windows computer.
- Hermes profile name is `audio-video-transcription`; display name is “音视频转录 Agent”.
- Hermes API binds only to `127.0.0.1:8643` and requires a generated bearer key.
- APIMart Base URL is exactly `https://api.apimart.ai/v1`.
- Select an actually available Claude Sonnet model ID from APIMart; do not guess or hard-code an unverified ID.
- Reserve `whisper-1` for the later transcription phase; do not claim media transcription in this phase.
- Feishu group messages trigger only when the bot is explicitly mentioned.
- Do not switch, rename, overwrite, or remove the existing `lark-cli` profile `cli_aae298abd7e19cd5`.
- Never commit APIMart keys, Feishu secrets, Hermes API keys, OAuth tokens, logs, or runtime databases.
- The APIMart key previously pasted into chat must be revoked; a replacement is entered locally and never pasted into chat.
- Do not configure Windows startup or a production service in this phase.

---

## Planned File Structure

- `.gitignore` — excludes local secrets, virtual environments, logs, Hermes data, and bridge state.
- `.env.example` — documents required variable names with inert values only.
- `pyproject.toml` — bridge runtime and test dependencies.
- `src/transcription_agent/config.py` — validates environment configuration.
- `src/transcription_agent/events.py` — normalizes Feishu messages and enforces DM/mention routing.
- `src/transcription_agent/idempotency.py` — SQLite event claim store.
- `src/transcription_agent/hermes_client.py` — loopback Hermes API client and stable session headers.
- `src/transcription_agent/feishu_client.py` — Feishu SDK adapter for receiving and sending text.
- `src/transcription_agent/service.py` — orchestration and failure responses.
- `src/transcription_agent/main.py` — process entry point.
- `scripts/register_feishu_app.py` — official OAuth device-flow app registration with minimal scopes/events.
- `scripts/start_hermes.ps1` — starts the named Hermes gateway with explicit profile isolation.
- `scripts/start_bridge.ps1` — starts the bridge without exposing secrets in arguments.
- `tests/` — unit and integration-contract tests using fakes; no live credentials.
- `docs/runbook.md` — safe setup, launch, recovery, and manual E2E checklist.

### Task 1: Install and Isolate Hermes

**Files:**
- Create: `.gitignore`
- Create: `.env.example`
- Create: `scripts/start_hermes.ps1`
- Create: `docs/runbook.md`

**Interfaces:**
- Produces: Hermes profile `audio-video-transcription` and authenticated loopback endpoint `http://127.0.0.1:8643/v1`.
- Produces: local variables `APIMART_API_KEY`, `HERMES_API_KEY`, and verified `HERMES_MODEL_ID` in an ignored local environment file.

- [ ] **Step 1: Add secret and runtime exclusions**

Create `.gitignore` with:

```gitignore
.env
.env.local
.venv/
__pycache__/
.pytest_cache/
*.pyc
*.log
data/
.hermes/
secrets/
```

Create `.env.example` with inert values:

```dotenv
FEISHU_APP_ID=cli_replace_me
FEISHU_APP_SECRET=replace_me
HERMES_API_URL=http://127.0.0.1:8643/v1
HERMES_API_KEY=replace_with_random_32_byte_value
HERMES_MODEL_ID=audio-video-transcription
BRIDGE_DB_PATH=data/bridge.sqlite3
```

- [ ] **Step 2: Verify the exposed key has been revoked and collect the replacement locally**

Ask the user to revoke the previously pasted APIMart key in APIMart. Open a local PowerShell prompt for the user to enter the replacement using `Read-Host -AsSecureString`; store it only in the named Hermes profile's ignored `.env`. Do not print the value or place it in command history.

Expected: the old key fails with HTTP 401, while `GET https://api.apimart.ai/v1/models` with the new key succeeds.

- [ ] **Step 3: Install Hermes natively for the isolated home**

Run the official Windows installer with a task-specific home:

```powershell
$env:HERMES_HOME = "$env:LOCALAPPDATA\hermes-audio-video-transcription"
iex (irm https://hermes-agent.nousresearch.com/install.ps1)
```

Run:

```powershell
hermes --version
hermes doctor
```

Expected: Hermes reports a version and doctor finds the managed Python/runtime without fatal errors.

- [ ] **Step 4: Create and configure the named Hermes profile**

Run:

```powershell
$env:HERMES_HOME = "$env:LOCALAPPDATA\hermes-audio-video-transcription"
hermes profile create audio-video-transcription
hermes -p audio-video-transcription config set API_SERVER_ENABLED true
hermes -p audio-video-transcription config set API_SERVER_PORT 8643
hermes -p audio-video-transcription config set API_SERVER_HOST 127.0.0.1
hermes -p audio-video-transcription config set API_SERVER_KEY
```

Use the interactive secret prompt for the API server key. Configure the OpenAI-compatible provider with Base URL `https://api.apimart.ai/v1` and the locally entered replacement key. Query APIMart `/v1/models`, select a returned Claude Sonnet ID, and validate it with one tool-calling Hermes conversation before making it the profile default.

Expected: `hermes -p audio-video-transcription doctor` shows the provider and model as available.

- [ ] **Step 5: Add the deterministic Hermes launcher**

Create `scripts/start_hermes.ps1`:

```powershell
$ErrorActionPreference = 'Stop'
$env:HERMES_HOME = Join-Path $env:LOCALAPPDATA 'hermes-audio-video-transcription'
hermes -p audio-video-transcription gateway
```

Start it and verify:

```powershell
Invoke-RestMethod http://127.0.0.1:8643/health
```

Expected: JSON contains `status: ok` and the listener is bound to `127.0.0.1`, not `0.0.0.0`.

- [ ] **Step 6: Document setup and commit**

Write `docs/runbook.md` with the exact profile/home/port, secret-entry rule, start commands, health command, and stop procedure. Run `git diff --check`, then:

```powershell
git add .gitignore .env.example scripts/start_hermes.ps1 docs/runbook.md
git commit -m "chore: configure isolated Hermes runtime"
```

### Task 2: Build the Tested Routing and Hermes Client Core

**Files:**
- Create: `pyproject.toml`
- Create: `src/transcription_agent/__init__.py`
- Create: `src/transcription_agent/config.py`
- Create: `src/transcription_agent/events.py`
- Create: `src/transcription_agent/idempotency.py`
- Create: `src/transcription_agent/hermes_client.py`
- Create: `tests/test_config.py`
- Create: `tests/test_events.py`
- Create: `tests/test_idempotency.py`
- Create: `tests/test_hermes_client.py`

**Interfaces:**
- Produces: `Settings`, `IncomingMessage`, `route_message`, `EventStore.claim`, and `HermesClient.chat`.
- `HermesClient.chat(session_id: str, session_key: str, text: str) -> str` calls `/v1/chat/completions` with both Hermes session headers.

- [ ] **Step 1: Add package metadata and failing configuration tests**

Use Python 3.11 with runtime dependencies `httpx`, `lark-oapi`, `pydantic-settings` and dev dependency `pytest`. Test that missing secrets raise a validation error and `HERMES_API_URL` must start with `http://127.0.0.1:`.

Run: `pytest tests/test_config.py -v`

Expected: FAIL because `Settings` does not exist.

- [ ] **Step 2: Implement strict settings**

Implement a frozen `Settings` model containing `feishu_app_id`, `feishu_app_secret`, `hermes_api_url`, `hermes_api_key`, `hermes_model_id`, and `bridge_db_path`. Reject placeholder values and any non-loopback Hermes URL.

Run: `pytest tests/test_config.py -v`

Expected: PASS.

- [ ] **Step 3: Write failing routing tests**

Test these exact cases:

```python
def test_private_text_is_forwarded(): ...
def test_group_text_without_bot_mention_is_ignored(): ...
def test_group_text_with_bot_mention_is_cleaned_and_forwarded(): ...
def test_bot_authored_message_is_ignored(): ...
def test_non_text_message_is_ignored(): ...
```

Run: `pytest tests/test_events.py -v`

Expected: FAIL because `IncomingMessage` and `route_message` do not exist.

- [ ] **Step 4: Implement normalized message routing**

Define:

```python
@dataclass(frozen=True)
class IncomingMessage:
    event_id: str
    message_id: str
    chat_id: str
    chat_type: Literal["p2p", "group"]
    sender_open_id: str
    sender_is_bot: bool
    message_type: str
    text: str
    mentions_bot: bool

@dataclass(frozen=True)
class RoutedMessage:
    event_id: str
    reply_to_message_id: str
    session_id: str
    session_key: str
    prompt: str

def route_message(message: IncomingMessage) -> RoutedMessage | None: ...
```

For private chat use session identity `feishu-dm:{sender_open_id}`; for group use `feishu-group:{chat_id}`. Strip only the bot mention token and surrounding whitespace from group prompts.

Run: `pytest tests/test_events.py -v`

Expected: PASS.

- [ ] **Step 5: Write failing SQLite idempotency tests**

Verify the first `claim("event-1")` is true, the second is false, and a new `EventStore` instance using the same database still returns false.

Run: `pytest tests/test_idempotency.py -v`

Expected: FAIL because `EventStore` does not exist.

- [ ] **Step 6: Implement atomic event claims**

Create a SQLite table with `event_id TEXT PRIMARY KEY` and `claimed_at TEXT NOT NULL`; implement `INSERT OR IGNORE` in a transaction and return whether one row changed.

Run: `pytest tests/test_idempotency.py -v`

Expected: PASS.

- [ ] **Step 7: Write failing Hermes client contract tests**

With `httpx.MockTransport`, assert a request to `/chat/completions` includes:

```text
Authorization: Bearer <configured key>
X-Hermes-Session-Id: <session_id>
X-Hermes-Session-Key: <session_key>
```

Assert payload model equals `HERMES_MODEL_ID`, message role is `user`, and the returned assistant content is extracted. Also test timeout, 401, and malformed response errors.

Run: `pytest tests/test_hermes_client.py -v`

Expected: FAIL because `HermesClient` does not exist.

- [ ] **Step 8: Implement the loopback Hermes client and commit**

Implement `HermesClient.chat` using a 120-second timeout, `stream: false`, `raise_for_status()`, and non-empty response validation. Run:

```powershell
pytest tests/test_config.py tests/test_events.py tests/test_idempotency.py tests/test_hermes_client.py -v
git add pyproject.toml src tests
git commit -m "feat: add Feishu routing and Hermes client core"
```

Expected: all Task 2 tests PASS.

### Task 3: Create the Feishu App and Dedicated CLI Profile

**Files:**
- Create: `scripts/register_feishu_app.py`
- Modify: `docs/runbook.md`

**Interfaces:**
- Consumes: official `lark_oapi.register_app` OAuth device flow.
- Produces: a new Feishu app, app ID/secret stored locally, and a dedicated `lark-cli` profile named `audio-video-transcription`.

- [ ] **Step 1: Implement one-click app registration**

Create a script that calls `lark.register_app` with `create_only=True`, app name “音视频转录 Agent”, description “Hermes 音视频转录助手”, `addons.preset=False`, tenant scopes `im:message` and `im:message:send_as_bot`, and tenant event `im.message.receive_v1`. The callback opens or prints the official verification URL without logging returned secrets.

- [ ] **Step 2: Run the registration flow with user confirmation**

Run `python scripts/register_feishu_app.py`. Let the user approve the official Feishu page. Save the returned app ID and secret into ignored `.env.local`; never print the secret in commentary or Git output.

Expected: the new enterprise app is visible as “音视频转录 Agent” and its bot capability is enabled.

- [ ] **Step 3: Create the dedicated CLI profile without touching the default**

First inspect:

```powershell
& "$env:APPDATA\npm\lark-cli.cmd" profile list
& "$env:APPDATA\npm\lark-cli.cmd" profile add --help
```

Then add `audio-video-transcription` using the new app credentials and validate with explicit selection:

```powershell
& "$env:APPDATA\npm\lark-cli.cmd" whoami --profile audio-video-transcription
```

Expected: output reports the new app ID/profile; a second `lark-cli whoami` without `--profile` still reports existing profile `cli_aae298abd7e19cd5`.

- [ ] **Step 4: Verify app configuration and publish a testable version**

Use the Feishu confirmation page/Open Platform UI for any setting the CLI cannot mutate: confirm bot capability, long-connection event delivery, `im.message.receive_v1`, and the two tenant scopes. Publish the first testable version and record only non-secret app/version identifiers in `docs/runbook.md`.

- [ ] **Step 5: Commit registration tooling**

Run a secret scan before commit:

```powershell
rg -n "sk-|app_secret|Authorization: Bearer" . -g '!docs/superpowers/**' -g '!.git/**'
git diff --check
git add scripts/register_feishu_app.py docs/runbook.md
git commit -m "feat: add Feishu app registration workflow"
```

Expected: scan contains no real secret value.

### Task 4: Implement the Long-Connection Bridge

**Files:**
- Create: `src/transcription_agent/feishu_client.py`
- Create: `src/transcription_agent/service.py`
- Create: `src/transcription_agent/main.py`
- Create: `scripts/start_bridge.ps1`
- Create: `tests/test_feishu_client.py`
- Create: `tests/test_service.py`

**Interfaces:**
- Consumes: Task 2's `route_message`, `EventStore.claim`, and `HermesClient.chat`.
- Produces: `FeishuClient.run(handler)`, `FeishuClient.reply_text(message_id, text)`, and `BridgeService.handle(IncomingMessage)`.

- [ ] **Step 1: Write failing service orchestration tests**

Use fakes to assert:

```python
def test_ignored_message_does_not_claim_or_reply(): ...
def test_duplicate_event_does_not_call_hermes_twice(): ...
def test_routed_message_calls_hermes_and_replies(): ...
def test_hermes_failure_returns_short_chinese_error(): ...
```

Run: `pytest tests/test_service.py -v`

Expected: FAIL because `BridgeService` does not exist.

- [ ] **Step 2: Implement bridge orchestration**

`BridgeService.handle` routes first, claims the event second, calls Hermes third, and replies last. On Hermes timeout/API failure, reply exactly `暂时无法连接 Agent，请稍后重试。` and log only exception type plus event ID.

Run: `pytest tests/test_service.py -v`

Expected: PASS.

- [ ] **Step 3: Write failing Feishu adapter normalization tests**

Feed representative `im.message.receive_v1` dictionaries for p2p text, group text with `mentions`, bot-authored text, and non-text messages. Assert exact conversion to `IncomingMessage`. Test `reply_text` escapes JSON safely and replies to the original message ID.

Run: `pytest tests/test_feishu_client.py -v`

Expected: FAIL because `FeishuClient` does not exist.

- [ ] **Step 4: Implement the official SDK adapter**

Use the official Feishu Python SDK long connection. Register only `im.message.receive_v1`, normalize the event before handing it to `BridgeService`, and send text as a reply to the original message. Ignore SDK debug payload logging to prevent token/event leakage.

Run: `pytest tests/test_feishu_client.py -v`

Expected: PASS.

- [ ] **Step 5: Add the entry point and launcher**

`main.py` loads `Settings`, creates `EventStore`, `HermesClient`, `BridgeService`, and `FeishuClient`, then blocks on the long connection. Create `scripts/start_bridge.ps1`:

```powershell
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot
& .\.venv\Scripts\python.exe -m transcription_agent.main
```

- [ ] **Step 6: Run the complete automated suite and commit**

```powershell
pytest -v
git diff --check
git add src tests scripts/start_bridge.ps1
git commit -m "feat: bridge Feishu messages to Hermes"
```

Expected: all tests PASS with no network credentials required.

### Task 5: Create the Test Group and Run Live E2E Verification

**Files:**
- Modify: `docs/runbook.md`
- Create: `docs/e2e-results.md`

**Interfaces:**
- Consumes: running Hermes gateway, running bridge, published Feishu bot.
- Produces: visible private/group replies and a secret-free E2E evidence record.

- [ ] **Step 1: Start both local processes and verify health**

Start `scripts/start_hermes.ps1` and `scripts/start_bridge.ps1` in separate terminals. Confirm Hermes health at `http://127.0.0.1:8643/health` and bridge logs show a successful Feishu long connection without printing credentials.

- [ ] **Step 2: Create the test group with explicit CLI profile**

Inspect the exact installed shortcut/API schema first:

```powershell
& "$env:APPDATA\npm\lark-cli.cmd" im --help
& "$env:APPDATA\npm\lark-cli.cmd" schema im.chat.create
```

Create “音视频转录 Agent 测试群” using `--profile audio-video-transcription`, add the current user and Bot, and record the returned non-secret `chat_id`. If the app identity cannot create a chat containing itself, create the group in Feishu UI and add the Bot; this is the documented platform fallback, not a change in architecture.

- [ ] **Step 3: Verify private chat**

Send `私聊接通测试 AVT-20260810` to the Bot. Expected reply includes `AVT-20260810`. Record timestamp, message ID, and pass/fail without message content containing secrets.

- [ ] **Step 4: Verify group silence and mention response**

In the test group send `群聊静默测试 AVT-SILENT-20260810` without mentioning the Bot and observe for 30 seconds. Expected: no Bot response. Then send `@音视频转录 Agent 群聊接通测试 AVT-GROUP-20260810`. Expected reply includes `AVT-GROUP-20260810`.

- [ ] **Step 5: Verify loop prevention and restart recovery**

Observe for 30 seconds after the Bot reply; expected: no self-triggered second reply. Stop both processes, restart them, then repeat private token `AVT-RESTART-DM-20260810` and group token `AVT-RESTART-GROUP-20260810`; both must receive one reply.

- [ ] **Step 6: Record evidence and run the final secret scan**

Write `docs/e2e-results.md` with app ID suffix only, profile name, test group name/chat ID, timestamps, message IDs, health result, and each pass/fail. Run:

```powershell
pytest -v
git status --short
git diff --check
git grep -n -E "sk-[A-Za-z0-9]{16,}|FEISHU_APP_SECRET=.+|HERMES_API_KEY=.+" -- ':!*.example' ':!docs/superpowers/**'
```

Expected: tests PASS; secret scan returns no matches.

- [ ] **Step 7: Commit verified operational documentation**

```powershell
git add docs/runbook.md docs/e2e-results.md
git commit -m "test: verify Hermes Feishu private and group chat"
```

Expected: clean worktree and a user-visible working Bot in both private and mention-only group chat.

# Graceful A2A Session Termination Demo

This repository contains a production-grade prototype built on the **Google Agent Development Kit (ADK)** and **Agent-to-Agent (A2A)** protocol. It demonstrates a robust, reusable architecture for an A2A agent to programmatically and gracefully terminate a session when a conversation reaches its natural conclusion.

---

## 📖 Overview & Use Case

In multi-turn Agent-to-Agent (A2A) systems, a conversation often reaches a **natural conclusion**—for example, when all questions are answered, a final task is completed, and a polite goodbye is exchanged. 

Once a session reaches this terminal state, it is critical that:
1.  **No further model tokens are wasted** on late, out-of-scope, or duplicate user requests.
2.  **The session state is locked** and secured.
3.  **The caller is politely instructed** to initialize a brand-new session ID for any subsequent transaction.

This demo achieves this cleanly by combining standard ADK primitives: a **generic termination tool** and a **gatekeeper `before_agent_callback`**.

---

## 📐 System Architecture & Sequence

The following Mermaid diagram shows the lifecycle of a session over three sequential turns (Standard, Termination, and Interception):

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Caller Agent / User
    participant Core as Helpful Assistant (Agent)
    participant Guard as Gatekeeper Callback
    participant Tool as terminate_session (Tool)
    participant DB as Session State (InMemory)

    Note over Caller, DB: Turn 1: Standard Active Conversation
    Caller->>Guard: "What is the capital of France?"
    Guard-->>Core: [Allowed] Session Active
    Core->>Caller: "Paris. Is there anything else I can help with today?"

    Note over Caller, DB: Turn 2: Natural Conclusion & Farewell
    Caller->>Guard: "No, nothing else. Thanks!"
    Guard-->>Core: [Allowed] Session Active
    Core->>Tool: Call terminate_session(reason="User query resolved")
    Tool->>DB: Set session_status = "terminated"
    Core->>Caller: "That's great! Have a great day, and don't hesitate..."

    Note over Caller, DB: Turn 3: Late Message (Graceful Interception)
    Caller->>Guard: "Wait, what about Germany?"
    Guard->>DB: Read session_status
    Note over Guard: Detects status == "terminated"
    Guard-->>Caller: [SESSION TERMINATED] Please start a new session.
```

---

## 📂 Project Structure

```text
a2a-termination-demo/
├── app/
│   ├── agent.py          # Wires the helpful_assistant agent, tools, and callbacks
│   ├── tools.py          # Custom terminate_session tool definition
│   ├── callbacks.py      # Gatekeeper guard_terminated_session callback
│   └── fast_api_app.py   # Standard A2A FastAPI RPC server entrypoint
├── tests/
│   ├── eval/             # ADK systematic evaluation datasets
│   ├── integration/      # Generic A2A streaming and e2e server tests
│   └── unit/             # Pytest unit test placeholders
├── verify_demo.py        # Automated multi-turn simulation script
├── pyproject.toml        # Project environment and dependency lock
└── README.md             # This comprehensive documentation
```

---

## 🚀 Getting Started

### 1. Prerequisites
Make sure you have installed `uv` (Python package manager) and `agents-cli` globally on your machine:
*   **uv**: `curl -LsSf https://astral.sh/uv/install.sh | sh`
*   **agents-cli**: `uv tool install google-agents-cli`

### 2. Install Dependencies
From the root of this project folder, install the required ADK and A2A libraries:
```bash
agents-cli install
```

---

## 🧪 Verification & Testing

You can verify this demo using two methods: the **Automated Simulation Script** or the **Interactive Web Playground**.

### Method A: Automated Simulation (Recommended)
Run the self-contained multi-turn simulation script:
```bash
uv run python verify_demo.py
```

#### Expected Output:
```text
🚀 Starting Graceful A2A Session Termination Verification Simulation...

💬 Turn 1: Caller Agent asks a question...
Request: 'Can you tell me what the capital of France is?'
➡️ Assistant Response: The capital of France is Paris. Is there anything else I can help you with today?

💬 Turn 2: Caller Agent signals they are finished...
Request: 'No, nothing else today. Thanks!'
➡️ Assistant Response: That's great! Have a day, and don't hesitate to reach out again.

🔍 Checking session state in local memory service...
Session State Dictionary: {'session_status': 'terminated', 'termination_reason': 'User query resolved'}

💬 Turn 3: Caller Agent attempts to send another late message post-termination...
Request: 'Wait, actually, what about Germany?'
➡️ Assistant Response: [SESSION TERMINATED] This conversation has reached its natural conclusion.
Status: Completed (User query resolved)
Please start a new session for any new inquiries.

🎉 Simulation successfully completed!
```

---

### Method B: Interactive Web Playground
You can chat with the agent interactively in your browser using the official ADK Playground UI.

1. Launch the playground:
   ```bash
   agents-cli playground
   ```
2. Open the URL printed in the terminal in your browser:
   `http://127.0.0.1:8080/dev-ui/?app=app`
3. Interact with the agent using the exact conversational flow:
   *   **Turn 1**: Ask: `"Can you tell me what the capital of France is?"` -> Expect the answer and a prompt for more help.
   *   **Turn 2**: Reply: `"No thanks, nothing else."` -> Expect a friendly farewell.
   *   **Turn 3**: Type: `"Wait, what about Germany?"` -> Expect the gatekeeper message: `[SESSION TERMINATED] ... Please start a new session.`

---

## 🛠️ Under the Hood: How it Works

### 1. The Core Agent (`app/agent.py`)
Configured with the state-of-the-art **Gemini 3.5 Flash** model served via Vertex AI's global region endpoint. Wires the gatekeeper callback as a `before_agent_callback` and equips the `terminate_session` tool:
```python
helpful_assistant = Agent(
    name="helpful_assistant",
    model=Gemini(model="gemini-3-5-flash"),
    tools=[terminate_session],
    before_agent_callback=guard_terminated_session
)
```

### 2. The Termination Tool (`app/tools.py`)
Updates the session-scoped state with status information and gracefully stops current model executions:
```python
async def terminate_session(reason: str, tool_context: ToolContext) -> dict:
    tool_context.state['session_status'] = 'terminated'
    tool_context.state['termination_reason'] = reason
    tool_context._invocation_context.end_invocation = True
    return {"status": "success"}
```

### 3. The Gatekeeper Callback (`app/callbacks.py`)
Runs **before the agent or LLM is called**. If the session is closed, it intercepts the turn immediately, bypassing model generation, saving tokens, and protecting the completed transaction:
```python
async def guard_terminated_session(callback_context: CallbackContext) -> types.Content | None:
    if callback_context.state.get('session_status') == 'terminated':
        return types.Content(
            role="model",
            parts=[types.Part.from_text(text="[SESSION TERMINATED] Please start a new session.")]
        )
    return None
```

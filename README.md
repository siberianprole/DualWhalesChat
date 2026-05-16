# Dual DeepSeek Agent Chat GUI

A simple Python desktop application for running an automatic conversation between two DeepSeek / OpenAI-compatible API agents.

The application provides a minimal graphical user interface where you can enter two API keys, define two agent personas, set stop conditions, and observe the conversation and runtime status logs.

---

## Features

- Two-agent automatic dialogue
- Supports DeepSeek / OpenAI-compatible Chat Completions API
- Simple desktop GUI built with Tkinter
- Separate API key input for Agent 1 and Agent 2
- Custom persona description for each agent
- Custom initial topic or initial message
- Configurable stop conditions:
  - Maximum number of rounds
  - Maximum runtime in minutes
  - Maximum total token usage
- Adjustable maximum output tokens per API call
- Adjustable temperature
- Conversation log panel
- Runtime / status log panel
- Basic token usage tracking
- Manual stop button

---

## Requirements

- Python 3.8 or later
- `requests`

Install the required dependency:

```bash
pip install requests
```

Tkinter is included by default in most Python installations.

If Tkinter is missing on your system, install it using your operating system's package manager.

For example, on Ubuntu / Debian:

```bash
sudo apt-get install python3-tk
```

---

## File Structure

A minimal project structure may look like this:

```text
dual-deepseek-agent-chat/
├── deepseek_dual_chat_gui.py
└── README.md
```

---

## How to Run

Save the Python script as:

```text
deepseek_dual_chat_gui.py
```

Then run:

```bash
python deepseek_dual_chat_gui.py
```

The GUI window will open automatically.

---

## Basic Usage

1. Launch the program.
2. Enter the API key for Agent 1.
3. Enter the API key for Agent 2.
4. Confirm or edit the Base URL.
5. Confirm or edit the Model Name.
6. Write the persona description for Agent 1.
7. Write the persona description for Agent 2.
8. Enter the initial topic or initial message.
9. Set the stop conditions.
10. Click **Start**.

The two agents will begin responding to each other in turn.

---

## Default API Settings

The program assumes an OpenAI-compatible Chat Completions API format.

Default Base URL:

```text
https://api.deepseek.com/v1/chat/completions
```

Default Model:

```text
deepseek-chat
```

If you are using another DeepSeek model, such as a DeepSeek v4 Flash model, replace the model name in the GUI.

---

## GUI Overview

### Left Control Panel

The left side of the window contains all input fields and runtime settings.

It includes:

- API 1 Key
- API 2 Key
- Base URL
- Model Name
- Agent 1 Persona Description
- Agent 2 Persona Description
- Initial Topic / Initial Message
- Number of Rounds
- Runtime Limit / Minutes
- Total Token Limit / k
- Max Output Tokens per Call
- Temperature
- Start button
- Stop button
- Current status

### Right Log Panel

The right side of the window contains two log panels.

#### Conversation Log

Displays the actual dialogue between Agent 1 and Agent 2.

#### Thinking / Status Log

Displays runtime information, including:

- Initialization status
- Current round
- Current responding agent
- API errors
- Token usage
- Stop conditions
- Program status

This panel does **not** display hidden model reasoning.  
It only displays program-level runtime and status information.

---

## Stop Conditions

The program stops automatically when any of the following conditions is met:

1. The maximum number of rounds is reached.
2. The runtime limit is reached.
3. The total token limit is reached.
4. The user clicks the **Stop** button.
5. An API call fails.

The **Stop** button does not interrupt an active API request immediately.  
The program will stop after the current API call finishes.

---

## Token Limit

The total token limit is entered in thousands.

For example:

```text
50
```

means:

```text
50,000 tokens
```

The program first tries to use the `usage.total_tokens` field returned by the API.

If the API does not return token usage, the program estimates token usage roughly from character count.

---

## Context Length Control

To reduce token usage and avoid overly long prompts, the program only keeps the most recent 12 dialogue entries in the API context.

This behavior is controlled by the following line:

```python
recent_history = history[-12:]
```

You can increase this number if you want the agents to remember more conversation history.

You can decrease it if you want to reduce token usage.

---

## Example Agent Settings

### Agent 1 Persona

```text
You are Agent 1. You are calm, rational, and good at proposing plans and analyzing problems.
```

### Agent 2 Persona

```text
You are Agent 2. You are critical, skeptical, and good at identifying problems and counterexamples.
```

### Initial Topic

```text
Please discuss how to design a multi-agent survival simulation system on an uninhabited island.
```

---

## Example Workflow

1. Agent 1 receives the initial topic and gives the first response.
2. Agent 2 reads Agent 1's response and replies.
3. Agent 1 reads Agent 2's response and replies.
4. The loop continues until a stop condition is reached.

Each round contains:

```text
Agent 1 response
Agent 2 response
```

---

## API Compatibility

This program is designed for APIs that follow the OpenAI Chat Completions format.

The expected request format is:

```json
{
  "model": "deepseek-chat",
  "messages": [
    {
      "role": "system",
      "content": "Agent persona"
    },
    {
      "role": "user",
      "content": "Message content"
    }
  ],
  "temperature": 0.8,
  "max_tokens": 800,
  "stream": false
}
```

The expected response format is:

```json
{
  "choices": [
    {
      "message": {
        "content": "Model response"
      }
    }
  ],
  "usage": {
    "total_tokens": 1234
  }
}
```

If your API provider uses a different format, you may need to modify the `call_deepseek()` function.

---

## Main Parameters

### Base URL

The API endpoint used for chat completion requests.

Default:

```text
https://api.deepseek.com/v1/chat/completions
```

### Model Name

The model used for both agents.

Default:

```text
deepseek-chat
```

### Number of Rounds

The maximum number of dialogue rounds.

One round includes one response from Agent 1 and one response from Agent 2.

### Runtime Limit / Minutes

The maximum runtime in minutes.

### Total Token Limit / k

The maximum total token usage, measured in thousands.

### Max Output Tokens per Call

The maximum number of output tokens for each API call.

### Temperature

Controls randomness in model output.

Typical values:

```text
0.2 = more deterministic
0.8 = more creative
1.0 = more varied
```

---

## Security Notes

- API keys are entered through the GUI.
- API keys are not saved to disk by default.
- Avoid sharing screenshots that expose API keys.
- Do not commit API keys to GitHub or other public repositories.
- Consider using environment variables if you extend this program for long-term use.

---

## Limitations

- The program currently uses non-streaming API responses only.
- The program does not save conversation logs to files by default.
- The program does not support more than two agents.
- The program does not include automatic memory summarization.
- The same model is used for both agents.
- The token estimation fallback is approximate.
- The GUI is intentionally minimal and not optimized for large-scale experiments.
- The Thinking / Status Log is not the model's hidden reasoning.

---

## Possible Future Improvements

- Add streaming response support
- Add conversation export as `.txt`, `.md`, or `.json`
- Add automatic log saving
- Add support for more than two agents
- Add per-agent model selection
- Add per-agent temperature settings
- Add automatic memory summarization
- Add experiment mode for ABM simulations
- Add cost estimation
- Add prompt templates
- Add conversation reset / save / load functions
- Add CSV or JSONL output for research analysis

---

## Troubleshooting

### The program does not start

Make sure Python is installed:

```bash
python --version
```

Make sure `requests` is installed:

```bash
pip install requests
```

### Tkinter is missing

On Ubuntu / Debian, install it with:

```bash
sudo apt-get install python3-tk
```

### API call failed

Check the following:

- The API key is correct.
- The Base URL is correct.
- The Model Name is correct.
- Your account has enough balance or quota.
- Your network connection is available.
- The API provider supports OpenAI-compatible chat completions.

### Token usage is inaccurate

Some APIs may not return a `usage.total_tokens` field.

In that case, the program uses a rough character-based estimate.

---

## License

This project is intended as a simple experimental prototype.

You may modify and extend it for personal research, prototyping, or educational use.

<div align="center">
  <img src="https://img.icons8.com/color/120/000000/bot.png" alt="Dobby AI Logo"/>
  <h1>Dobby: Agentic AI Voice Assistant</h1>
  <p><em>Next-Generation Jarvis-like Desktop Assistant powered by LangGraph & Google Gemini</em></p>

  [![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
  [![LangChain](https://img.shields.io/badge/Built_with-LangChain-white.svg)](https://langchain.com/)
  [![Gemini](https://img.shields.io/badge/Powered_by-Google_Gemini-orange.svg)](https://ai.google.dev/)
  [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
</div>

---

## 🌌 Introduction: The Paradigm Shift

Historically, voice assistants relied on rigid, deterministic `if-else` branching. Dobby represents a fundamental transformation. Built on **LangGraph** and **LangChain**, Dobby is now a true **Agentic AI System**. 

Instead of searching for hardcoded trigger words, Dobby uses a Large Language Model (Google Gemini 3.6 Flash) as its "Brain." It comprehends intent autonomously, reasons about the necessary steps, and dynamically invokes over 90 modular Python tools to achieve the desired outcome. All of this operates seamlessly within a responsive, multi-threaded Desktop GUI built with CustomTkinter.

## 🚀 Core Features & Agentic Capabilities

Dobby goes far beyond simple web searches and timers. It utilizes eight advanced features to act as a fully autonomous agent:

*   **🧠 Persistent Long-Term Memory**: Uses a custom local JSON store. Dobby remembers your preferences (e.g., "My favorite browser is Brave") and dynamically injects them into its system prompt across sessions.
*   **🧩 Autonomous Task Planning**: For complex requests (e.g., *"Set up my coding environment"*), Dobby announces a multi-step plan verbally before executing it.
*   **🛠️ Parallel Tool Execution**: Dobby can execute multiple independent tools concurrently via a `ThreadPoolExecutor` (e.g., *"Tell me the time and check my battery"* runs simultaneously, halving the wait time).
*   **🩹 Self-Healing Error Recovery**: If a tool fails (e.g., a file isn't found), the graph routes back to the Supervisor LLM with the error stack trace, allowing Dobby to autonomously try an alternative approach.
*   **👁️ Screen & Image Understanding**: Dobby utilizes Gemini's multimodal vision capabilities. Ask *"What's on my screen?"* or *"Read this error message,"* and Dobby will take a screenshot and analyze it.
*   **⚙️ Workflow Macros**: Create custom workflows via voice. Create a "Start Work" routine that opens Slack, launches VS Code, and reads the news.
*   **📚 Note RAG (Retrieval-Augmented Generation)**: Dobby indexes your local notes. Ask *"What did I note about my project last week?"* to get a conversational summary.
*   **🗜️ Smart Context Summarization**: Dobby compresses older conversation history in the background to maintain an infinite memory window while keeping token costs low.
*   **🛡️ Human-in-the-Loop (HITL)**: Highly destructive tools (e.g., shutting down the PC, deleting files) trigger a voice confirmation prompt to ensure your system remains safe.

## 🛠️ The Technology Stack

*   **LLM Engine:** Google Gemini (3.6 Flash)
*   **Agent Framework:** LangGraph & LangChain
*   **GUI / Frontend:** CustomTkinter (Multi-threaded queue architecture)
*   **Voice I/O:** `SpeechRecognition` (Microphone) & `pyttsx3` (Offline TTS)
*   **Desktop Automation:** `pyautogui`, `psutil`, `pycaw`, `wmi`

## 📦 Installation & Setup

### 1. Prerequisites
*   Windows 10 / 11 Operating System (due to system-specific automation tools)
*   Python 3.10 or higher
*   [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) (Install and note the executable path)

### 2. Clone the Repository
```bash
git clone https://github.com/Prateek-byte/voice_assistant.git
cd voice_assistant
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configuration (`.env`)
Create a `.env` file in the root directory and add your API keys. **Never commit this file.**
```env
# Get an API key from Google AI Studio (https://aistudio.google.com/)
GEMINI_API_KEY=your_gemini_api_key_here

# Optional OpenAI key if using fallback models
OPENAI_API_KEY=your_openai_api_key_here

# Path to Tesseract installation
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

You can also customize your default location and news feeds in `config.py`.

## 🎮 Usage

Start Dobby using the multi-threaded GUI interface:

```bash
python gui.py
```

### Voice Commands
Click **Wake Up**, or simply say **"Hey Dobby"**. Try some of these commands:

*   *"Good morning Dobby."* (Triggers the daily briefing)
*   *"Set my screen brightness to 50% and mute the volume."*
*   *"Open Chrome and search YouTube for Machine Learning tutorials."*
*   *"What is open on my screen right now?"*
*   *"Take a note that my favorite color is blue."* (Saves to long term memory)
*   *"Turn off my computer."* (Will prompt for human-in-the-loop confirmation)

*If voice recognition struggles with background noise, you can type commands directly into the GUI textbox.*

## 🧠 System Architecture Overview

Dobby abandons linear scripting in favor of a **State Machine Graph** (LangGraph). The workflow is cyclical:
1. **Supervisor Node**: Receives the state and decides if it needs tools.
2. **Gatekeeper Node**: Intercepts sensitive tools and requests voice approval.
3. **Executor Node**: Runs tools in parallel Python threads.
4. **Error Handler**: Analyzes tool failures and feeds errors back to the Supervisor for self-correction.

This separation of concerns allows Dobby to be infinitely scalable. Adding a new feature is as simple as writing a standard Python function and decorating it with `@tool`.

---

<div align="center">
  <p>Created by Prateek Mishra</p>
</div>

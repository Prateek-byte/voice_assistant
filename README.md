# Dobby | Hindi and English voice assistant for Windows

We built Dobby to make everyday computer tasks easier for **native Hindi speakers**. Our goal is to let people speak to their computer in Hindi, English or a natural mix of both, often called **Hinglish**. Someone who says “Chrome खोल दो” should be able to open the browser without learning a fixed English command.

## How one word changes a command

Imagine someone adjusting their screen during a video call.

> स्क्रीन की brightness पचास प्रतिशत कर दो, पर आवाज़ मत बदलना।
>
> Set the screen brightness to 50%, but don’t change the volume.

A correct response would change only the brightness. The word **मत** tells Dobby to leave the volume alone. A transcript that drops it could lead the assistant to change two settings when the speaker asked it to change just one.

A natural Hindi reply after a successful adjustment would be **“स्क्रीन की ब्राइटनेस 50% कर दी है। आवाज़ वैसी ही है।”** It confirms both parts of the request.

## What works today

Dobby accepts microphone input and typed commands. Its translation tool can translate text into Hindi, and the desktop interface displays replies as text and reads them aloud.

**Hindi and Hinglish voice interaction is in development.** The microphone currently uses the speech recognizer’s default language setting. Pronunciation depends on the installed system voice. To evaluate a Hindi command independently of microphone recognition, paste it into the text box and select **Send**.

## Language review examples

These are sample review cases for evaluating the assistant. The expected behavior describes what to check during a test.

| Review focus | Example | What to check |
| --- | --- | --- |
| Transcript accuracy | “आवाज़ मत बदलना।” | Preserve **मत**. The volume should stay unchanged. |
| Code-switching | “VS Code खोलो और battery level बताओ।” | Keep both English terms in the transcript. The request contains two tasks, opening VS Code and reporting the battery level. |
| Numbers and units | “ब्राइटनेस पंद्रह प्रतिशत कर दो।” | **पंद्रह** means 15. Confusing it with **पचास** would set the screen to 50%. |
| Grammar and tone | “क्या आप फ़ाइल सेव करना चाहते हो?” | Preserve the speaker’s words in a transcript. For a polite assistant prompt, “क्या मैं फ़ाइल सेव कर दूँ?” is shorter and avoids assuming the user’s gender. |
| Unclear speech | “ब्राइटनेस [unclear] प्रतिशत कर दो।” | If noise masks the number, ask “ब्राइटनेस कितने प्रतिशत कर दूँ?” before changing the setting. |

[Listen to six annotated language review samples](https://portfolio-k02p.onrender.com/#samples) from my portfolio. These practice clips use synthetic voices and include a [Hindi transcript correction](https://portfolio-k02p.onrender.com/#negation) and a [Hinglish conversation](https://portfolio-k02p.onrender.com/#switch).

## How Dobby processes a request

1. **Capture speech or text.** [`common.py`](common.py) calibrates the microphone for ambient noise and transcribes speech with SpeechRecognition. [`gui.py`](gui.py) also accepts typed commands.
2. **Prepare the transcript.** The interface shows the recognized text before applying [custom word mappings](config.py). For example, Dobby converts “v s code” to “vscode” internally so it can match the application name.
3. **Choose an action.** [`agents/graph.py`](agents/graph.py) uses Gemini, LangChain and LangGraph to decide whether to answer directly or call a [Python tool](agents/tools.py). The graph can run independent tasks in parallel, request approval for sensitive actions and handle tool errors.
4. **Respond.** The interface displays the response. Dobby uses `pyttsx3` for speech playback and [Gemini for translation](creation.py).

Other desktop features include screen and image analysis, note search, saved preferences, reusable workflows, conversation summaries and a daily briefing.

## Installation and setup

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

## Using Dobby

Start the CustomTkinter desktop interface.

```bash
python gui.py
```

Select **Wake Up / Sleep** or say **“Hey Dobby”** to start a voice interaction. You can also type a request and select **Send**.

- “Translate ‘The meeting starts at three’ into Hindi.”
- “Tell me the time and check my battery.”
- “Open Chrome and search YouTube for machine learning tutorials.”
- “What’s on my screen right now?”
- “Good morning, Dobby.”

For a side-by-side language check, try typing **“बैटरी कितनी बची है?”** and **“How much battery is left?”** Both requests should lead to the same battery check. Compare the action Dobby selects and the phrasing of each reply.

---

Created by [Prateek Mishra](https://github.com/Prateek-byte)

# AI Bio Lab

## Run the project

Open PowerShell in this project folder and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Then open the local URL printed by Streamlit (usually `http://localhost:8501`).

## AI features

The dashboard, chapter explorer, student profiles, quiz scoring, and performance history work locally. Quizzes also have an offline Biology question bank. When Ollama is unavailable, the tutor and Ask AI pages use saved offline notes for supported concepts and explain how to enable the full AI response.

For generated explanations, answers, and topic-specific quizzes, install and start [Ollama](https://ollama.com), then run:

```powershell
ollama pull llama3.2:3b
ollama serve
```

Keep Ollama running in a separate terminal while using AI Bio Lab.

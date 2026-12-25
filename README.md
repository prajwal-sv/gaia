---
title: GAIA Agentic RAG Free
emoji: 🔎
colorFrom: blue
colorTo: green
sdk: static
app_file: index.html
---

# GAIA Agentic RAG

This is a student project for the Hugging Face Agents Course. The agent runs on the student's computer using Ollama. This free Static Space hosts the source code and this project page. The Space does not execute Python.

## Publish

Create a public Hugging Face Space with **Static HTML** as the SDK. Upload the files in this folder to the root of the Space, including `README.md` and `index.html`. Keep the Space public. Do not upload generated answers, secrets or virtual environments.

## Run locally

Install Python 3.10+ and start Ollama. Check your model with `ollama list`. In a terminal in this folder, run

```bash
python -m pip install -r requirements.txt
export OLLAMA_MODEL="llama3.2:1b"
python main.py --all --output answers.json
```

Use the exact model name from `ollama list`. The first full run can take time. Failed tasks are marked `Unknown` for review. Web search and the course API need internet access. Optional audio support uses `python -m pip install -r requirements-audio.txt`. Image reading needs a separate installed vision model and `VISION_MODEL` set to its name.

Review `answers.json` and correct any unsupported answers before submitting. The 1B model can invent facts. Re-running the command replaces the output file.

To display questions beside answers and flag likely formatting issues, run `python review_answers.py --answers answers.json`. The report cannot determine correctness. The agent now requests a structured final answer when you run it again. Existing answers are unchanged.

## Submit

After publishing the source and reviewing the answers, run

```bash
python submit_local.py --answers answers.json
```

Enter your own Hugging Face username and public Space name. The script checks the public repository and asks for confirmation before sending the answers and code link to the course API. It does not log in or request a token. Publish the same code you used to run the agent.

The course says a score above 30% makes you eligible to claim the certificate. Scoring and eligibility are controlled by Hugging Face. This project has no guaranteed score. Visit the [official certificate page](https://huggingface.co/spaces/agents-course/Unit4-Final-Certificate) after a qualifying submission.

## Files

`agent.py` chooses tools, `tools.py` implements retrieval and arithmetic, `llm.py` calls Ollama, `file_tools.py` reads attachments, and `gaia_api.py` communicates with the course API. `main.py` runs the agent locally and `submit_local.py` handles reviewed submissions.

Run offline tests with `python -m unittest test_project.py test_submit.py`.

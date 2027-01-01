# Data Analytics and AI Bootcamp

Flask complaint-box demo using SQLite and a local Ollama model to draft customer support responses.

## Complaint Box

The `Complaint_Box/` application receives complaints, stores them with SQLite, and drafts a response using Ollama (`qwen2.5:3b`). It displays saved complaints and generated drafts on a local page; it does not send emails.

```sh
cd Complaint_Box
python -m pip install -r requirements.txt
ollama pull qwen2.5:3b
python app.py
```

Keep the Ollama service running, then open `http://127.0.0.1:5000`. This is a local learning demo without access control. Do not submit real names, contact details, or confidential complaints. AI drafts require review.

## Author

[Indira Keerthana](https://github.com/IndiraKeerthana)

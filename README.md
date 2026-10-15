# Local Humanizer

A local text rewriting application built with FastAPI and Ollama.

## Features

- Paste text into the browser interface
- Upload .txt and .docx files
- Choose an Ollama model and writing style
- Split long text into safe chunks for local processing
- Rewrite each chunk with a local model
- Validate generated output and merge chunks in order
- Download rewritten output as .txt or .docx
- View app health and model availability from the backend

## Local setup

1. Create and activate a virtual environment:

    ```bash
    cd /home/Aruuu/local-humanizer
    python3 -m venv .venv
    source .venv/bin/activate
    ```

2. Install dependencies:

    ```bash
    pip install -r requirements.txt
    ```

3. Ensure Ollama is running locally:

    ```bash
    ollama serve
    ```

4. Start the app:
    ```bash
    python run.py
    ```

The app will be available at:

- http://127.0.0.1:8000
- Health check: http://127.0.0.1:8000/api/health

## Configuration

The default configuration is stored in `.env`:

```env
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=mistral:latest
MAX_CHUNK_WORDS=700
CHUNK_OVERLAP=50
REQUEST_TIMEOUT=300
MAX_UPLOAD_SIZE_MB=10
OUTPUT_DIRECTORY=./output
```

## API

- `GET /api/health`
- `GET /api/models`
- `POST /api/humanize`
- `POST /api/humanize/file`
- `POST /api/export/txt`
- `POST /api/export/docx`

## Notes

- The app uses local Ollama models only.
- No cloud AI API keys are required.
- Uploaded files are restricted to `.txt` and `.docx`.
- Output is generated locally and stored inside the project output directory.

# FinSight | Financial report research desk

Search annual reports, inspect the PDF page behind a result and check growth or margin figures. The default workflow runs locally without an API key. Optional Ollama models add semantic retrieval and cited draft answers.

**Python 3.12 · FastAPI · SQLite · NumPy · PyMuPDF · vanilla JavaScript**

## Gemini cloud answers

Run start.bat on Windows or run.py after installing dependencies. Paste a [Google AI Studio key](https://aistudio.google.com/apikey) into the hidden terminal prompt, or press Enter to skip. The launcher keeps the key in process memory. Never put it in source files, screenshots or GitHub. For Docker, pass an existing environment variable with -e GEMINI_API_KEY before the image name.

Load the fictional demo first. Keep BM25 selected, choose **Gemini · cloud**, then click **Search reports**. The demo button resets generation to offline. Only cloud generation sends Google your question and up to five matching passages including filenames and page numbers. Use public or fictional data. Check your quota and billing before use. GEMINI_MODEL defaults to gemini-3.1-flash-lite. Dense and hybrid retrieval still require Ollama. Cloud tests use mocked responses.

## Run on Windows

Extract the entire ZIP first. Use your installed Python (tested on 3.12). Double-click **start.bat** in the folder containing this README. The first install needs internet. Once Uvicorn starts, open [the research desk](http://127.0.0.1:8000). Close with Ctrl+C.

Manual PowerShell setup:

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
~~~

On macOS or Linux:

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
~~~

Docker alternative for offline retrieval after image build:

~~~bash
docker build -t finsight .
docker run --rm -p 127.0.0.1:8000:8000 -v finsight-data:/home/analyst finsight
~~~

## Try a 60-second research task

1. Click **Load fictional demo**. Two tiny reports load and a search runs automatically.
2. Read Cedar page 2. Freight costs and warehouse rent drove the decline from 20% to 18%, a decrease of two percentage points.
3. Search for **revenue**. Compare Cedar and Lumen page 1. Check that periods and units agree.
4. In CAGR, enter 800, 1058 and 2 elapsed years for Cedar. Expect 15%. Lumen grew from 500 to 605 over the same two years, or 10% annualised.
5. Upload a trusted text PDF and select its filename to narrow results. Page numbers count from the first PDF page, including covers.

The calculator uses manually supplied values. Total growth is end/start − 1, CAGR is (end/start)^(1/years) − 1, and operating margin is operating profit/revenue. Results display as percentages. Verify inputs against the original tables.

## How it works

- **app/engine.py** extracts text into 210-word passages with 40-word overlap inside each page. Custom BM25 uses k1=1.5 and b=0.75. Index statistics are rebuilt per search for the selected collection.
- **app/main.py** stores extracted passages in SQLite. Dense retrieval uses NumPy cosine similarity. Hybrid retrieval adds reciprocal ranks, 1/(60+rank), across positive-scoring hits from both methods. The top five passages go to the UI.
- **app/index.html** renders report controls, excerpts, source filenames, PDF pages and calculator. The optional generator receives the top excerpts. A citation check requires at least one numeric reference and rejects out-of-range numeric IDs. It cannot establish whether evidence supports a claim.
- **[Interactive API](http://127.0.0.1:8000/docs)** documents report ingestion, deletion, search and calculations.

## Optional local AI

Install and run Ollama on the same machine as the Python server. Download only the models needed:

~~~bash
ollama pull nomic-embed-text
ollama pull qwen2.5:3b
~~~

Choose Dense or Hybrid for embeddings. Enable **Draft answer with Ollama** for generation with any retrieval mode. First searches can take time. The embedding cache holds 128 batches in memory. For large reports use BM25 first. No background downloads run inside FinSight.

Environment overrides read at server startup:

| Variable | Default |
|---|---|
| OLLAMA_URL | http://127.0.0.1:11434 |
| EMBED_MODEL | nomic-embed-text |
| CHAT_MODEL | qwen2.5:3b |
| FINSIGHT_DB | reports.db |

In Docker, loopback points inside the container. Use the native Python setup for local AI or configure a reachable trusted Ollama endpoint. Changing the endpoint may send report text outside your machine.

## Reproduce the evaluation

Run inside the project environment. On Windows replace python with .venv\Scripts\python.exe if needed.

~~~bash
python -m unittest discover -s tests -v
python benchmark.py
python benchmark.py --mode dense
python benchmark.py --mode hybrid
~~~

The last two commands require Ollama embeddings. The bundled CSV contains one expected page per question. Recall@5 is the fraction where that page appears in five passages. MRR@5 averages the reciprocal rank of its first occurrence, scoring misses as zero. P95 includes query processing and retrieval, including cold model calls where applicable, and excludes PDF ingestion and generation.

| Method | Fictional questions | Recall@5 | MRR@5 |
|---|---:|---:|---:|
| BM25 | 8 | 0.875 | 0.875 |

Seven queries placed the expected page first. The Maharashtra question missed because the source names Pune and uses different wording. These are smoke tests on eight pages. They provide no estimate of real annual report accuracy. No live model results are claimed.

For a stronger experiment, place PDFs and queries.csv in private/ using the example columns question,name,page. Run python benchmark.py --folder private --mode bm25 and repeat for each mode. Label expected pages before tuning, include paraphrases and hold out companies. Evaluate numerical answers and citation support separately.

## Scope and privacy

Single-user local MVP. Keep bound to loopback. No authentication or tenant isolation. Use trusted PDFs up to 25 MB and 600 pages each. Scanned pages without text are skipped. Complex tables can lose column alignment. Original uploads are not retained by the app. Extracted text remains in an unencrypted SQLite file across restarts. Remove reports in the UI to delete rows. Use public data for demos.

Next experiments include OCR, structured table extraction, cross-encoder reranking, persistent vector indexes and testing on real filings. Generated drafts may be wrong. Verify claims before use.

## Publish to GitHub

Create an empty repository named FinSight and run these commands from the extracted folder. Replace YOUR_USERNAME first. Review staged files and keep private data out of Git.

~~~bash
git init
git add .
git status
git commit -m "Build FinSight financial report search MVP"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/FinSight.git
git push -u origin main
~~~

The included GitHub Actions workflow runs tests and the offline benchmark on pushes and pull requests.

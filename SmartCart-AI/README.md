# SmartCart AI

SmartCart AI is a responsive demo storefront backed by a local JSON product catalog and a catalog-grounded Gemini shopping assistant. It includes search, categories, price filters, product details, browser-persisted cart and wishlist, and a chat interface. It does not process payments or place orders.

## Features

- Twenty sample products loaded from `data/products.json`.
- Product list, product details, categories, and search/filter API endpoints.
- Browser-based cart quantities, subtotal, and wishlist stored in local storage.
- Gemini assistant using the official `google-genai` Python SDK.
- Relevant products are retrieved server-side before model invocation; empty matches do not trigger an AI request.
- Pydantic request and response validation, product ID validation, verified catalog data in recommendations, configurable output/input/history limits, and per-IP rate limiting.
- Responsive vanilla HTML, CSS, and JavaScript interface.

## Technology and architecture

- Python 3.11+, FastAPI, Pydantic, Uvicorn, `google-genai`, and `python-dotenv`.
- `backend/routes/` defines HTTP endpoints; `backend/services/` reads the JSON catalog and applies in-memory rate limits.
- `backend/ai/` builds bounded catalog context, defines system instructions, and calls Gemini. Model recommendation IDs are validated against retrieved catalog products. The frontend receives names and prices from the original catalog records, not model-generated product attributes.
- `frontend/` contains static pages and scripts; the FastAPI app serves them directly.
- `data/products.json` is the only product source. No database is required.

Prompts and validation reduce the risk of unsupported answers but cannot guarantee that a language model will never hallucinate. Treat AI text as advisory and use the returned catalog product records as the source of truth.

## Setup (Windows PowerShell)

From the `SmartCart-AI` folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `GEMINI_API_KEY` to a valid Google AI Studio API key. Never commit `.env`; it is ignored by Git. The application validates required AI settings at startup, and does not log credentials.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | required | Server-side Gemini credential |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Configurable Gemini model name |
| `MAX_OUTPUT_TOKENS` | `500` | Gemini output token ceiling |
| `MAX_INPUT_CHARS` | `6000` | Upper bound for message and bounded catalog/history context |
| `MAX_REQUESTS_PER_MINUTE` | `10` | Chat requests per client IP per minute |
| `MAX_CHAT_HISTORY` | `5` | Recent turns sent to the model |
| `AI_TEMPERATURE` | `0.2` | Generation temperature (0–2) |

The rate limiter is an in-memory sliding window suitable for a single-process local deployment. Multi-worker or production deployments must use a shared rate-limit store such as Redis. The sample catalog and browser local-storage cart are for demonstration, not production commerce.

## Run

With the virtual environment activated and `.env` configured:

```powershell
python -m uvicorn backend.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The product listing is at `/products.html`, the cart at `/cart.html`, and interactive API docs at `/docs`.

## API

- `GET /api/products` — list products; optional `q`, `category`, `min_price`, and `max_price` filters.
- `GET /api/products/{product_id}` — product details; 404 when missing.
- `GET /api/categories` — distinct product categories.
- `GET /api/search?q=...` — catalog text search.
- `POST /api/chat` — grounded shopping assistant.
- `GET /api/health` — service health.

Chat request example:

```json
{
  "message": "Suggest a laptop under 50000",
  "history": []
}
```

The response contains `success`, `reply`, and `recommended_products` (catalog-verified `product_id`, `name`, and `price`). Invalid requests return 400, rate-limited requests return 429, missing/unavailable Gemini service returns 503, and unknown products return 404. Backend errors are logged without API credentials; internal tracebacks are not returned by the API.

## AI safety and limitations

1. The server searches the local catalog and passes only matching, character-bounded records to Gemini; frontend-submitted product data is never used as catalog context.
2. The model receives strict shopping-only system instructions and must return a Pydantic-validated JSON structure.
3. Recommendation IDs must belong to the retrieved catalog; recommendations for out-of-stock items are rejected. Displayed prices and names are mapped back to the original JSON records.
4. Empty product matches return a verified-information fallback without calling Gemini. Unsupported fields should be reported as unavailable.
5. Message length, total supplied context, conversation history, generated tokens, and per-IP request rate are bounded.
6. Prompting and structural checks reduce but do not eliminate free-text factual hallucinations; the chatbot displays a reminder to verify catalog details.

## Tests

Tests use FastAPI's test client and monkeypatch AI calls; they do not use API credits:

```powershell
python -m pytest
```

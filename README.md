# 🛒 SmartCart AI – AI-Powered E-Commerce Website

SmartCart AI is an intelligent e-commerce web application that integrates Google's Gemini 3.1 Flash-Lite model to provide AI-powered shopping assistance.

The project combines a simple online shopping experience with a controlled AI assistant that helps users discover, compare and understand products using a local product catalog.

## 🚀 Technology Stack

**Frontend**
- HTML5
- CSS3
- JavaScript

**Backend**
- Python
- FastAPI
- Pydantic

**AI Integration**
- Google Gemini 3.1 Flash-Lite
- Google Gen AI SDK

**Data Storage**
- JSON-based dummy product catalog

## ✨ Features

### E-Commerce
- Product listing
- Product search
- Category filtering
- Product details
- Shopping cart
- Wishlist

### AI Shopping Assistant
- AI-powered product recommendations
- Product comparisons
- Budget-based suggestions
- Product specification explanations
- Catalog-grounded answers

### AI Safety and Security
- Strict system instructions
- Product-data grounding
- Input and output token limits
- API request rate limiting
- Environment-based API credentials
- Error handling and response validation

## 🧠 AI Model

**Model:** Gemini 3.1 Flash-Lite

The AI assistant uses product information retrieved from the local JSON catalog. It must not invent product prices, specifications, stock availability or other unsupported details.

## 📁 Project Structure

```text
SmartCart-AI/
├── backend/
├── frontend/
├── data/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/khotnidhi9-hash/SmartCart-AI.git
cd SmartCart-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file using `.env.example`.

Add your Gemini API credentials and configuration.

Never upload your actual `.env` file or API key to GitHub.

### 6. Run the backend

```bash
uvicorn backend.main:app --reload
```

### 7. Open API documentation

```text
http://127.0.0.1:8000/docs
```

## 🔐 Security

- API credentials are stored in environment variables.
- Gemini requests are handled by the backend.
- User inputs are validated.
- AI responses are checked against available product data.
- Request and token limits help control API usage.

## 🎯 Project Objective

To develop a practical AI-integrated e-commerce application demonstrating full-stack development, API integration, prompt engineering, AI safety and controlled LLM usage.

## 👩‍💻 Developer

**Supriya Patil**

GitHub: [@khotnidhi9-hash](https://github.com/khotnidhi9-hash)

---

*This project is developed for learning and demonstrating AI-powered full-stack application development.*

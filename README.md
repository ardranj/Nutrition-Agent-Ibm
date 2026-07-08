# NutriBot — AI-Powered Nutrition Agent

> A full-stack web app powered by **IBM Watsonx.ai (Granite)** and **Flask** that delivers personalised nutrition coaching, Indian meal planning, calorie analysis, BMI calculation, and family diet recommendations — all through a beautiful chat and dashboard UI.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Chat** | Conversational nutrition coach (Granite LLM via Watsonx.ai) |
| 📊 **Nutrition Dashboard** | BMR/TDEE calculator, macro breakdown, Indian food guide |
| 🍱 **Meal Planner** | 7-day personalised Indian meal plans (veg, non-veg, jain, vegan) |
| 🔥 **Calorie Analyser** | Natural-language meal nutrition analysis |
| ⚖️ **BMI Calculator** | BMI + AI-generated personalised advice |
| 👨‍👩‍👧‍👦 **Family Profiles** | Multi-member profiles with combined family nutrition plans |
| 🌙 **Dark Mode** | System-aware toggle with localStorage persistence |
| 📱 **Mobile Responsive** | Fully responsive Bootstrap 5 design |

---

## 🏗️ Project Structure

```
Nutrition Agent/
├── app.py               ← Flask backend (all API routes)
├── agent_config.py      ← AGENT INSTRUCTIONS (customize here!)
├── requirements.txt     ← Python dependencies
├── .env.example         ← Environment variable template
├── .env                 ← Your secrets (never commit this!)
├── .gitignore
├── wsgi.py              ← Production WSGI entry point
├── Procfile             ← Heroku / Railway deployment
└── templates/
    └── index.html       ← Complete single-page frontend
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10 or newer
- An **IBM Cloud account** (free tier works)
- An **IBM Watsonx.ai** project

### 2. Clone / Download the project
```bash
cd "Nutrition Agent"
```

### 3. Create a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure environment variables
```bash
# Copy the example file
copy .env.example .env        # Windows
cp .env.example .env          # macOS/Linux

# Edit .env with your credentials:
# IBM_API_KEY=...
# WATSONX_PROJECT_ID=...
# WATSONX_URL=https://us-south.ml.cloud.ibm.com
# FLASK_SECRET_KEY=your-very-long-random-secret
```

### 6. Run the development server
```bash
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🔑 Getting IBM Credentials

### IBM Cloud API Key
1. Go to [cloud.ibm.com](https://cloud.ibm.com)
2. Click your avatar → **Manage** → **Access (IAM)**
3. Left menu → **API keys** → **Create an IBM Cloud API key**
4. Copy and save the key → paste into `.env` as `IBM_API_KEY`

### Watsonx.ai Project ID
1. Go to [dataplatform.cloud.ibm.com](https://dataplatform.cloud.ibm.com)
2. Open or create a project
3. Click **Manage** tab → **General** → copy **Project ID**
4. Paste into `.env` as `WATSONX_PROJECT_ID`

### Region URL
| Region | URL |
|---|---|
| Dallas (default) | `https://us-south.ml.cloud.ibm.com` |
| Frankfurt | `https://eu-de.ml.cloud.ibm.com` |
| Tokyo | `https://jp-tok.ml.cloud.ibm.com` |
| London | `https://eu-gb.ml.cloud.ibm.com` |

---

## 🧠 Customizing the Agent (`agent_config.py`)

All AI behavior is controlled by clearly labeled sections in `agent_config.py`:

```python
# Section 1: AGENT IDENTITY & PERSONA
AGENT_NAME    = "NutriBot"
AGENT_PERSONA = "..."          # Change the agent's personality

# Section 2: TONE & COMMUNICATION STYLE
AGENT_TONE = "..."             # Formal/casual, languages, etc.

# Section 3: CORE EXPERTISE
AGENT_EXPERTISE = "..."        # Add/remove specializations

# Section 4: INDIAN FOOD KNOWLEDGE BASE
INDIAN_FOOD_KNOWLEDGE = "..."  # Adjust regional preferences

# Section 5: SAFETY RULES
AGENT_SAFETY_RULES = "..."     # Never remove safety rules!

# Section 6: RESPONSE FORMAT
RESPONSE_FORMAT = "..."        # Control output structure

# Section 7: FAMILY PROFILE HANDLING
FAMILY_PROFILE_INSTRUCTIONS = "..."

# Section 8: CULTURAL SENSITIVITY
CULTURAL_SENSITIVITY = "..."

# Section 9: CONVERSATION FLOW
CONVERSATION_FLOW = "..."
```

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serve the web UI |
| `POST` | `/api/chat` | Chat with the nutrition AI |
| `POST` | `/api/meal-plan` | Generate a 7-day meal plan |
| `POST` | `/api/calorie-analysis` | Analyse meal nutrition |
| `POST` | `/api/bmi` | Calculate BMI + AI advice |
| `GET` | `/api/family-profiles` | Get saved family profiles |
| `POST` | `/api/family-profiles` | Save family profiles |
| `POST` | `/api/family-nutrition-plan` | Generate family plan |
| `POST` | `/api/clear-chat` | Clear conversation history |
| `GET` | `/api/health` | Health check |

---

## 🚢 Production Deployment

### Option A: Gunicorn (Linux VPS / Ubuntu)
```bash
gunicorn wsgi:app --bind 0.0.0.0:8000 --workers 2 --timeout 120
```

### Option B: Heroku / Railway
```bash
# A Procfile is already included:
web: gunicorn wsgi:app --bind 0.0.0.0:$PORT --timeout 120
```

Set these environment variables in the platform dashboard:
- `IBM_API_KEY`
- `WATSONX_PROJECT_ID`
- `WATSONX_URL`
- `FLASK_SECRET_KEY`

### Option C: Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "wsgi:app", "--bind", "0.0.0.0:5000", "--timeout", "120"]
```

```bash
docker build -t nutribot .
docker run -p 5000:5000 --env-file .env nutribot
```

### Option D: IBM Code Engine
```bash
ibmcloud ce app create --name nutribot \
  --image icr.io/yourns/nutribot:latest \
  --env-from-secret nutribot-secrets \
  --port 5000
```

---

## 🔒 Security Notes

- **Never commit `.env`** — it contains your API key
- The `.gitignore` already excludes `.env`
- Rotate your IBM API key periodically
- Set a strong `FLASK_SECRET_KEY` in production
- Use HTTPS in production (nginx reverse proxy or platform TLS)

---

## 🛠️ Troubleshooting

| Error | Solution |
|---|---|
| `IBM_API_KEY must be set` | Check `.env` file is present and loaded |
| `401 Unauthorized` | Verify your IBM API key is correct and not expired |
| `Model not found` | Check the model ID; try `ibm/granite-3-8b-instruct` |
| `Project not found` | Verify `WATSONX_PROJECT_ID` matches your project |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` in your venv |

---

## 📦 Changing the Granite Model

In `app.py`, in the `get_watsonx_model()` function, change:

```python
model_id="ibm/granite-13b-instruct-v2",  # Current
# Other options:
# model_id="ibm/granite-3-8b-instruct"   # Faster, lighter
# model_id="ibm/granite-20b-multilingual" # Multilingual support
```

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

*Built with ❤️ using IBM Watsonx.ai, Flask, and Bootstrap 5*

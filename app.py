"""
NutriBot — AI-Powered Nutrition Agent
Flask backend with IBM Watsonx.ai (Granite) integration
"""

import os
import json
import traceback
from datetime import datetime
from flask import (
    Flask, render_template, request, jsonify,
    session, send_from_directory
)
from dotenv import load_dotenv
from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

from agent_config import build_system_prompt, AGENT_NAME, AGENT_TAGLINE

# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False

# ---------------------------------------------------------------------------
# IBM Watsonx.ai Client Setup
# ---------------------------------------------------------------------------
def get_watsonx_model():
    """Initialise and return a Watsonx ModelInference instance."""
    api_key    = os.getenv("IBM_API_KEY")
    project_id = os.getenv("WATSONX_PROJECT_ID")
    url        = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

    if not api_key or not project_id:
        raise ValueError(
            "IBM_API_KEY and WATSONX_PROJECT_ID must be set in .env"
        )

    credentials = Credentials(url=url, api_key=api_key)
    client = APIClient(credentials=credentials)

    model = ModelInference(
        model_id="ibm/granite-4-h-small",
        api_client=client,
        project_id=project_id,
        params={
            GenParams.MAX_NEW_TOKENS: 1200,
            GenParams.MIN_NEW_TOKENS: 30,
            GenParams.TEMPERATURE:    0.7,
            GenParams.TOP_P:          0.9,
            GenParams.TOP_K:          50,
            GenParams.REPETITION_PENALTY: 1.1,
        },
    )
    return model


# ---------------------------------------------------------------------------
# Helper — build a full prompt from history + system instructions
# ---------------------------------------------------------------------------
def build_prompt(user_message: str, history: list, family_profiles: list) -> str:
    system_prompt = build_system_prompt(family_profiles)

    prompt = f"[SYSTEM]\n{system_prompt}\n\n"

    # Include up to last 6 exchanges for context window efficiency
    for turn in history[-6:]:
        role = turn.get("role", "user")
        content = turn.get("content", "")
        if role == "user":
            prompt += f"[USER]\n{content}\n\n"
        else:
            prompt += f"[ASSISTANT]\n{content}\n\n"

    prompt += f"[USER]\n{user_message}\n\n[ASSISTANT]\n"
    return prompt


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    if "conversation" not in session:
        session["conversation"] = []
    if "family_profiles" not in session:
        session["family_profiles"] = []
    return render_template("index.html", agent_name=AGENT_NAME, tagline=AGENT_TAGLINE)


@app.route("/api/chat", methods=["POST"])
def chat():
    """Main chat endpoint — sends user message to Watsonx Granite and returns reply."""
    try:
        data            = request.get_json(force=True)
        user_message    = data.get("message", "").strip()
        family_profiles = session.get("family_profiles", [])

        if not user_message:
            return jsonify({"error": "Empty message"}), 400

        # Retrieve or init conversation history
        history = session.get("conversation", [])

        # Build prompt
        prompt = build_prompt(user_message, history, family_profiles)

        # Call Watsonx
        model    = get_watsonx_model()
        response = model.generate_text(prompt=prompt)

        assistant_reply = response.strip() if isinstance(response, str) else str(response)

        # Persist conversation in session
        history.append({"role": "user",      "content": user_message})
        history.append({"role": "assistant", "content": assistant_reply})
        # Keep session size manageable
        session["conversation"] = history[-40:]
        session.modified = True

        return jsonify({
            "reply":     assistant_reply,
            "timestamp": datetime.now().strftime("%I:%M %p"),
        })

    except ValueError as ve:
        return jsonify({"error": str(ve)}), 503
    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": f"AI service error: {str(exc)}"}), 500


@app.route("/api/meal-plan", methods=["POST"])
def meal_plan():
    """Generate a structured 7-day meal plan."""
    try:
        data = request.get_json(force=True)
        age          = data.get("age", 30)
        gender       = data.get("gender", "female")
        weight       = data.get("weight", 60)
        height       = data.get("height", 160)
        goal         = data.get("goal", "maintain weight")
        diet_type    = data.get("diet_type", "vegetarian")
        conditions   = data.get("conditions", "none")
        cuisine_pref = data.get("cuisine_pref", "North Indian")

        prompt = f"""
[SYSTEM]
{build_system_prompt()}

[USER]
Generate a detailed, practical 7-day Indian meal plan for:
- Age: {age} | Gender: {gender} | Weight: {weight} kg | Height: {height} cm
- Goal: {goal}
- Diet Type: {diet_type}
- Health Conditions: {conditions}
- Cuisine Preference: {cuisine_pref}

For each day provide:
Breakfast, Mid-Morning Snack, Lunch, Evening Snack, Dinner
Include approximate calories per meal and daily total.
Use household measures (katori, cup, tbsp).
Add a weekly grocery list at the end.

[ASSISTANT]
"""
        model  = get_watsonx_model()
        result = model.generate_text(prompt=prompt)
        return jsonify({"meal_plan": result.strip() if isinstance(result, str) else str(result)})

    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": str(exc)}), 500


@app.route("/api/calorie-analysis", methods=["POST"])
def calorie_analysis():
    """Analyse calories and macros for a described meal."""
    try:
        data      = request.get_json(force=True)
        meal_desc = data.get("meal", "")
        if not meal_desc:
            return jsonify({"error": "Meal description required"}), 400

        prompt = f"""
[SYSTEM]
{build_system_prompt()}

[USER]
Perform a detailed nutritional analysis for this meal:
"{meal_desc}"

Provide:
1. Total calories
2. Macronutrients: Protein (g), Carbohydrates (g), Fat (g), Fiber (g)
3. Key micronutrients present
4. Health score (1-10) with reasoning
5. 3 suggestions to make it healthier

[ASSISTANT]
"""
        model  = get_watsonx_model()
        result = model.generate_text(prompt=prompt)
        return jsonify({"analysis": result.strip() if isinstance(result, str) else str(result)})

    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": str(exc)}), 500


@app.route("/api/bmi", methods=["POST"])
def calculate_bmi():
    """Calculate BMI and return AI-generated personalised advice."""
    try:
        data   = request.get_json(force=True)
        weight = float(data.get("weight", 0))
        height = float(data.get("height", 0))
        age    = int(data.get("age", 25))
        gender = data.get("gender", "female")

        if weight <= 0 or height <= 0:
            return jsonify({"error": "Valid weight and height required"}), 400

        height_m = height / 100
        bmi      = round(weight / (height_m ** 2), 1)

        if bmi < 18.5:
            category = "Underweight"
            color    = "#3b82f6"
        elif bmi < 25:
            category = "Normal Weight"
            color    = "#22c55e"
        elif bmi < 30:
            category = "Overweight"
            color    = "#f59e0b"
        else:
            category = "Obese"
            color    = "#ef4444"

        # AI advice
        prompt = f"""
[SYSTEM]
{build_system_prompt()}

[USER]
A {age}-year-old {gender} has a BMI of {bmi} ({category}).
Weight: {weight} kg, Height: {height} cm.

Give:
1. A brief, empathetic interpretation of their BMI
2. Realistic target weight range for their height
3. Top 4 Indian diet tips specific to their situation
4. Recommended daily calorie range
5. A motivating closing message

Keep it warm, non-judgmental, and practical.

[ASSISTANT]
"""
        model  = get_watsonx_model()
        advice = model.generate_text(prompt=prompt)

        return jsonify({
            "bmi":      bmi,
            "category": category,
            "color":    color,
            "advice":   advice.strip() if isinstance(advice, str) else str(advice),
        })

    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": str(exc)}), 500


@app.route("/api/family-profiles", methods=["GET"])
def get_family_profiles():
    return jsonify({"profiles": session.get("family_profiles", [])})


@app.route("/api/family-profiles", methods=["POST"])
def save_family_profiles():
    try:
        data     = request.get_json(force=True)
        profiles = data.get("profiles", [])
        session["family_profiles"] = profiles
        session.modified = True
        return jsonify({"message": "Profiles saved", "count": len(profiles)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/family-nutrition-plan", methods=["POST"])
def family_nutrition_plan():
    """Generate a combined family nutrition plan using saved profiles."""
    try:
        profiles = session.get("family_profiles", [])
        if not profiles:
            return jsonify({"error": "No family profiles saved"}), 400

        profiles_text = "\n".join(
            f"- {p.get('name')}: {p.get('age')}y {p.get('gender')}, "
            f"{p.get('weight')}kg/{p.get('height')}cm, "
            f"Goal: {p.get('goal')}, Diet: {p.get('diet_type')}, "
            f"Conditions: {p.get('conditions', 'None')}"
            for p in profiles
        )

        prompt = f"""
[SYSTEM]
{build_system_prompt(profiles)}

[USER]
Create a comprehensive family nutrition plan for the following family members:
{profiles_text}

For each member provide:
1. Daily calorie target
2. Key nutritional focus areas
3. Recommended foods to include
4. Foods to limit or avoid
5. A sample day's meal plan

Then provide:
- 5 meals the whole family can enjoy together (with modification tips for individual needs)
- Weekly shopping list
- Batch cooking tips for busy Indian families

[ASSISTANT]
"""
        model  = get_watsonx_model()
        result = model.generate_text(prompt=prompt)
        return jsonify({"plan": result.strip() if isinstance(result, str) else str(result)})

    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": str(exc)}), 500


@app.route("/api/clear-chat", methods=["POST"])
def clear_chat():
    session["conversation"] = []
    session.modified = True
    return jsonify({"message": "Conversation cleared"})


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status":  "ok",
        "agent":   AGENT_NAME,
        "tagline": AGENT_TAGLINE,
        "time":    datetime.now().isoformat(),
    })


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV", "development") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)

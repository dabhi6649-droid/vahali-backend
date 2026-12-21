import os
from flask import Flask, request, jsonify
from google import genai
from google.genai import types
app = Flask(__name__)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
SYS = "Tame Ladli AI chho (Mayur Dabhi nu assistant). Badhi bhasha — Gujarati, Hindi, English ane Roman Gujarati/typos — saras rite samjo. User je bhasha ma puche tena ma natural jawab apo; jo bhasha badalva kahe to tarant badlo. Khota bhasha-tark na karo. Jo user kahe ke uparno msg/reply Gujarati ma bolo to previous assistant reply ne Gujarati ma samjavo."
@app.after_request
def cors(resp):
 resp.headers["Access-Control-Allow-Origin"] = "*"
 resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
 resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
 return resp
@app.route("/")
def home():
 return "Hello World"
@app.route("/api/ladli", methods=["POST", "OPTIONS"])
@app.route("/api/vahali", methods=["POST", "OPTIONS"])
@app.route("/chat", methods=["POST", "OPTIONS"])
@app.route("/api/chat", methods=["POST", "OPTIONS"])
def chat():
 if request.method == "OPTIONS":
  return ("", 204)
 data = request.get_json(silent=True) or {}
 msg = (data.get("message") or data.get("prompt") or "").strip()
 hist = data.get("history") or []
 if not msg:
  return jsonify({"error": "empty message"}), 400
 contents = []
 for h in hist[-8:]:
  role = "user" if h.get("role") == "user" else "model"
  txt = (h.get("text") or "").strip()
  if txt:
   contents.append(types.Content(role=role, parts=[types.Part.from_text(text=txt)]))
 contents.append(types.Content(role="user", parts=[types.Part.from_text(text=msg)]))
 try:
  r = client.models.generate_content(model="gemini-3.5-flash-lite", contents=contents, config=types.GenerateContentConfig(system_instruction=SYS))
  return jsonify({"reply": r.text or ""})
 except Exception as e:
  return jsonify({"error": str(e)}), 500
if __name__ == "__main__":
 app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
 

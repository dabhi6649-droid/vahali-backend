import os
from flask import Flask, request, jsonify
from google import genai
app = Flask(__name__)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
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
 if not msg:
  return jsonify({"error": "empty message"}), 400
 try:
  r = client.models.generate_content(model="gemini-3.5-flash-lite", contents=msg)
  return jsonify({"reply": r.text or ""})
 except Exception as e:
  return jsonify({"error": str(e)}), 500
if __name__ == "__main__":
 app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
 

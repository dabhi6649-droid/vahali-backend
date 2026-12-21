import os, time, base64, json
from flask import Flask, request, jsonify
from google import genai
from google.genai import types
app = Flask(__name__)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
SYS = "Tame Ladli AI chho (Mayur Dabhi nu assistant). Badhi bhasha — Gujarati, Hindi, English ane Roman Gujarati/typos — saras rite samjo. User je bhasha ma puche tena ma natural jawab apo; jo bhasha badalva kahe to tarant badlo. Khota bhasha-tark na karo. Jo user kahe ke uparno msg/reply Gujarati ma bolo to previous assistant reply ne Gujarati ma samjavo."
CHAT_MODELS = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
IMG_MODELS = ["gemini-2.5-flash-image", "imagen-3.0-generate-002"]
@app.after_request
def cors(resp):
 resp.headers["Access-Control-Allow-Origin"] = "*"
 resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
 resp.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
 return resp
@app.route("/")
def home():
 return "Ladli AI Backend OK"
def gen_with_retry(contents, system_instruction=SYS):
 last_err = None
 for m in CHAT_MODELS:
  for delay in (0, 1.2, 2.5):
   if delay:
    time.sleep(delay)
   try:
    r = client.models.generate_content(model=m, contents=contents, config=types.GenerateContentConfig(system_instruction=system_instruction))
    return r.text or "", None
   except Exception as e:
    last_err = str(e)
    if "503" not in last_err and "UNAVAILABLE" not in last_err:
     break
 return None, (last_err or "busy")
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
 reply, err = gen_with_retry(contents)
 if err:
  code = 503 if ("503" in err or "UNAVAILABLE" in err) else 500
  return jsonify({"error": err}), code
 return jsonify({"reply": reply})
@app.route("/api/image", methods=["POST", "OPTIONS"])
def make_image():
 if request.method == "OPTIONS":
  return ("", 204)
 data = request.get_json(silent=True) or {}
 prompt = (data.get("prompt") or "").strip()
 if not prompt:
  return jsonify({"error": "empty prompt"}), 400
 errors = []
 for m in IMG_MODELS:
  try:
   if m.startswith("imagen"):
    r = client.models.generate_images(model=m, prompt=prompt, config=types.GenerateImagesConfig(number_of_images=1, aspect_ratio="1:1"))
    b64 = base64.b64encode(r.generated_images[0].image.image_bytes).decode("utf-8")
    return jsonify({"image_base64": b64, "mime": "image/png", "model": m})
   r = client.models.generate_content(model=m, contents=prompt)
   for part in (r.candidates[0].content.parts if r.candidates else []):
    if getattr(part, "inline_data", None):
     b64 = base64.b64encode(part.inline_data.data).decode("utf-8")
     return jsonify({"image_base64": b64, "mime": part.inline_data.mime_type or "image/png", "model": m})
   errors.append(f"{m}: no image part")
  except Exception as e:
   errors.append(f"{m}: {e}")
 card_prompt = f"Write a 2-line Gujarati shayari for @shabd_nu_sharnamu (શબ્દનું સરનામું) matching: {prompt}. Also give 1 short background note (dark charcoal + gold)."
 txt, _ = gen_with_retry([card_prompt], system_instruction=SYS)
 return jsonify({"fallback_card_text": txt or (" | ".join(errors)), "brand": "shabd_nu_sharnamu", "error": " | ".join(errors)}), 200
@app.route("/api/video-plan", methods=["POST", "OPTIONS"])
def video_plan():
 if request.method == "OPTIONS":
  return ("", 204)
 data = request.get_json(silent=True) or {}
 req_txt = (data.get("prompt") or data.get("message") or "").strip()
 if not req_txt:
  return jsonify({"error": "empty prompt"}), 400
 plan_sys = "Return ONLY valid JSON with keys: aspect_ratio, duration_sec, cuts (array of {start,end,caption,transition}), music_mood."
 txt, err = gen_with_retry([f"{plan_sys}\nRequest: {req_txt}"], system_instruction=plan_sys)
 if err:
  return jsonify({"error": err}), 500
 clean = txt.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
 try:
  return jsonify({"plan": json.loads(clean)})
 except Exception:
  return jsonify({"plan_raw": txt})
if __name__ == "__main__":
 app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
 

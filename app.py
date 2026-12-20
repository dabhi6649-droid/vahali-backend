import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


class Req(BaseModel):
    prompt: str
    history: list = []


def pick_route(text: str) -> str:
    q = text.lower()
    if any(k in q for k in ("video", "reel", "animation")):
        return "video"
    if any(k in q for k in ("image", "photo", "poster", "wallpaper")):
        return "image"
    return "research"


@app.get("/")
def home():
    return {"status": "ok", "service": "ladli-ai-backend"}


def handle_chat(req: Req):
    route = pick_route(req.prompt)
    sys_rule = "You are Ladli AI. Reply clearly, concisely, and accurately in English."

    if route == "research":
        res = client.interactions.create(
            model="gemini-4-hydrogen",
            input=f"{sys_rule}\nUser: {req.prompt}",
            tools=[{"type": "google_search"}],
        )
        return {"route": route, "reply": res.output_text}

    if route == "image":
        return {
            "route": route,
            "reply": "Image route selected. Connect your image model job here.",
        }

    return {
        "route": route,
        "reply": "Video route selected. Submit async video job and poll status here.",
    }


@app.post("/api/ladli")
def ladli(req: Req):
    return handle_chat(req)


@app.post("/api/vahali")
def vahali(req: Req):
    return handle_chat(req)

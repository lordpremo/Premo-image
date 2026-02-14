import os
import httpx
from fastapi import FastAPI, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Broken Video Generation API",
    description="Video generation API powered by Stability AI.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STABILITYAPIKEY = os.getenv("STABILITYAPIKEY")

# Default Stability Video Endpoint
STABILITYVIDEOURL = "https://api.stability.ai/v2beta/stable-video/generate/core"


@app.get("/")
def home():
    return {
        "message": "Karibu Broken Video Generation API 🎥👑",
        "endpoint": "/generate-video",
        "example_request": {
            "prompt": "a golden lion king walking in slow motion in a neon cyberpunk city",
            "duration": 5,
            "fps": 24
        }
    }


@app.post("/generate-video")
async def generate_video(
    prompt: str = Form(...),
    duration: int = Form(5),
    fps: int = Form(24)
):
    if not STABILITYAPIKEY:
        return JSONResponse(
            {
                "error": "STABILITYAPIKEY haijawekwa.",
                "hint": "Weka STABILITYAPIKEY kwenye Environment Variables za Vercel."
            },
            status_code=500
        )

    prompt = prompt.strip()
    if not prompt:
        return JSONResponse({"error": "Prompt haiwezi kuwa tupu."}, status_code=400)

    headers = {
        "Authorization": f"Bearer {STABILITYAPIKEY}",
        "Accept": "application/json"
    }

    form_data = {
        "prompt": prompt,
        "output_format": "mp4",
        "duration": duration,
        "fps": fps
    }

    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            r = await client.post(
                STABILITYVIDEOURL,
                headers=headers,
                data=form_data
            )

        if r.status_code != 200:
            return JSONResponse(
                {
                    "error": "Stability Video API imerudisha error.",
                    "status_code": r.status_code,
                    "details": r.text
                },
                status_code=500
            )

        data = r.json()

        video_base64 = None

        if "video" in data:
            video_base64 = data["video"]
        elif "videos" in data and len(data["videos"]) > 0:
            video_base64 = data["videos"][0].get("video")

        if not video_base64:
            return JSONResponse(
                {"error": "Haikupatikana video_base64 kwenye response ya API."},
                status_code=500
            )

        return {
            "video_base64": video_base64,
            "info": "Hii ni base64 ya MP4. Ui-decode upande wa client."
        }

    except Exception as e:
        return JSONResponse(
            {"error": f"Hitilafu wakati wa kuwasiliana na Stability Video API: {str(e)}"},
            status_code=500
        )

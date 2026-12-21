import os
import base64
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx

app = FastAPI(title="NickCanvas API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    prompt: str

@app.get("/health")
def health():
    return {"status": "ok", "service": "NickCanvas"}

@app.post("/generate")
async def generate(req: GenerateRequest):
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
    api_token = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
    model = os.getenv("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell").strip()

    if account_id and api_token:
        url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
        headers = {"Authorization": f"Bearer {api_token}"}
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                res = await client.post(url, headers=headers, json={"prompt": req.prompt})
                if res.status_code == 200:
                    content_type = res.headers.get("content-type", "")
                    if "image" in content_type:
                        b64 = base64.b64encode(res.content).decode("utf-8")
                        return {"mode": "cloudflare", "image_base64": b64}
                    data = res.json()
                    result = data.get("result", {})
                    if "image" in result:
                        return {"mode": "cloudflare", "image_base64": result["image"]}
        except Exception as exc:
            return {"mode": "fallback", "prompt": req.prompt, "reason": str(exc)}

    return {"mode": "fallback", "prompt": req.prompt, "reason": "Missing Cloudflare credentials; use local canvas fallback"}

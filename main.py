from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import hashlib
import validators

app = FastAPI(title="URL Shortener API")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# In-memory storage
url_mapping = {}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/shorten")
async def shorten_url(request: Request, long_url: str = Form(...)):
    # Validate URL
    if not validators.url(long_url):
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": "Invalid URL! Please enter a valid URL."
        })
    
    # Generate short code
    short_code = hashlib.sha256(long_url.encode()).hexdigest()[:8]
    url_mapping[short_code] = long_url
    
    # Get the base URL from request
    base_url = str(request.base_url).rstrip('/')
    short_url = f"{base_url}/{short_code}"
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "original_url": long_url,
        "short_url": short_url,
        "short_code": short_code
    })

@app.get("/{short_code}")
async def redirect_to_url(short_code: str):
    if short_code not in url_mapping:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    # Redirect to original URL with 301 status
    original_url = url_mapping[short_code]
    return RedirectResponse(url=original_url, status_code=301)

# API endpoint for stats
@app.get("/api/stats/{short_code}")
def get_stats(short_code: str):
    if short_code not in url_mapping:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    return {
        "short_code": short_code,
        "original_url": url_mapping[short_code],
        "exists": True
    }

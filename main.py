from fastapi import FastAPI, HTTPException
import hashlib
import validators

app = FastAPI(title="URL Shortener API")

# In-memory storage (for demo purposes)
url_mapping = {}

@app.get("/")
def read_root():
    return {"message": "URL Shortener API - Use POST /shorten to create short URLs"}

@app.post("/shorten")
def shorten_url(long_url: str):
    # Validate URL
    if not validators.url(long_url):
        raise HTTPException(status_code=400, detail="Invalid URL provided")
    
    # Generate short code using hash
    short_code = hashlib.sha256(long_url.encode()).hexdigest()[:8]
    
    # Store mapping
    url_mapping[short_code] = long_url
    
    return {
        "original_url": long_url,
        "short_code": short_code,
        "short_url": f"https://your-app.onrender.com/{short_code}"
    }

@app.get("/{short_code}")
def redirect_to_url(short_code: str):
    if short_code not in url_mapping:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    return {"original_url": url_mapping[short_code], "redirect_to": url_mapping[short_code]}

@app.get("/stats/{short_code}")
def get_stats(short_code: str):
    if short_code not in url_mapping:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    return {
        "short_code": short_code,
        "original_url": url_mapping[short_code],
        "exists": True
    }

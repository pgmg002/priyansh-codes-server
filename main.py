from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import os
from leetcode_api import LeetCodeAPI

# Create a FastAPI instance
app = FastAPI(title="Portfolio Server", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware to handle Permissions-Policy header
@app.middleware("http")
async def add_permissions_policy_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response

# Initialize LeetCode API
leetcode_api = LeetCodeAPI()

# Define a path operation decorator for a GET request at the root path "/"
@app.get("/")
def read_root():
    return {"Hello": "World"}

# Health check endpoint for Railway
@app.get("/health")
def health_check():
    return {"status": "healthy"}

# LeetCode profile endpoint
@app.get("/leetcode/{username}")
async def get_leetcode_profile(username: str):
    """
    Get LeetCode profile data for a given username
    """
    try:
        raw_data = await leetcode_api.get_user_profile(username)
        summary = leetcode_api.format_profile_summary(raw_data, username)
        return {
            "success": True,
            "data": summary,
            "raw_data": raw_data
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch LeetCode profile: {str(e)}")

# Only run this if the file is run directly (not imported)
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
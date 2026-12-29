
from pathlib import Path
import traceback
import uvicorn

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel

from backend import run_travel_agent

import nest_asyncio 
nest_asyncio.apply()

# --------------------------------------------------
# Project configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="TripMate AI",
    description="LangGraph Multi-Agent Travel Planner with FastAPI Frontend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)


# --------------------------------------------------
# Static files and templates
# --------------------------------------------------

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# --------------------------------------------------
# Request model
# --------------------------------------------------

class TravelRequest(BaseModel):
    message: str
    thread_id: str | None = None


# --------------------------------------------------
# Home route
# --------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# --------------------------------------------------
# Travel planner API
# --------------------------------------------------

@app.post("/api/travel")
async def travel_planner(request_data: TravelRequest):

    try:
        user_message = request_data.message.strip()

        if not user_message:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Message cannot be empty."
                }
            )

        print("\nReceived travel request:")
        print(user_message)

        # Run LangGraph travel agent
        result = run_travel_agent(
            user_input=user_message,
            thread_id=request_data.thread_id
        )

        # Return agent response
        return JSONResponse(
            content={
                "success": True,
                "thread_id": result["thread_id"],
                "answer": result["answer"],
                "flight_results": result["flight_results"],
                "hotel_results": result["hotel_results"],
                "itinerary": result["itinerary"],
                "llm_calls": result["llm_calls"]
            }
        )

    except Exception as e:

        print("\nTRAVEL AGENT ERROR:")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/health")
async def health_check():

    return {
        "status": "ok",
        "message": "AI Travel Planner API is running"
    }


# --------------------------------------------------
# Favicon
# --------------------------------------------------

@app.get("/favicon.ico")
async def favicon():

    return JSONResponse(content={})


# --------------------------------------------------
# Run application
# --------------------------------------------------

if __name__ == "__main__":

    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )

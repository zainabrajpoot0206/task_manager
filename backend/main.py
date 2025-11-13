from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import RedirectResponse

# Import routers
from backend.routes import auth, tasks, notifications

app = FastAPI(
    title="Task Manager API",
    description="Task Manager with Roles (Admin/Employee) using FastAPI, MongoDB, JWT & Background Tasks",
    version="1.0.0"
)

# ---- CORS (optional, if frontend calls API) ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Include Routers ----
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(notifications.router)

# ---- Root Endpoint ----
@app.get("/")
def root():
    return {"message": "Task Manager API is running!"}


@app.middleware("http")
async def normalize_path(request: Request, call_next):
    path = request.url.path
    if "//" in path:
        # collapse duplicate slashes while preserving a trailing slash
        normalized_path = "/" + "/".join(filter(None, path.split("/")))
        if path.endswith("/") and normalized_path != "/":
            normalized_path += "/"
        if normalized_path != path:
            query = request.url.query
            redirect_url = normalized_path
            if query:
                redirect_url = f"{redirect_url}?{query}"
            return RedirectResponse(url=redirect_url, status_code=307)
    return await call_next(request)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import products, recommendations

app = FastAPI(title="Smart Product Recommendation API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router, prefix="/api", tags=["products"])
app.include_router(recommendations.router, prefix="/api", tags=["recommendations"])


@app.get("/")
def root():
    return {"message": "Smart Product Recommendation API"}


@app.get("/health")
def health():
    return {"status": "healthy"}

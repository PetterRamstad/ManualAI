from fastapi import FastAPI


app = FastAPI(
    title="ManualAI API",
    description="Backend API for the ManualAI application.",
    version="0.1.0",
)

@app.get("/")
def root():
    return {"message": "ManualAI API"}

@app.get("/health")
def health():
    return {"status": "healthy"}
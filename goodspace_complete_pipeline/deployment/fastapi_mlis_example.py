
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from model_loader import predict_mlis

app = FastAPI(title="Goodspace MLIS API")

class ComplaintInput(BaseModel):
    complaint: str = Field(min_length=1, max_length=10000)

@app.post("/mlis/analyze")
def analyze_complaint(data: ComplaintInput):
    try:
        return {
            "complaint": data.complaint,
            **predict_mlis(data.complaint)
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

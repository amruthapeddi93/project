
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from services.fundamental_service import FundamentalAnalysisAgent

router = APIRouter(
    prefix="/fundamental",
    tags=["Fundamental Analysis"]
)


# Request model
class FundamentalAnalysisRequest(BaseModel):

    symbol: str = Field(
        min_length=1,
        max_length=30
    )

    peers: list[str] = Field(
        default_factory=list,
        max_length=10
    )

    @field_validator("symbol")
    @classmethod
    def validate_symbol(cls, value):

        value = value.strip().upper()

        if not value:
            raise ValueError("Stock symbol cannot be empty.")

        return value

    @field_validator("peers")
    @classmethod
    def validate_peers(cls, values):

        return [
            value.strip().upper()
            for value in values
            if value.strip()
        ]


# Fundamental Analysis API
@router.post("/analyze")
def analyze_fundamental(
    request: FundamentalAnalysisRequest
):

    try:

        agent = FundamentalAnalysisAgent()

        result = agent.analyse(
            symbol=request.symbol,
            peers=request.peers or None
        )

        return {
            "success": True,
            "symbol": request.symbol,
            "analysis": result
        }

    except ValueError as e:

        raise HTTPException(
            status_code=422,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Fundamental analysis failed: {e!s}"
        )

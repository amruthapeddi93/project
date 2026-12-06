from fastapi import APIRouter, HTTPException, Query

from services.company_search import search_company

router = APIRouter(
    prefix="/companies",
    tags=["Company Search"],
)


@router.get("/search")
def search_companies(q: str = Query(..., min_length=1)):
    try:
        return search_company(q)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        ) from e

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e),
        ) from e

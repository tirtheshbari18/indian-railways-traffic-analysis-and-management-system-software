from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.schemas import IntermediateSectionAnalysisResponse
from app.services.intermediate_analyzer import IntermediateAnalyzer

router = APIRouter(prefix="/intermediate-analysis", tags=["Intermediate Station Analysis"])

@router.get("", response_model=IntermediateSectionAnalysisResponse)
def analyze_intermediate_section(
    corridor_id: int = Query(..., description="Corridor ID"),
    from_station_id: int = Query(..., description="Starting station ID"),
    to_station_id: int = Query(..., description="Ending station ID"),
    db: Session = Depends(get_db)
):
    try:
        result = IntermediateAnalyzer.analyze_section(
            db=db,
            corridor_id=corridor_id,
            from_station_id=from_station_id,
            to_station_id=to_station_id
        )
        return result
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

"""
AI Investment Opportunities API endpoints
"""

from typing import Annotated, Optional
from uuid import UUID
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, require_scope
from app.core.permissions import Scope
from app.core.audit import audit_create, audit_update, audit_delete
from app.db.session import get_db
from app.models.user import User
from app.models.ai_investment import InvestmentType
from app.schemas.ai_investment import AIInvestmentCreate, AIInvestmentUpdate, AIInvestmentResponse
from app.schemas.common import PaginatedResponse, MessageResponse
from app.crud import ai_investment as investment_crud

router = APIRouter()


@router.get("", response_model=PaginatedResponse[AIInvestmentResponse])
async def list_investments(
    current_user: Annotated[User, Depends(require_scope(Scope.INVESTMENTS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records"),
    investment_type: Optional[str] = Query(None, description="Filter by investment type"),
    sector: Optional[str] = Query(None, description="Filter by sector"),
    min_score: Optional[float] = Query(None, ge=0.0, le=100.0, description="Minimum confidence score"),
    days: Optional[int] = Query(None, ge=1, description="Filter by days since identified")
) -> PaginatedResponse[AIInvestmentResponse]:
    """
    List investment opportunities with filters
    
    Filters:
    - investment_type: Type of investment (startup, technology, market, partnership)
    - sector: Industry sector
    - min_score: Minimum confidence score (0-100)
    - days: Only show opportunities identified in the last N days
    """
    # Build filters
    investments = await investment_crud.get_multi(db, skip=skip, limit=limit)
    
    # Apply filters
    filtered_investments = investments
    
    if investment_type:
        try:
            inv_type = InvestmentType(investment_type.lower())
            filtered_investments = [i for i in filtered_investments if i.investment_type == inv_type]
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid investment type: {investment_type}"
            )
    
    if sector:
        filtered_investments = [i for i in filtered_investments if i.sector and i.sector.lower() == sector.lower()]
    
    if min_score is not None:
        filtered_investments = [i for i in filtered_investments if i.confidence_score >= min_score]
    
    if days:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        filtered_investments = [i for i in filtered_investments if i.identified_at >= cutoff_date]
    
    # Get total count
    all_investments = await investment_crud.get_multi(db, skip=0, limit=10000)
    total = len(all_investments)
    
    return PaginatedResponse(
        items=[AIInvestmentResponse.model_validate(i) for i in filtered_investments],
        total=total,
        skip=skip,
        limit=limit
    )


@router.post("", response_model=AIInvestmentResponse, status_code=status.HTTP_201_CREATED)
async def create_investment(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.INVESTMENTS_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    investment_in: AIInvestmentCreate
) -> AIInvestmentResponse:
    """
    Create a new investment opportunity
    
    Requires:
    - opportunity_name: Name of the opportunity
    - investment_type: Type (startup, technology, market, partnership)
    - confidence_score: AI confidence score (0-100)
    - identified_at: When the opportunity was identified
    - Optional: description, sector, estimated_value, risk_factors, data_sources
    """
    investment = await investment_crud.create(db, investment_in=investment_in)
    
    # Audit log the creation
    await audit_create(
        db=db,
        request=request,
        user=current_user,
        resource_type="investment",
        resource_id=str(investment.id),
        resource_data=investment_in.model_dump()
    )
    
    return AIInvestmentResponse.model_validate(investment)


@router.get("/{investment_id}", response_model=AIInvestmentResponse)
async def get_investment(
    current_user: Annotated[User, Depends(require_scope(Scope.INVESTMENTS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)],
    investment_id: UUID
) -> AIInvestmentResponse:
    """
    Get investment opportunity details by ID
    """
    investment = await investment_crud.get_by_id(db, investment_id=investment_id)
    if not investment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Investment with ID {investment_id} not found"
        )
    
    return AIInvestmentResponse.model_validate(investment)


@router.patch("/{investment_id}", response_model=AIInvestmentResponse)
async def update_investment(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.INVESTMENTS_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    investment_id: UUID,
    investment_in: AIInvestmentUpdate
) -> AIInvestmentResponse:
    """
    Update investment opportunity details
    
    All fields are optional. Only provided fields will be updated.
    """
    investment = await investment_crud.update(
        db,
        investment_id=investment_id,
        investment_in=investment_in
    )
    if not investment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Investment with ID {investment_id} not found"
        )
        
        # Audit log the update
        await audit_update(
            db=db,
            request=request,
            user=current_user,
            resource_type="investment",
            resource_id=str(investment_id),
            changes=investment_in.model_dump(exclude_unset=True)
        )
        
        return AIInvestmentResponse.model_validate(investment)


@router.delete("/{investment_id}", response_model=MessageResponse)
async def delete_investment(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.INVESTMENTS_DELETE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    investment_id: UUID
) -> MessageResponse:
    """
    Delete an investment opportunity
    """
    success = await investment_crud.delete(db, investment_id=investment_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Investment with ID {investment_id} not found"
        )
        
        # Audit log the deletion
        await audit_delete(
            db=db,
            request=request,
            user=current_user,
            resource_type="investment",
            resource_id=str(investment_id)
        )
        
        return MessageResponse(message=f"Investment {investment_id} deleted successfully")
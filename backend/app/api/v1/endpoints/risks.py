"""
Risk Management API endpoints
"""

from typing import Annotated, Optional
from uuid import UUID
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, require_scope
from app.core.permissions import Scope
from app.core.audit import audit_update, audit_delete
from app.db.session import get_db
from app.models.user import User
from app.models.risk import RiskSeverity, RiskStatus
from app.schemas.risk import RiskCreate, RiskUpdate, RiskResponse
from app.schemas.common import PaginatedResponse, MessageResponse, RiskStats
from app.crud import risk as risk_crud

router = APIRouter()


@router.get("", response_model=PaginatedResponse[RiskResponse])
async def list_risks(
    current_user: Annotated[User, Depends(require_scope(Scope.RISKS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records"),
    severity: Optional[str] = Query(None, description="Filter by severity (low, medium, high, critical)"),
    status: Optional[str] = Query(None, description="Filter by status (open, investigating, mitigating, resolved, false_positive)"),
    days: Optional[int] = Query(None, ge=1, description="Filter by days since detected")
) -> PaginatedResponse[RiskResponse]:
    """
    List risks with filters
    
    Filters:
    - severity: Risk severity level
    - status: Risk status
    - days: Only show risks detected in the last N days
    """
    # Get all risks
    risks = await risk_crud.get_multi(db, skip=skip, limit=limit)
    
    # Apply filters
    filtered_risks = risks
    
    if severity:
        try:
            severity_enum = RiskSeverity(severity.lower())
            filtered_risks = [r for r in filtered_risks if r.severity == severity_enum]
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid severity: {severity}. Must be one of: low, medium, high, critical"
            )
    
    if status:
        try:
            status_enum = RiskStatus(status.lower())
            filtered_risks = [r for r in filtered_risks if r.status == status_enum]
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status}. Must be one of: open, investigating, mitigating, resolved, false_positive"
            )
    
    if days:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        filtered_risks = [r for r in filtered_risks if r.detected_at >= cutoff_date]
    
    # Get total count
    all_risks = await risk_crud.get_multi(db, skip=0, limit=10000)
    total = len(all_risks)
    
    return PaginatedResponse(
        items=[RiskResponse.model_validate(r) for r in filtered_risks],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/stats", response_model=RiskStats)
async def get_risk_statistics(
    current_user: Annotated[User, Depends(require_scope(Scope.RISKS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> RiskStats:
    """
    Get risk statistics
    
    Returns aggregated statistics about risks including:
    - Total count
    - Breakdown by severity
    - Breakdown by status
    - Breakdown by category
    - Count of open critical/high risks
    """
    # Get all risks
    all_risks = await risk_crud.get_multi(db, skip=0, limit=10000)
    
    # Calculate statistics
    by_severity = {}
    by_status = {}
    by_category = {}
    open_critical = 0
    open_high = 0
    
    for risk in all_risks:
        # Count by severity
        severity_key = risk.severity.value
        by_severity[severity_key] = by_severity.get(severity_key, 0) + 1
        
        # Count by status
        status_key = risk.status.value
        by_status[status_key] = by_status.get(status_key, 0) + 1
        
        # Count by category
        if risk.category:
            by_category[risk.category] = by_category.get(risk.category, 0) + 1
        
        # Count open critical/high
        if risk.status in [RiskStatus.OPEN, RiskStatus.INVESTIGATING, RiskStatus.MITIGATING]:
            if risk.severity == RiskSeverity.CRITICAL:
                open_critical += 1
            elif risk.severity == RiskSeverity.HIGH:
                open_high += 1
    
    return RiskStats(
        total=len(all_risks),
        by_severity=by_severity,
        by_status=by_status,
        by_category=by_category,
        open_critical=open_critical,
        open_high=open_high
    )


@router.get("/{risk_id}", response_model=RiskResponse)
async def get_risk(
    current_user: Annotated[User, Depends(require_scope(Scope.RISKS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)],
    risk_id: UUID
) -> RiskResponse:
    """
    Get risk details by ID
    """
    risk = await risk_crud.get_by_id(db, risk_id=risk_id)
    if not risk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Risk with ID {risk_id} not found"
        )
    
    return RiskResponse.model_validate(risk)


@router.patch("/{risk_id}", response_model=RiskResponse)
async def update_risk(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.RISKS_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    risk_id: UUID,
    risk_in: RiskUpdate
) -> RiskResponse:
    """
    Update risk status or mitigation details
    
    All fields are optional. Only provided fields will be updated.
    Common updates:
    - status: Change risk status
    - mitigation_steps: Add or update mitigation plan
    - resolved_at: Mark when risk was resolved
    """
    risk = await risk_crud.update(db, risk_id=risk_id, risk_in=risk_in)
    if not risk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Risk with ID {risk_id} not found"
        )
        
        # Audit log the update
        await audit_update(
            db=db,
            request=request,
            user=current_user,
            resource_type="risk",
            resource_id=str(risk_id),
            changes=risk_in.model_dump(exclude_unset=True)
        )
        
        return RiskResponse.model_validate(risk)


@router.delete("/{risk_id}", response_model=MessageResponse)
async def delete_risk(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.RISKS_DELETE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    risk_id: UUID
) -> MessageResponse:
    """
    Delete a risk
    
    Note: Consider marking as false_positive instead of deleting for audit trail.
    """
    success = await risk_crud.delete(db, risk_id=risk_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Risk with ID {risk_id} not found"
        )
        
        # Audit log the deletion
        await audit_delete(
            db=db,
            request=request,
            user=current_user,
            resource_type="risk",
            resource_id=str(risk_id)
        )
        
        return MessageResponse(message=f"Risk {risk_id} deleted successfully")
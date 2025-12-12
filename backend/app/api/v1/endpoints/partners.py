"""
Partner Management API endpoints
"""

from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, require_scope
from app.core.permissions import Scope
from app.core.audit import audit_create, audit_update, audit_delete
from app.db.session import get_db
from app.models.user import User
from app.schemas.partner import PartnerCreate, PartnerUpdate, PartnerResponse
from app.schemas.partner_metric import PartnerMetricCreate, PartnerMetricResponse
from app.schemas.common import PaginatedResponse, MessageResponse
from app.crud import partner as partner_crud
from app.crud import partner_metric as metric_crud

router = APIRouter()


@router.get("", response_model=PaginatedResponse[PartnerResponse])
async def list_partners(
    current_user: Annotated[User, Depends(require_scope(Scope.PARTNERS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records")
) -> PaginatedResponse[PartnerResponse]:
    """
    List all partners with pagination
    
    Returns partners ordered by alignment score (highest first).
    """
    partners = await partner_crud.get_multi(db, skip=skip, limit=limit)
    
    # Get total count (simplified - in production, use a count query)
    all_partners = await partner_crud.get_multi(db, skip=0, limit=10000)
    total = len(all_partners)
    
    return PaginatedResponse(
        items=[PartnerResponse.model_validate(p) for p in partners],
        total=total,
        skip=skip,
        limit=limit
    )


@router.post("", response_model=PartnerResponse, status_code=status.HTTP_201_CREATED)
async def create_partner(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.PARTNERS_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    partner_in: PartnerCreate
) -> PartnerResponse:
    """
    Create a new partner
    
    Requires:
    - name: Partner name (unique)
    - alignment_score: Initial alignment score (0-100)
    - Optional: description, contact_email, contact_name, last_audit
    """
    # Check if partner with same name exists
    existing = await partner_crud.get_by_name(db, name=partner_in.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Partner with name '{partner_in.name}' already exists"
        )
    
    partner = await partner_crud.create(db, partner_in=partner_in)
    
    # Audit log the creation
    await audit_create(
        db=db,
        request=request,
        user=current_user,
        resource_type="partner",
        resource_id=str(partner.id),
        resource_data=partner_in.model_dump()
    )
    
    return PartnerResponse.model_validate(partner)


@router.get("/{partner_id}", response_model=PartnerResponse)
async def get_partner(
    current_user: Annotated[User, Depends(require_scope(Scope.PARTNERS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)],
    partner_id: UUID
) -> PartnerResponse:
    """
    Get partner details by ID
    """
    partner = await partner_crud.get_by_id(db, partner_id=partner_id)
    if not partner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Partner with ID {partner_id} not found"
        )
    
    return PartnerResponse.model_validate(partner)


@router.patch("/{partner_id}", response_model=PartnerResponse)
async def update_partner(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.PARTNERS_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    partner_id: UUID,
    partner_in: PartnerUpdate
) -> PartnerResponse:
    """
    Update partner details
    
    All fields are optional. Only provided fields will be updated.
    """
    # Check if name is being changed to an existing name
    if partner_in.name:
        existing = await partner_crud.get_by_name(db, name=partner_in.name)
        if existing and existing.id != partner_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Partner with name '{partner_in.name}' already exists"
            )
    
    partner = await partner_crud.update(db, partner_id=partner_id, partner_in=partner_in)
    if not partner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Partner with ID {partner_id} not found"
        )
    
    # Audit log the update
    await audit_update(
        db=db,
        request=request,
        user=current_user,
        resource_type="partner",
        resource_id=str(partner_id),
        changes=partner_in.model_dump(exclude_unset=True)
    )
    
    return PartnerResponse.model_validate(partner)


@router.delete("/{partner_id}", response_model=MessageResponse)
async def delete_partner(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.PARTNERS_DELETE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    partner_id: UUID
) -> MessageResponse:
    """
    Delete a partner
    
    This will also delete all associated metrics.
    """
    success = await partner_crud.delete(db, partner_id=partner_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Partner with ID {partner_id} not found"
        )
        
        # Audit log the deletion
        await audit_delete(
            db=db,
            request=request,
            user=current_user,
            resource_type="partner",
            resource_id=str(partner_id)
        )
        
        return MessageResponse(message=f"Partner {partner_id} deleted successfully")


@router.get("/{partner_id}/metrics", response_model=List[PartnerMetricResponse])
async def get_partner_metrics(
    current_user: Annotated[User, Depends(require_scope(Scope.PARTNERS_READ))],
    db: Annotated[AsyncSession, Depends(get_db)],
    partner_id: UUID,
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of metrics")
) -> List[PartnerMetricResponse]:
    """
    Get partner metrics history
    
    Returns metrics ordered by recorded date (most recent first).
    """
    # Verify partner exists
    partner = await partner_crud.get_by_id(db, partner_id=partner_id)
    if not partner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Partner with ID {partner_id} not found"
        )
    
    metrics = await metric_crud.get_by_partner(db, partner_id=partner_id, limit=limit)
    return [PartnerMetricResponse.model_validate(m) for m in metrics]


@router.post("/{partner_id}/metrics", response_model=PartnerMetricResponse, status_code=status.HTTP_201_CREATED)
async def add_partner_metric(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.PARTNERS_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    partner_id: UUID,
    metric_in: PartnerMetricCreate
) -> PartnerMetricResponse:
    """
    Add a new metric for a partner
    
    Requires:
    - metric_name: Name of the metric
    - metric_value: Numeric value
    - recorded_at: Timestamp of the metric
    - Optional: notes
    """
    # Verify partner exists
    partner = await partner_crud.get_by_id(db, partner_id=partner_id)
    if not partner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Partner with ID {partner_id} not found"
        )
    
    # Set partner_id in the metric
    metric_data = metric_in.model_dump()
    metric_data["partner_id"] = partner_id
    
    # Create metric using the CRUD function
    from app.schemas.partner_metric import PartnerMetricCreate as MetricCreateWithPartner
    metric_create = MetricCreateWithPartner(**metric_data)
    
    metric = await metric_crud.create(db, metric_in=metric_create)
    
    # Audit log the metric creation
    await audit_create(
        db=db,
        request=request,
        user=current_user,
        resource_type="partner_metric",
        resource_id=str(metric.id),
        resource_data={"partner_id": str(partner_id), **metric_in.model_dump()}
    )
    
    return PartnerMetricResponse.model_validate(metric)
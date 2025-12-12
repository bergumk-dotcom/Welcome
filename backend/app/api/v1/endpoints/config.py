"""
Configuration Management API endpoints
"""

from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_active_user, require_scope
from app.core.permissions import Scope
from app.core.audit import audit_create, audit_update, audit_delete
from app.db.session import get_db
from app.models.user import User
from app.schemas.monitored_keyword import MonitoredKeywordCreate, MonitoredKeywordUpdate, MonitoredKeywordResponse
from app.schemas.alert_rule import AlertRuleCreate, AlertRuleUpdate, AlertRuleResponse
from app.schemas.common import MessageResponse
from app.crud import monitored_keyword as keyword_crud
from app.crud import alert_rule as alert_crud

router = APIRouter()


# ============================================================================
# Monitored Keywords Endpoints
# ============================================================================

@router.get("/keywords", response_model=List[MonitoredKeywordResponse])
async def list_keywords(
    current_user: Annotated[User, Depends(require_scope(Scope.CONFIG_READ))],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> List[MonitoredKeywordResponse]:
    """
    List all monitored keywords
    
    Returns all keywords being monitored for data collection.
    """
    keywords = await keyword_crud.get_all_active(db)
    return [MonitoredKeywordResponse.model_validate(k) for k in keywords]


@router.post("/keywords", response_model=MonitoredKeywordResponse, status_code=status.HTTP_201_CREATED)
async def add_keyword(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.CONFIG_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    keyword_in: MonitoredKeywordCreate
) -> MonitoredKeywordResponse:
    """
    Add a new keyword to monitor
    
    Requires:
    - keyword: The keyword or phrase to monitor
    - category: Category for organization (e.g., "competitor", "technology", "market")
    - Optional: priority (1-10, default 5), is_active (default true)
    """
    # Check if keyword already exists
    existing = await keyword_crud.get_by_keyword(db, keyword=keyword_in.keyword)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Keyword '{keyword_in.keyword}' is already being monitored"
        )
    
    keyword = await keyword_crud.create(db, keyword_in=keyword_in)
    
    # Audit log the creation
    await audit_create(
        db=db,
        request=request,
        user=current_user,
        resource_type="monitored_keyword",
        resource_id=str(keyword.id),
        resource_data=keyword_in.model_dump()
    )
    
    return MonitoredKeywordResponse.model_validate(keyword)


@router.delete("/keywords/{keyword_id}", response_model=MessageResponse)
async def remove_keyword(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.CONFIG_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    keyword_id: UUID
) -> MessageResponse:
    """
    Remove a monitored keyword
    
    This will stop monitoring the keyword for new data collection.
    """
    success = await keyword_crud.delete(db, keyword_id=keyword_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Keyword with ID {keyword_id} not found"
        )
        
        # Audit log the deletion
        await audit_delete(
            db=db,
            request=request,
            user=current_user,
            resource_type="monitored_keyword",
            resource_id=str(keyword_id)
        )
        
        return MessageResponse(message=f"Keyword {keyword_id} removed successfully")


# ============================================================================
# Alert Rules Endpoints
# ============================================================================

@router.get("/alert-rules", response_model=List[AlertRuleResponse])
async def list_alert_rules(
    current_user: Annotated[User, Depends(require_scope(Scope.CONFIG_READ))],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> List[AlertRuleResponse]:
    """
    List all alert rules
    
    Returns all configured alert rules for risk detection.
    """
    rules = await alert_crud.get_all_active(db)
    return [AlertRuleResponse.model_validate(r) for r in rules]


@router.post("/alert-rules", response_model=AlertRuleResponse, status_code=status.HTTP_201_CREATED)
async def create_alert_rule(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.CONFIG_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    rule_in: AlertRuleCreate
) -> AlertRuleResponse:
    """
    Create a new alert rule
    
    Requires:
    - rule_name: Name of the rule
    - rule_type: Type of rule (sentiment, keyword, volume, risk_score)
    - conditions: JSON object defining the rule conditions
    - severity: Alert severity (low, medium, high, critical)
    - Optional: description, is_active (default true)
    
    Example conditions:
    - Sentiment rule: {"sentiment": "negative", "threshold": 0.8}
    - Keyword rule: {"keywords": ["lawsuit", "scandal"], "match_type": "any"}
    - Volume rule: {"metric": "mentions_per_hour", "threshold": 100}
    - Risk score rule: {"min_score": 0.7}
    """
    # Check if rule with same name exists
    existing = await alert_crud.get_by_name(db, rule_name=rule_in.rule_name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Alert rule '{rule_in.rule_name}' already exists"
        )
    
    rule = await alert_crud.create(db, rule_in=rule_in)
    
    # Audit log the creation
    await audit_create(
        db=db,
        request=request,
        user=current_user,
        resource_type="alert_rule",
        resource_id=str(rule.id),
        resource_data=rule_in.model_dump()
    )
    
    return AlertRuleResponse.model_validate(rule)


@router.patch("/alert-rules/{rule_id}", response_model=AlertRuleResponse)
async def update_alert_rule(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.CONFIG_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    rule_id: UUID,
    rule_in: AlertRuleUpdate
) -> AlertRuleResponse:
    """
    Update an alert rule
    
    All fields are optional. Only provided fields will be updated.
    Common updates:
    - is_active: Enable/disable the rule
    - conditions: Modify rule conditions
    - severity: Change alert severity
    """
    # Check if name is being changed to an existing name
    if rule_in.rule_name:
        existing = await alert_crud.get_by_name(db, rule_name=rule_in.rule_name)
        if existing and existing.id != rule_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Alert rule '{rule_in.rule_name}' already exists"
            )
    
    rule = await alert_crud.update(db, rule_id=rule_id, rule_in=rule_in)
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert rule with ID {rule_id} not found"
        )
    
    # Audit log the update
    await audit_update(
        db=db,
        request=request,
        user=current_user,
        resource_type="alert_rule",
        resource_id=str(rule_id),
        changes=rule_in.model_dump(exclude_unset=True)
    )
    
    return AlertRuleResponse.model_validate(rule)


@router.delete("/alert-rules/{rule_id}", response_model=MessageResponse)
async def delete_alert_rule(
    request: Request,
    current_user: Annotated[User, Depends(require_scope(Scope.CONFIG_WRITE))],
    db: Annotated[AsyncSession, Depends(get_db)],
    rule_id: UUID
) -> MessageResponse:
    """
    Delete an alert rule
    
    Note: Consider deactivating instead of deleting for audit trail.
    """
    success = await alert_crud.delete(db, rule_id=rule_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert rule with ID {rule_id} not found"
        )
        
        # Audit log the deletion
        await audit_delete(
            db=db,
            request=request,
            user=current_user,
            resource_type="alert_rule",
            resource_id=str(rule_id)
        )
        
        return MessageResponse(message=f"Alert rule {rule_id} deleted successfully")
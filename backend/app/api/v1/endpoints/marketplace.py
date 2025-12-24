"""
Marketplace Endpoints for Agent Templates
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
import uuid
import re

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.marketplace import (
    Template, TemplateReview, TemplatePurchase,
    TemplateCategory, TemplateRiskLevel
)

router = APIRouter()


class TemplateCreate(BaseModel):
    name: str
    tagline: str | None = None
    description: str | None = None
    readme: str | None = None
    category: TemplateCategory
    risk_level: TemplateRiskLevel = TemplateRiskLevel.MODERATE
    tags: List[str] = []
    workflow_config: dict
    default_settings: dict = {}
    required_exchanges: List[str] = []
    required_data_sources: List[str] = []
    minimum_capital: float = 100.0
    is_free: bool = True
    price_usd: float = 0.0


class TemplateUpdate(BaseModel):
    name: str | None = None
    tagline: str | None = None
    description: str | None = None
    readme: str | None = None
    tags: List[str] | None = None
    workflow_config: dict | None = None
    default_settings: dict | None = None
    price_usd: float | None = None
    is_free: bool | None = None


class TemplateResponse(BaseModel):
    id: str
    slug: str
    name: str
    tagline: str | None
    description: str | None
    category: str
    risk_level: str
    tags: List[str]
    thumbnail_url: str | None
    
    # Creator
    creator_id: str
    creator_username: str | None = None
    
    # Performance
    backtested_roi: float | None
    backtested_sharpe: float | None
    backtested_max_drawdown: float | None
    live_performance_verified: bool
    
    # Pricing
    is_free: bool
    price_usd: float
    
    # Stats
    total_users: int
    active_agents: int
    
    # Status
    is_featured: bool
    is_verified: bool
    
    # Reviews
    avg_rating: float | None = None
    review_count: int = 0
    
    created_at: datetime

    class Config:
        from_attributes = True


class TemplateDetailResponse(TemplateResponse):
    readme: str | None
    workflow_config: dict
    default_settings: dict
    required_exchanges: List[str]
    required_data_sources: List[str]
    minimum_capital: float
    preview_images: List[str]
    demo_video_url: str | None


class ReviewCreate(BaseModel):
    rating: int
    title: str | None = None
    content: str | None = None
    reported_roi: float | None = None
    usage_days: int | None = None


class ReviewResponse(BaseModel):
    id: str
    user_id: str
    username: str | None = None
    rating: int
    title: str | None
    content: str | None
    is_verified_purchase: bool
    reported_roi: float | None
    usage_days: int | None
    helpful_votes: int
    created_at: datetime


def generate_slug(name: str) -> str:
    """Generate URL-friendly slug from name"""
    slug = name.lower()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return f"{slug}-{uuid.uuid4().hex[:8]}"


@router.get("", response_model=List[TemplateResponse])
async def list_templates(
    category: Optional[TemplateCategory] = None,
    risk_level: Optional[TemplateRiskLevel] = None,
    is_free: Optional[bool] = None,
    is_featured: Optional[bool] = None,
    search: Optional[str] = None,
    sort_by: str = Query("popular", regex="^(popular|newest|rating|price_low|price_high)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Browse marketplace templates"""
    query = select(Template).where(Template.is_published == True)
    
    if category:
        query = query.where(Template.category == category)
    if risk_level:
        query = query.where(Template.risk_level == risk_level)
    if is_free is not None:
        query = query.where(Template.is_free == is_free)
    if is_featured is not None:
        query = query.where(Template.is_featured == is_featured)
    if search:
        query = query.where(
            Template.name.ilike(f"%{search}%") |
            Template.description.ilike(f"%{search}%")
        )
    
    # Sorting
    if sort_by == "popular":
        query = query.order_by(Template.total_users.desc())
    elif sort_by == "newest":
        query = query.order_by(Template.created_at.desc())
    elif sort_by == "price_low":
        query = query.order_by(Template.price_usd.asc())
    elif sort_by == "price_high":
        query = query.order_by(Template.price_usd.desc())
    
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    templates = result.scalars().all()
    
    return [
        TemplateResponse(
            id=str(t.id),
            slug=t.slug,
            name=t.name,
            tagline=t.tagline,
            description=t.description,
            category=t.category.value,
            risk_level=t.risk_level.value,
            tags=t.tags or [],
            thumbnail_url=t.thumbnail_url,
            creator_id=str(t.creator_id),
            backtested_roi=t.backtested_roi,
            backtested_sharpe=t.backtested_sharpe,
            backtested_max_drawdown=t.backtested_max_drawdown,
            live_performance_verified=t.live_performance_verified,
            is_free=t.is_free,
            price_usd=t.price_usd,
            total_users=t.total_users,
            active_agents=t.active_agents,
            is_featured=t.is_featured,
            is_verified=t.is_verified,
            created_at=t.created_at,
        )
        for t in templates
    ]


@router.get("/featured", response_model=List[TemplateResponse])
async def get_featured_templates(
    limit: int = Query(10, ge=1, le=20),
    db: AsyncSession = Depends(get_db)
):
    """Get featured templates for homepage"""
    query = (
        select(Template)
        .where(Template.is_published == True, Template.is_featured == True)
        .order_by(Template.total_users.desc())
        .limit(limit)
    )
    
    result = await db.execute(query)
    templates = result.scalars().all()
    
    return [
        TemplateResponse(
            id=str(t.id),
            slug=t.slug,
            name=t.name,
            tagline=t.tagline,
            description=t.description,
            category=t.category.value,
            risk_level=t.risk_level.value,
            tags=t.tags or [],
            thumbnail_url=t.thumbnail_url,
            creator_id=str(t.creator_id),
            backtested_roi=t.backtested_roi,
            backtested_sharpe=t.backtested_sharpe,
            backtested_max_drawdown=t.backtested_max_drawdown,
            live_performance_verified=t.live_performance_verified,
            is_free=t.is_free,
            price_usd=t.price_usd,
            total_users=t.total_users,
            active_agents=t.active_agents,
            is_featured=t.is_featured,
            is_verified=t.is_verified,
            created_at=t.created_at,
        )
        for t in templates
    ]


@router.get("/{template_slug}", response_model=TemplateDetailResponse)
async def get_template(
    template_slug: str,
    db: AsyncSession = Depends(get_db)
):
    """Get template details"""
    result = await db.execute(
        select(Template).where(Template.slug == template_slug)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    return TemplateDetailResponse(
        id=str(template.id),
        slug=template.slug,
        name=template.name,
        tagline=template.tagline,
        description=template.description,
        readme=template.readme,
        category=template.category.value,
        risk_level=template.risk_level.value,
        tags=template.tags or [],
        thumbnail_url=template.thumbnail_url,
        preview_images=template.preview_images or [],
        demo_video_url=template.demo_video_url,
        creator_id=str(template.creator_id),
        workflow_config=template.workflow_config,
        default_settings=template.default_settings or {},
        required_exchanges=template.required_exchanges or [],
        required_data_sources=template.required_data_sources or [],
        minimum_capital=template.minimum_capital,
        backtested_roi=template.backtested_roi,
        backtested_sharpe=template.backtested_sharpe,
        backtested_max_drawdown=template.backtested_max_drawdown,
        live_performance_verified=template.live_performance_verified,
        is_free=template.is_free,
        price_usd=template.price_usd,
        total_users=template.total_users,
        active_agents=template.active_agents,
        is_featured=template.is_featured,
        is_verified=template.is_verified,
        created_at=template.created_at,
    )


@router.post("", response_model=TemplateDetailResponse)
async def create_template(
    template_data: TemplateCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new template (creators only)"""
    if not current_user.is_creator:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only creators can publish templates"
        )
    
    template = Template(
        id=uuid.uuid4(),
        creator_id=current_user.id,
        name=template_data.name,
        slug=generate_slug(template_data.name),
        tagline=template_data.tagline,
        description=template_data.description,
        readme=template_data.readme,
        category=template_data.category,
        risk_level=template_data.risk_level,
        tags=template_data.tags,
        workflow_config=template_data.workflow_config,
        default_settings=template_data.default_settings,
        required_exchanges=template_data.required_exchanges,
        required_data_sources=template_data.required_data_sources,
        minimum_capital=template_data.minimum_capital,
        is_free=template_data.is_free,
        price_usd=template_data.price_usd,
    )
    
    db.add(template)
    await db.commit()
    await db.refresh(template)
    
    return TemplateDetailResponse(
        id=str(template.id),
        slug=template.slug,
        name=template.name,
        tagline=template.tagline,
        description=template.description,
        readme=template.readme,
        category=template.category.value,
        risk_level=template.risk_level.value,
        tags=template.tags or [],
        thumbnail_url=template.thumbnail_url,
        preview_images=template.preview_images or [],
        demo_video_url=template.demo_video_url,
        creator_id=str(template.creator_id),
        workflow_config=template.workflow_config,
        default_settings=template.default_settings or {},
        required_exchanges=template.required_exchanges or [],
        required_data_sources=template.required_data_sources or [],
        minimum_capital=template.minimum_capital,
        backtested_roi=template.backtested_roi,
        backtested_sharpe=template.backtested_sharpe,
        backtested_max_drawdown=template.backtested_max_drawdown,
        live_performance_verified=template.live_performance_verified,
        is_free=template.is_free,
        price_usd=template.price_usd,
        total_users=template.total_users,
        active_agents=template.active_agents,
        is_featured=template.is_featured,
        is_verified=template.is_verified,
        created_at=template.created_at,
    )


@router.post("/{template_slug}/publish")
async def publish_template(
    template_slug: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Publish a template to the marketplace"""
    result = await db.execute(
        select(Template).where(
            Template.slug == template_slug,
            Template.creator_id == current_user.id
        )
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    template.is_published = True
    template.published_at = datetime.utcnow()
    await db.commit()
    
    return {"message": "Template published successfully"}


@router.post("/{template_slug}/deploy")
async def deploy_template(
    template_slug: str,
    agent_name: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Deploy a template as a new agent"""
    from app.models.agent import Agent
    
    result = await db.execute(
        select(Template).where(Template.slug == template_slug)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Check if user has access (free or purchased)
    if not template.is_free:
        purchase_result = await db.execute(
            select(TemplatePurchase).where(
                TemplatePurchase.template_id == template.id,
                TemplatePurchase.user_id == current_user.id
            )
        )
        if not purchase_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Template not purchased"
            )
    
    # Create agent from template
    agent = Agent(
        id=uuid.uuid4(),
        owner_id=current_user.id,
        template_id=template.id,
        name=agent_name,
        description=f"Created from template: {template.name}",
        workflow_config=template.workflow_config,
        trading_pairs=template.default_settings.get("trading_pairs", []),
        exchanges=template.required_exchanges,
    )
    
    db.add(agent)
    
    # Update template stats
    template.total_users += 1
    template.active_agents += 1
    
    # Update user stats
    current_user.total_agents_created += 1
    
    await db.commit()
    await db.refresh(agent)
    
    return {
        "message": "Agent created from template",
        "agent_id": str(agent.id)
    }


@router.get("/{template_slug}/reviews", response_model=List[ReviewResponse])
async def get_template_reviews(
    template_slug: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Get reviews for a template"""
    result = await db.execute(
        select(Template).where(Template.slug == template_slug)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    result = await db.execute(
        select(TemplateReview)
        .where(TemplateReview.template_id == template.id)
        .order_by(TemplateReview.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    reviews = result.scalars().all()
    
    return [
        ReviewResponse(
            id=str(r.id),
            user_id=str(r.user_id),
            rating=r.rating,
            title=r.title,
            content=r.content,
            is_verified_purchase=r.is_verified_purchase,
            reported_roi=r.reported_roi,
            usage_days=r.usage_days,
            helpful_votes=r.helpful_votes,
            created_at=r.created_at,
        )
        for r in reviews
    ]


@router.post("/{template_slug}/reviews", response_model=ReviewResponse)
async def create_review(
    template_slug: str,
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a review for a template"""
    if review_data.rating < 1 or review_data.rating > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rating must be between 1 and 5"
        )
    
    result = await db.execute(
        select(Template).where(Template.slug == template_slug)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Check if user has already reviewed
    existing_result = await db.execute(
        select(TemplateReview).where(
            TemplateReview.template_id == template.id,
            TemplateReview.user_id == current_user.id
        )
    )
    if existing_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already reviewed this template"
        )
    
    # Check if verified purchase
    purchase_result = await db.execute(
        select(TemplatePurchase).where(
            TemplatePurchase.template_id == template.id,
            TemplatePurchase.user_id == current_user.id
        )
    )
    is_verified = purchase_result.scalar_one_or_none() is not None
    
    review = TemplateReview(
        id=uuid.uuid4(),
        template_id=template.id,
        user_id=current_user.id,
        rating=review_data.rating,
        title=review_data.title,
        content=review_data.content,
        is_verified_purchase=is_verified,
        reported_roi=review_data.reported_roi,
        usage_days=review_data.usage_days,
    )
    
    db.add(review)
    await db.commit()
    await db.refresh(review)
    
    return ReviewResponse(
        id=str(review.id),
        user_id=str(review.user_id),
        username=current_user.username,
        rating=review.rating,
        title=review.title,
        content=review.content,
        is_verified_purchase=review.is_verified_purchase,
        reported_roi=review.reported_roi,
        usage_days=review.usage_days,
        helpful_votes=review.helpful_votes,
        created_at=review.created_at,
    )


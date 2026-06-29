"""Payment endpoints — Stripe checkout and webhook handling."""
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from config import get_settings
from dependencies import get_current_user, get_db, get_pagination, PaginationParams
from models import Payment, User
from schemas import CheckoutRequest, PaymentListResponse, PaymentResponse, PaginationMeta, SubscriptionTier

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/payments", tags=["payments"])

TIER_PRICES_CENTS: dict[str, int] = {
    SubscriptionTier.FREE: 0,
    SubscriptionTier.PRO: 999,
    SubscriptionTier.PRO_PLUS: 2499,
    SubscriptionTier.PROFESSIONAL: 9999,
}


@router.post("/checkout")
async def create_checkout(
    body: CheckoutRequest,
    current_user: User = Depends(get_current_user),
) -> dict:
    """Create a Stripe Checkout session for the requested subscription tier."""
    settings = get_settings()

    if not settings.STRIPE_SECRET_KEY or settings.STRIPE_SECRET_KEY.startswith("your_"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payments not configured yet",
        )

    import stripe  # lazy import
    stripe.api_key = settings.STRIPE_SECRET_KEY

    amount = TIER_PRICES_CENTS.get(body.tier)
    if amount is None or amount == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or free tier selected")

    mode = "subscription" if body.billing_period == "monthly" else "payment"
    checkout_session = stripe.checkout.Session.create(
        customer_email=current_user.email,
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": f"AI Astrology — {body.tier.value.replace('_', ' ').title()}"},
                "unit_amount": amount,
                **({"recurring": {"interval": "month"}} if mode == "subscription" else {}),
            },
            "quantity": 1,
        }],
        mode=mode,
        success_url=f"{settings.FRONTEND_URL}/dashboard?payment=success",
        cancel_url=f"{settings.FRONTEND_URL}/pricing?payment=cancelled",
    )

    return {"session_id": checkout_session.id, "checkout_url": checkout_session.url}


@router.get("", response_model=PaymentListResponse)
async def list_payments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    pagination: PaginationParams = Depends(get_pagination),
) -> PaymentListResponse:
    """List the current user's payment history."""
    total = (
        db.query(Payment)
        .filter(Payment.user_id == current_user.id, Payment.deleted_at.is_(None))
        .count()
    )
    items = (
        db.query(Payment)
        .filter(Payment.user_id == current_user.id, Payment.deleted_at.is_(None))
        .order_by(Payment.created_at.desc())
        .offset(pagination.offset)
        .limit(pagination.limit)
        .all()
    )
    return PaymentListResponse(
        data=items,
        pagination=PaginationMeta(
            page=pagination.page,
            limit=pagination.limit,
            total=total,
            pages=max(1, (total + pagination.limit - 1) // pagination.limit),
        ),
    )


@router.post("/webhook", include_in_schema=False)
async def stripe_webhook(request: Request, db: Session = Depends(get_db)) -> dict:
    """Handle Stripe webhook events (charge.succeeded, etc.)."""
    import stripe  # lazy import

    settings = get_settings()
    stripe.api_key = settings.STRIPE_SECRET_KEY

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Stripe signature")
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payload")

    if event["type"] == "charge.succeeded":
        charge = event["data"]["object"]
        logger.info("Charge succeeded: %s", charge.get("id"))
        # TODO: find user by email and create Payment record

    elif event["type"] == "customer.subscription.updated":
        sub = event["data"]["object"]
        logger.info("Subscription updated: %s status=%s", sub.get("id"), sub.get("status"))
        # TODO: update user subscription_tier in DB

    return {"status": "received"}

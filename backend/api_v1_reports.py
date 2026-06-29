"""PDF report endpoints — generate and export chart PDFs."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from config import get_settings
from dependencies import get_current_user, get_db
from models import Interpretation, NatalChart, PDFReport, User
from schemas import PDFListResponse, PDFReportResponse
from services_pdf import generate_report, upload_to_supabase

router = APIRouter(prefix="/charts", tags=["reports"])


@router.post(
    "/{chart_id}/export-pdf",
    response_model=PDFReportResponse,
    status_code=status.HTTP_201_CREATED,
)
async def export_pdf(
    chart_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PDFReportResponse:
    """Generate a PDF report for the chart and upload it to Supabase Storage."""
    settings = get_settings()

    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart or chart.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart not found")

    latest_interp = (
        db.query(Interpretation)
        .filter(Interpretation.chart_id == chart.id, Interpretation.deleted_at.is_(None))
        .order_by(Interpretation.created_at.desc())
        .first()
    )

    pdf_buffer = generate_report(
        chart_data={
            "birth_data": {
                "date": str(chart.calculated_at.date()),
                "time": str(chart.calculated_at.time()),
                "timezone": "UTC",
                "city": "",
                "coordinates": "",
            },
            "planet_data": chart.planet_data or {},
        },
        interpretation_text=latest_interp.interpretation_text if latest_interp else None,
        user_name=current_user.name,
    )

    file_url = upload_to_supabase(
        pdf_buffer=pdf_buffer,
        chart_id=str(chart.id),
        user_id=str(current_user.id),
        supabase_url=settings.SUPABASE_URL,
        supabase_key=settings.SUPABASE_KEY,
        bucket=settings.SUPABASE_BUCKET_NAME,
    )

    size = pdf_buffer.getbuffer().nbytes
    report = PDFReport(
        chart_id=chart.id,
        file_path=f"pdfs/{current_user.id}/{chart.id}.pdf",
        file_size=size,
        download_url=file_url,  # None if Supabase not configured
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return report


@router.get("/{chart_id}/reports", response_model=PDFListResponse)
async def list_reports(
    chart_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PDFListResponse:
    """List PDF reports for a chart."""
    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart or chart.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart not found")

    from schemas import PaginationMeta
    items = (
        db.query(PDFReport)
        .filter(PDFReport.chart_id == chart_id, PDFReport.deleted_at.is_(None))
        .order_by(PDFReport.created_at.desc())
        .all()
    )
    return PDFListResponse(
        data=items,
        pagination=PaginationMeta(page=1, limit=100, total=len(items), pages=1),
    )

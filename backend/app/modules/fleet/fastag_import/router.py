import logging
from datetime import date
from typing import Any, Awaitable, List, Optional, TypeVar

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import (
    ensure_record_office_access,
    get_current_office,
    get_current_user,
    require_permission,
    resolve_office_scope,
    resolve_write_office_id,
)
from app.core.errors import AppException
from app.tenant_db.models import (
    Branch,
    FastagAuditLog,
    FastagImportBatch,
    FastagIssuerAccount,
    FastagParserProfile,
    User,
)
from app.tenant_db.session import get_tenant_db
from app.modules.fleet.fastag_import import accounting, reports, schemas, service

logger = logging.getLogger(__name__)
T = TypeVar("T")

router = APIRouter(prefix="/fastag-import", tags=["FASTag Import & Reconciliation"])


async def _run_safe(db: AsyncSession, action_label: str, coro: Awaitable[T]) -> T:
    try:
        return await coro
    except (AppException, HTTPException):
        raise
    except Exception as exc:
        logger.exception("FASTag import %s failed: %s", action_label, exc)
        try:
            await db.rollback()
        except Exception:
            pass
        raise AppException(
            status_code=500,
            error_code="FASTAG_REQUEST_FAILED",
            message=f"Could not {action_label}. Please try again or contact support.",
        )


@router.get("/issuer-accounts", response_model=List[schemas.FastagIssuerAccountResponse])
async def list_issuer_accounts(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_expense", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await _run_safe(db, "load FASTag issuer accounts", service.list_issuer_accounts(db, office_id))


@router.post("/issuer-accounts", response_model=schemas.FastagIssuerAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_issuer_account(
    data: schemas.FastagIssuerAccountCreate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)

    async def _do() -> schemas.FastagIssuerAccountResponse:
        res = await service.create_issuer_account(db, data, office_id, user=current_user)
        await db.commit()
        return res

    return await _run_safe(db, "save FASTag issuer account", _do())


@router.put("/issuer-accounts/{account_id}", response_model=schemas.FastagIssuerAccountResponse)
async def update_issuer_account(
    account_id: int,
    data: schemas.FastagIssuerAccountUpdate,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    ia = await db.get(FastagIssuerAccount, account_id)
    if not ia:
        raise AppException(status_code=404, error_code="ISSUER_ACCOUNT_NOT_FOUND", message="Issuer account not found.")
    ensure_record_office_access(ia.issuing_office_id, current_office, current_user)

    async def _do() -> schemas.FastagIssuerAccountResponse:
        res = await service.update_issuer_account(db, ia, data, user=current_user)
        await db.commit()
        return res

    return await _run_safe(db, "update FASTag issuer account", _do())


@router.get("/parser-profiles", response_model=List[schemas.FastagParserProfileResponse])
async def list_parser_profiles(
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_expense", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)

    async def _do() -> List[schemas.FastagParserProfileResponse]:
        await service.ensure_builtin_profiles(db)
        await db.commit()
        stmt = select(FastagParserProfile).where(FastagParserProfile.is_active == True)
        profiles = (await db.execute(stmt.order_by(FastagParserProfile.id))).scalars().all()
        out = []
        for p in profiles:
            if office_id is not None and p.issuing_office_id not in (None, office_id):
                continue
            out.append(schemas.FastagParserProfileResponse(
                id=p.id,
                issuer_account_id=p.issuer_account_id,
                name=p.name,
                issuer_name=p.issuer_name,
                version=p.version,
                header_fingerprint=p.header_fingerprint,
                header_row_index=p.header_row_index,
                file_type=p.file_type,
                date_format=p.date_format,
                amount_style=p.amount_style,
                column_mapping=p.column_mapping or {},
                is_builtin=bool(p.is_builtin),
                is_active=bool(p.is_active),
            ))
        return out

    return await _run_safe(db, "load statement formats", _do())


@router.post("/upload", response_model=schemas.FastagImportBatchResponse)
async def upload_fastag_statement(
    issuer_account_id: Optional[int] = Form(None),
    password: Optional[str] = Form(None),
    issuing_office_id: Optional[int] = Form(None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    if issuer_account_id is not None:
        ia = await db.get(FastagIssuerAccount, issuer_account_id)
        if not ia:
            raise AppException(status_code=404, error_code="ISSUER_ACCOUNT_NOT_FOUND", message="Selected FASTag issuer account not found.")
        ensure_record_office_access(ia.issuing_office_id, current_office, current_user)
        office_id = ia.issuing_office_id if ia.issuing_office_id is not None else resolve_write_office_id(current_office, issuing_office_id, current_user)
    else:
        office_id = resolve_write_office_id(current_office, issuing_office_id, current_user)
    content = await file.read()

    async def _do() -> schemas.FastagImportBatchResponse:
        res = await service.upload_and_parse_statement(
            session=db,
            issuer_account_id=issuer_account_id,
            file_name=file.filename or "statement.xlsx",
            content=content,
            office_id=office_id,
            password=password,
            user=current_user,
        )
        await db.commit()
        return res

    return await _run_safe(db, "read the uploaded FASTag statement", _do())


@router.post("/upload-pdf-draft", response_model=schemas.FastagImportBatchResponse)
async def upload_pdf_draft_statement(
    data: schemas.FastagPdfDraftUploadRequest,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    if data.issuer_account_id is not None:
        ia = await db.get(FastagIssuerAccount, data.issuer_account_id)
        if not ia:
            raise AppException(status_code=404, error_code="ISSUER_ACCOUNT_NOT_FOUND", message="Selected FASTag issuer account not found.")
        ensure_record_office_access(ia.issuing_office_id, current_office, current_user)
        office_id = ia.issuing_office_id if ia.issuing_office_id is not None else resolve_write_office_id(current_office, data.issuing_office_id, current_user)
    else:
        office_id = resolve_write_office_id(current_office, data.issuing_office_id, current_user)

    async def _do() -> schemas.FastagImportBatchResponse:
        res = await service.upload_pdf_draft_rows(db, data, office_id, user=current_user)
        await db.commit()
        return res

    return await _run_safe(db, "load PDF statement rows", _do())


@router.get("/batches", response_model=List[schemas.FastagImportBatchResponse])
async def list_import_batches(
    issuer_account_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_expense", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)

    async def _do() -> List[schemas.FastagImportBatchResponse]:
        stmt = select(FastagImportBatch)
        if office_id is not None:
            stmt = stmt.where(FastagImportBatch.issuing_office_id == office_id)
        if issuer_account_id:
            stmt = stmt.where(FastagImportBatch.issuer_account_id == issuer_account_id)
        if status_filter:
            stmt = stmt.where(FastagImportBatch.status == status_filter)
        batches = (await db.execute(stmt.order_by(desc(FastagImportBatch.id)))).scalars().all()
        return [await service.serialize_batch(db, b, include_rows=False) for b in batches]

    return await _run_safe(db, "load import batches", _do())


@router.get("/batches/{batch_id}", response_model=schemas.FastagImportBatchResponse)
async def get_import_batch_detail(
    batch_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_expense", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    batch = await db.get(FastagImportBatch, batch_id)
    if not batch:
        raise AppException(status_code=404, error_code="BATCH_NOT_FOUND", message="Import batch not found.")
    ensure_record_office_access(batch.issuing_office_id, current_office, current_user)
    return await _run_safe(db, "load import batch details", service.serialize_batch(db, batch, include_rows=True))


@router.post("/batches/{batch_id}/mapping", response_model=schemas.FastagImportBatchResponse)
async def save_mapping_and_reparse_batch(
    batch_id: int,
    mapping_input: schemas.FastagParserProfileMappingInput,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_parser_profile", "edit")),
    db: AsyncSession = Depends(get_tenant_db),
):
    batch = await db.get(FastagImportBatch, batch_id)
    if not batch:
        raise AppException(status_code=404, error_code="BATCH_NOT_FOUND", message="Import batch not found.")
    ensure_record_office_access(batch.issuing_office_id, current_office, current_user)

    async def _do() -> schemas.FastagImportBatchResponse:
        res = await service.apply_mapping_and_reparse(db, batch, mapping_input, user=current_user)
        await db.commit()
        return res

    return await _run_safe(db, "apply column mapping", _do())


@router.post("/batches/{batch_id}/review", response_model=schemas.FastagImportBatchResponse)
async def resolve_batch_review_queue(
    batch_id: int,
    req: schemas.FastagResolveReviewRequest,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    batch = await db.get(FastagImportBatch, batch_id)
    if not batch:
        raise AppException(status_code=404, error_code="BATCH_NOT_FOUND", message="Import batch not found.")
    ensure_record_office_access(batch.issuing_office_id, current_office, current_user)

    async def _do() -> schemas.FastagImportBatchResponse:
        await accounting.apply_review_decisions(db, batch, req.decisions, user=current_user)
        await db.refresh(batch, attribute_names=["rows"])
        res = await service.serialize_batch(db, batch, include_rows=True)
        await db.commit()
        return res

    return await _run_safe(db, "save review answers", _do())


@router.post("/batches/{batch_id}/post", response_model=schemas.FastagImportBatchResponse)
async def post_batch_entries(
    batch_id: int,
    req: schemas.FastagPostBatchRequest,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    batch = await db.get(FastagImportBatch, batch_id)
    if not batch:
        raise AppException(status_code=404, error_code="BATCH_NOT_FOUND", message="Import batch not found.")
    ensure_record_office_access(batch.issuing_office_id, current_office, current_user)

    async def _do() -> schemas.FastagImportBatchResponse:
        await accounting.post_import_batch(db, batch, req.decisions, req.confirm_pdf_preview, user=current_user)
        await db.refresh(batch, attribute_names=["rows"])
        res = await service.serialize_batch(db, batch, include_rows=True)
        await db.commit()
        return res

    return await _run_safe(db, "post FASTag entries to ledgers", _do())


@router.post("/batches/{batch_id}/undo", response_model=schemas.FastagImportBatchResponse)
async def undo_posted_batch(
    batch_id: int,
    req: schemas.FastagUndoBatchRequest,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import_undo", "delete")),
    db: AsyncSession = Depends(get_tenant_db),
):
    batch = await db.get(FastagImportBatch, batch_id)
    if not batch:
        raise AppException(status_code=404, error_code="BATCH_NOT_FOUND", message="Import batch not found.")
    ensure_record_office_access(batch.issuing_office_id, current_office, current_user)

    async def _do() -> schemas.FastagImportBatchResponse:
        await accounting.undo_import_batch(db, batch, req.reason, user=current_user)
        await db.refresh(batch, attribute_names=["rows"])
        res = await service.serialize_batch(db, batch, include_rows=True)
        await db.commit()
        return res

    return await _run_safe(db, "reverse the posted FASTag batch", _do())


@router.delete("/batches/{batch_id}", status_code=status.HTTP_204_NO_CONTENT)
async def discard_unposted_batch(
    batch_id: int,
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_import", "create")),
    db: AsyncSession = Depends(get_tenant_db),
):
    batch = await db.get(FastagImportBatch, batch_id)
    if not batch:
        raise AppException(status_code=404, error_code="BATCH_NOT_FOUND", message="Import batch not found.")
    ensure_record_office_access(batch.issuing_office_id, current_office, current_user)

    async def _do() -> Response:
        await accounting.discard_import_batch(db, batch, user=current_user)
        await db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return await _run_safe(db, "discard unposted preview batch", _do())


@router.get("/reports/overview")
async def get_fastag_reports_overview(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    vehicle_number: Optional[str] = Query(None),
    issuer_account_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_expense", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)
    return await _run_safe(
        db,
        "load FASTag reports",
        reports.get_fastag_reports_overview(
            db,
            office_id=office_id,
            date_from=date_from,
            date_to=date_to,
            vehicle_number=vehicle_number,
            issuer_account_id=issuer_account_id,
        ),
    )


@router.get("/reports/export")
async def export_fastag_report(
    section: str = Query("vehicle_tolls"),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_expense", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)

    async def _do() -> Response:
        overview = await reports.get_fastag_reports_overview(db, office_id=office_id, date_from=date_from, date_to=date_to)
        rows = overview.get(section)
        if not isinstance(rows, list):
            rows = []
        csv_bytes = reports.export_report_to_csv_bytes(rows)
        return Response(
            content=csv_bytes,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="fastag_{section}.csv"'},
        )

    return await _run_safe(db, "export FASTag report", _do())


@router.get("/audit-logs")
async def list_fastag_audit_logs(
    entity_type: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    current_office: Optional[Branch] = Depends(get_current_office),
    _perm: User = Depends(require_permission("fleet", "fastag_expense", "view")),
    db: AsyncSession = Depends(get_tenant_db),
):
    office_id = resolve_office_scope(current_office, current_user)

    async def _do() -> List[dict]:
        stmt = select(FastagAuditLog)
        if office_id is not None:
            stmt = stmt.where(FastagAuditLog.issuing_office_id == office_id)
        if entity_type:
            stmt = stmt.where(FastagAuditLog.entity_type == entity_type)
        logs = (await db.execute(stmt.order_by(desc(FastagAuditLog.id)).limit(limit))).scalars().all()
        return [
            {
                "id": l.id,
                "entity_type": l.entity_type,
                "entity_id": l.entity_id,
                "action": l.action,
                "user_name": l.user_name,
                "notes": l.notes,
                "before_state": l.before_state,
                "after_state": l.after_state,
                "created_at": l.created_at,
            }
            for l in logs
        ]

    return await _run_safe(db, "load FASTag activity logs", _do())

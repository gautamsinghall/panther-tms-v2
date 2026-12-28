from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import desc, inspect, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException
import app.tenant_db.models as models
from app.modules.fleet.trip_service import _allocate_trip_number, _existing_fk
from app.modules.fleet.fastag_import import accounting, matcher, parser, reports, schemas


def _serialize_row(r: models.FastagImportRow) -> schemas.FastagImportRowResponse:
    return schemas.FastagImportRowResponse(
        id=r.id,
        row_number=r.row_number,
        txn_datetime=r.txn_datetime,
        txn_date=r.txn_date,
        vehicle_no_raw=r.vehicle_no_raw,
        vehicle_no_norm=r.vehicle_no_norm,
        tag_id=r.tag_id,
        plaza_code=r.plaza_code,
        plaza_name=r.plaza_name,
        activity=r.activity,
        description=r.description,
        txn_id=r.txn_id,
        row_type=r.row_type,
        sub_type=r.sub_type,
        dr_cr=r.dr_cr,
        amount=Decimal(str(r.amount or "0.00")),
        running_balance=Decimal(str(r.running_balance)) if r.running_balance is not None else None,
        balance_chain_valid=r.balance_chain_valid,
        balance_chain_error=r.balance_chain_error,
        company_vehicle_id=r.company_vehicle_id,
        matched_vehicle_number=r.company_vehicle.vehicle_number if getattr(r, "company_vehicle", None) else None,
        lr_id=r.lr_id,
        matched_lr_number=r.lr.lr_number if getattr(r, "lr", None) else None,
        own_truck_challan_id=r.own_truck_challan_id,
        trip_match_status=r.trip_match_status,
        candidate_trip_ids=r.candidate_trip_ids,
        recharge_source=r.recharge_source,
        company_bank_account_id=r.company_bank_account_id,
        bank_statement_line_id=r.bank_statement_line_id,
        employee_id=r.employee_id,
        employee_name=r.employee.name if getattr(r, "employee", None) else None,
        driver_id=r.driver_id,
        driver_name=r.driver.name if getattr(r, "driver", None) else None,
        proof_attachment=r.proof_attachment,
        needs_review=bool(r.needs_review),
        review_question=r.review_question,
        review_resolved=bool(r.review_resolved),
        review_resolution=r.review_resolution,
        status=r.status,
        duplicate_of_row_id=r.duplicate_of_row_id,
        alert_flags=list(r.alert_flags or []),
        voucher_id=r.voucher_id,
        voucher_number=r.voucher.voucher_number if getattr(r, "voucher", None) else None,
        fastag_expense_id=r.fastag_expense_id,
        suspense_cleared=bool(r.suspense_cleared),
    )


async def serialize_batch(
    session: AsyncSession,
    b: models.FastagImportBatch,
    include_rows: bool = True,
    detected_headers: Optional[List[str]] = None,
    sample_raw_rows: Optional[List[List[Any]]] = None,
    suggested_mapping: Optional[Dict[str, str]] = None,
) -> schemas.FastagImportBatchResponse:
    ia = getattr(b, "issuer_account", None) or await session.get(models.FastagIssuerAccount, b.issuer_account_id)
    prof = getattr(b, "parser_profile", None)
    wallet_after = None
    if ia:
        w_sum = await reports.get_issuer_account_wallet_summary(session, ia)
        wallet_after = w_sum["ledger_balance"]

    if include_rows and "rows" in inspect(b).unloaded:
        await session.refresh(b, attribute_names=["rows"])
    rows_list = list(b.rows or []) if "rows" not in inspect(b).unloaded else []

    adj_cr_rows = 0
    adj_cr_tot = Decimal("0.00")
    adj_dr_rows = 0
    adj_dr_tot = Decimal("0.00")
    for r in rows_list:
        if r.status in ("DUPLICATE_SKIPPED", "ZERO_SKIPPED"):
            continue
        if r.row_type not in ("TOLL", "RECHARGE", "REFUND"):
            amt = Decimal(str(r.amount or "0.00"))
            if r.dr_cr == "CR":
                adj_cr_rows += 1
                adj_cr_tot += amt
            else:
                adj_dr_rows += 1
                adj_dr_tot += amt
    parsed_cr = Decimal(str(b.parsed_cr_total or "0.00"))
    parsed_dr = Decimal(str(b.parsed_dr_total or "0.00"))

    return schemas.FastagImportBatchResponse(
        id=b.id,
        batch_number=b.batch_number,
        issuing_office_id=b.issuing_office_id,
        issuer_account_id=b.issuer_account_id,
        issuer_account_label=ia.account_label if ia else None,
        issuer_name=ia.issuer_name if ia else None,
        wallet_mode=ia.wallet_mode if ia else None,
        parser_profile_id=b.parser_profile_id,
        parser_profile_name=prof.name if prof else None,
        file_name=b.file_name,
        file_type=b.file_type,
        file_size_bytes=b.file_size_bytes,
        is_pdf=bool(b.is_pdf),
        is_scanned_pdf=bool(b.is_scanned_pdf),
        requires_preview_confirmation=bool(b.requires_preview_confirmation),
        preview_confirmed=bool(b.preview_confirmed),
        status=b.status,
        opening_balance=Decimal(str(b.opening_balance)) if b.opening_balance is not None else None,
        closing_balance=Decimal(str(b.closing_balance)) if b.closing_balance is not None else None,
        expected_closing_balance=Decimal(str(b.expected_closing_balance)) if b.expected_closing_balance is not None else None,
        footer_cr_total=Decimal(str(b.footer_cr_total)) if b.footer_cr_total is not None else None,
        footer_dr_total=Decimal(str(b.footer_dr_total)) if b.footer_dr_total is not None else None,
        parsed_cr_total=parsed_cr,
        parsed_dr_total=parsed_dr,
        total_rows=b.total_rows,
        toll_rows=b.toll_rows,
        toll_total=Decimal(str(b.toll_total or "0.00")),
        recharge_rows=b.recharge_rows,
        recharge_total=Decimal(str(b.recharge_total or "0.00")),
        refund_rows=b.refund_rows,
        refund_total=Decimal(str(b.refund_total or "0.00")),
        fee_rows=b.fee_rows,
        fee_total=Decimal(str(b.fee_total or "0.00")),
        other_rows=b.other_rows,
        adjustment_cr_rows=adj_cr_rows,
        adjustment_cr_total=adj_cr_tot.quantize(Decimal("0.01")),
        adjustment_dr_rows=adj_dr_rows,
        adjustment_dr_total=adj_dr_tot.quantize(Decimal("0.01")),
        statement_net_total=(parsed_cr - parsed_dr).quantize(Decimal("0.01")),
        duplicate_skipped_count=b.duplicate_skipped_count,
        zero_amount_skipped_count=b.zero_amount_skipped_count,
        posted_count=b.posted_count,
        review_pending_count=b.review_pending_count,
        unknown_vehicle_count=b.unknown_vehicle_count,
        unassigned_trip_count=b.unassigned_trip_count,
        reconciliation_passed=bool(b.reconciliation_passed),
        reconciliation_diff=Decimal(str(b.reconciliation_diff or "0.00")),
        reconciliation_message=b.reconciliation_message,
        error_message=b.error_message,
        uploaded_by_name=b.uploaded_by_name,
        posted_at=b.posted_at,
        undone_at=b.undone_at,
        undo_reason=b.undo_reason,
        created_at=b.created_at,
        detected_headers=detected_headers or [],
        sample_raw_rows=sample_raw_rows or [],
        suggested_mapping=suggested_mapping or {},
        wallet_balance_after=wallet_after,
        rows=[_serialize_row(r) for r in rows_list] if include_rows else [],
    )


async def ensure_builtin_profiles(session: AsyncSession, office_id: Optional[int] = None) -> models.FastagParserProfile:
    fp = parser.ICICI_FINGERPRINT
    existing = (await session.execute(
        select(models.FastagParserProfile).where(
            models.FastagParserProfile.header_fingerprint == fp,
            models.FastagParserProfile.is_builtin == True,
        )
    )).scalars().first()
    if existing:
        return existing
    prof = models.FastagParserProfile(
        issuing_office_id=None,
        name=parser.BUILTIN_ICICI_PROFILE["name"],
        issuer_name=parser.BUILTIN_ICICI_PROFILE["issuer_name"],
        version=1,
        header_fingerprint=fp,
        header_row_index=0,
        file_type="EXCEL",
        date_format=parser.BUILTIN_ICICI_PROFILE["date_format"],
        amount_style=parser.BUILTIN_ICICI_PROFILE["amount_style"],
        column_mapping=parser.BUILTIN_ICICI_PROFILE["column_mapping"],
        footer_keywords=parser.BUILTIN_ICICI_PROFILE["footer_keywords"],
        is_builtin=True,
        is_active=True,
    )
    session.add(prof)
    await session.flush()
    return prof


async def create_issuer_account(
    session: AsyncSession,
    data: schemas.FastagIssuerAccountCreate,
    office_id: Optional[int],
    user: Optional[models.User] = None,
) -> schemas.FastagIssuerAccountResponse:
    eff_office_id = await _existing_fk(session, models.Branch, data.issuing_office_id or office_id)
    wallet_mode = (data.wallet_mode or "SHARED_POOL").upper()
    if wallet_mode not in ("SHARED_POOL", "PER_VEHICLE"):
        raise AppException(status_code=400, error_code="INVALID_WALLET_MODE", message="Wallet mode must be SHARED_POOL or PER_VEHICLE.")

    ia = models.FastagIssuerAccount(
        issuing_office_id=eff_office_id,
        issuer_name=data.issuer_name.strip(),
        account_label=data.account_label.strip(),
        account_identifier=data.account_identifier.strip() if data.account_identifier else None,
        wallet_mode=wallet_mode,
        wallet_account_id=data.wallet_account_id,
        low_balance_threshold=Decimal(str(data.low_balance_threshold or "0.00")),
        is_active=True,
        created_by_id=user.id if user else None,
    )
    session.add(ia)
    await session.flush()
    if wallet_mode == "SHARED_POOL":
        acc = await accounting.ensure_shared_wallet_account(session, ia)
        if data.opening_balance is not None and Decimal(str(data.opening_balance)) != Decimal("0.00"):
            acc.opening_balance = abs(Decimal(str(data.opening_balance))).quantize(Decimal("0.01"))
            ob_type = (data.opening_balance_type or "DR").upper()
            acc.opening_balance_type = ob_type if ob_type in ("DR", "CR") else "DR"
            await session.flush()
    await accounting.record_audit(session, eff_office_id, "ISSUER_ACCOUNT", ia.id, "CREATE_ISSUER_ACCOUNT", user, after_state={"label": ia.account_label, "mode": ia.wallet_mode})
    await session.flush()
    return await get_issuer_account_response(session, ia)


async def get_issuer_account_response(session: AsyncSession, ia: models.FastagIssuerAccount) -> schemas.FastagIssuerAccountResponse:
    w_sum = await reports.get_issuer_account_wallet_summary(session, ia)
    return schemas.FastagIssuerAccountResponse(
        id=ia.id,
        issuing_office_id=ia.issuing_office_id,
        issuer_name=ia.issuer_name,
        account_label=ia.account_label,
        account_identifier=ia.account_identifier,
        wallet_mode=ia.wallet_mode,
        wallet_account_id=ia.wallet_account_id,
        wallet_account_name=ia.wallet_account.name if getattr(ia, "wallet_account", None) else None,
        low_balance_threshold=Decimal(str(ia.low_balance_threshold or "0.00")),
        opening_balance=w_sum["opening_balance"],
        opening_balance_type=w_sum["opening_balance_type"],
        is_low_balance=w_sum["is_low_balance"],
        ledger_balance=w_sum["ledger_balance"],
        last_statement_closing_balance=Decimal(str(ia.last_statement_closing_balance)) if ia.last_statement_closing_balance is not None else None,
        last_statement_date=ia.last_statement_date,
        is_active=ia.is_active,
        vehicle_wallet_balances=w_sum["vehicle_wallet_balances"],
    )


async def list_issuer_accounts(session: AsyncSession, office_id: Optional[int]) -> List[schemas.FastagIssuerAccountResponse]:
    stmt = select(models.FastagIssuerAccount).where(models.FastagIssuerAccount.is_active == True)
    if office_id is not None:
        stmt = stmt.where(models.FastagIssuerAccount.issuing_office_id == office_id)
    rows = (await session.execute(stmt.order_by(models.FastagIssuerAccount.id))).scalars().all()
    return [await get_issuer_account_response(session, ia) for ia in rows]


async def update_issuer_account(
    session: AsyncSession,
    ia: models.FastagIssuerAccount,
    data: schemas.FastagIssuerAccountUpdate,
    user: Optional[models.User] = None,
) -> schemas.FastagIssuerAccountResponse:
    for fld in ("issuer_name", "account_label", "account_identifier", "wallet_mode", "wallet_account_id", "low_balance_threshold", "is_active"):
        v = getattr(data, fld, None)
        if v is not None:
            setattr(ia, fld, v)
    if ia.wallet_mode == "SHARED_POOL":
        acc = await accounting.ensure_shared_wallet_account(session, ia)
        if data.opening_balance is not None:
            acc.opening_balance = abs(Decimal(str(data.opening_balance))).quantize(Decimal("0.01"))
        if data.opening_balance_type is not None and data.opening_balance_type.upper() in ("DR", "CR"):
            acc.opening_balance_type = data.opening_balance_type.upper()
    await accounting.record_audit(session, ia.issuing_office_id, "ISSUER_ACCOUNT", ia.id, "UPDATE_ISSUER_ACCOUNT", user)
    await session.flush()
    return await get_issuer_account_response(session, ia)


async def _populate_batch_from_parse(
    session: AsyncSession,
    batch: models.FastagImportBatch,
    issuer_acc: models.FastagIssuerAccount,
    res: parser.StatementParseResult,
) -> schemas.FastagImportBatchResponse:
    # Clear existing draft rows if re-parsing after mapping (explicit query avoids async lazy-load on new batch)
    existing_rows = (
        await session.execute(select(models.FastagImportRow).where(models.FastagImportRow.batch_id == batch.id))
    ).scalars().all()
    if existing_rows:
        for old_r in existing_rows:
            await session.delete(old_r)
        await session.flush()

    if res.error_code == "ACCOUNT_MISMATCH":
        batch.status = "REJECTED"
        batch.reconciliation_passed = False
        batch.error_message = res.error_message
        await session.flush()
        raise AppException(status_code=400, error_code="ACCOUNT_MISMATCH", message=res.error_message or "Account mismatch.")

    if res.matched_profile_source == "NEEDS_MAPPING":
        batch.status = "NEEDS_MAPPING"
        batch.is_pdf = res.is_pdf
        batch.is_scanned_pdf = res.is_scanned_pdf
        batch.requires_preview_confirmation = res.requires_preview_confirmation
        batch.reconciliation_passed = False
        batch.reconciliation_message = res.reconciliation_message
        await session.flush()
        return await serialize_batch(
            session, batch, include_rows=False,
            detected_headers=res.headers,
            sample_raw_rows=res.sample_raw_rows,
            suggested_mapping=res.suggested_mapping,
        )

    matched = await matcher.match_batch_rows(session, issuer_acc.id, batch.issuing_office_id, res.rows)

    toll_cnt = 0
    toll_tot = Decimal("0.00")
    rech_cnt = 0
    rech_tot = Decimal("0.00")
    ref_cnt = 0
    ref_tot = Decimal("0.00")
    fee_cnt = 0
    fee_tot = Decimal("0.00")
    other_cnt = 0
    dup_cnt = 0
    zero_cnt = 0
    rev_cnt = 0
    unk_veh_cnt = 0
    unass_trip_cnt = 0

    for item in matched:
        pr: parser.ParsedStatementRow = item["parsed"]
        st = item["status"]
        if st == "DUPLICATE_SKIPPED":
            dup_cnt += 1
        elif st == "ZERO_SKIPPED":
            zero_cnt += 1
        else:
            if pr.row_type == "TOLL":
                toll_cnt += 1
                toll_tot += pr.amount
                if not item["lr_id"]:
                    unass_trip_cnt += 1
            elif pr.row_type == "RECHARGE":
                rech_cnt += 1
                rech_tot += pr.amount
            elif pr.row_type == "REFUND":
                ref_cnt += 1
                ref_tot += pr.amount
            elif pr.row_type == "FEE":
                fee_cnt += 1
                fee_tot += pr.amount
            else:
                other_cnt += 1

            if (item["veh_norm"] or pr.tag_id) and not item["company_vehicle_id"] and pr.row_type in ("TOLL", "REFUND"):
                unk_veh_cnt += 1
            if item["needs_review"]:
                rev_cnt += 1

        row_obj = models.FastagImportRow(
            batch_id=batch.id,
            issuing_office_id=batch.issuing_office_id,
            issuer_account_id=issuer_acc.id,
            row_number=pr.row_number,
            txn_datetime=pr.txn_datetime,
            txn_date=item["txn_date"],
            processed_datetime=pr.processed_datetime,
            vehicle_no_raw=pr.vehicle_no_raw[:60] if pr.vehicle_no_raw else None,
            vehicle_no_norm=item["veh_norm"][:30] if item["veh_norm"] else None,
            tag_id=pr.tag_id[:80] if pr.tag_id else None,
            plaza_code=pr.plaza_code[:60] if pr.plaza_code else None,
            plaza_name=pr.plaza_name[:200] if pr.plaza_name else None,
            activity=pr.activity[:120] if pr.activity else None,
            description=pr.description,
            txn_id=pr.txn_id[:120] if pr.txn_id else None,
            fallback_hash=item["fallback_hash"],
            dedup_key=item["dedup_key"][:180],
            active_dedup_token=None,
            row_type=pr.row_type,
            sub_type=pr.sub_type,
            dr_cr=pr.dr_cr,
            amount=pr.amount,
            running_balance=pr.running_balance,
            balance_chain_valid=pr.balance_chain_valid,
            balance_chain_error=pr.balance_chain_error,
            raw_row=pr.raw_row,
            company_vehicle_id=item["company_vehicle_id"],
            lr_id=item["lr_id"],
            own_truck_challan_id=item["own_truck_challan_id"],
            trip_match_status=item["trip_match_status"],
            candidate_trip_ids=item["candidate_trips"],
            recharge_source=item["recharge_source"],
            company_bank_account_id=item["company_bank_account_id"],
            bank_statement_line_id=item["bank_statement_line_id"],
            employee_id=item["employee_id"],
            driver_id=item["driver_id"],
            payer_alias_key=item["payer_alias_key"],
            needs_review=item["needs_review"],
            review_question=item["review_question"],
            review_resolved=not item["needs_review"],
            review_resolution=item["review_resolution"],
            status=st,
            duplicate_of_row_id=item["duplicate_of_row_id"],
            alert_flags=item["alert_flags"],
        )
        session.add(row_obj)

    batch.parser_profile_id = res.matched_profile_id
    batch.status = "IN_REVIEW"
    batch.is_pdf = res.is_pdf
    batch.is_scanned_pdf = res.is_scanned_pdf
    batch.requires_preview_confirmation = res.requires_preview_confirmation
    batch.opening_balance = res.opening_balance
    batch.closing_balance = res.closing_balance
    batch.expected_closing_balance = res.expected_closing_balance
    batch.footer_cr_total = res.footer_cr_total
    batch.footer_dr_total = res.footer_dr_total
    batch.parsed_cr_total = res.parsed_cr_total
    batch.parsed_dr_total = res.parsed_dr_total
    batch.total_rows = len(res.rows)
    batch.toll_rows = toll_cnt
    batch.toll_total = toll_tot
    batch.recharge_rows = rech_cnt
    batch.recharge_total = rech_tot
    batch.refund_rows = ref_cnt
    batch.refund_total = ref_tot
    batch.fee_rows = fee_cnt
    batch.fee_total = fee_tot
    batch.other_rows = other_cnt
    batch.duplicate_skipped_count = dup_cnt
    batch.zero_amount_skipped_count = zero_cnt
    batch.reconciliation_passed = res.reconciliation_passed
    batch.reconciliation_diff = res.reconciliation_diff
    batch.reconciliation_message = res.reconciliation_message

    await session.flush()
    await session.refresh(batch, attribute_names=["rows"])
    accounting.recompute_batch_review_counts(batch)
    await session.flush()
    return await serialize_batch(
        session, batch, include_rows=True,
        detected_headers=res.headers,
        sample_raw_rows=res.sample_raw_rows,
        suggested_mapping=res.suggested_mapping,
    )


async def upload_and_parse_statement(
    session: AsyncSession,
    issuer_account_id: int,
    file_name: str,
    content: bytes,
    office_id: Optional[int],
    password: Optional[str] = None,
    user: Optional[models.User] = None,
) -> schemas.FastagImportBatchResponse:
    issuer_acc = await session.get(models.FastagIssuerAccount, issuer_account_id)
    if not issuer_acc:
        raise AppException(status_code=404, error_code="ISSUER_ACCOUNT_NOT_FOUND", message="Selected FASTag issuer account not found.")

    eff_office = issuer_acc.issuing_office_id if issuer_acc.issuing_office_id is not None else office_id
    await ensure_builtin_profiles(session, eff_office)

    prof_stmt = select(models.FastagParserProfile).where(models.FastagParserProfile.is_active == True)
    saved_profiles_orm = (await session.execute(prof_stmt.order_by(desc(models.FastagParserProfile.version)))).scalars().all()
    saved_profiles = [
        {
            "id": p.id,
            "header_fingerprint": p.header_fingerprint,
            "header_row_index": p.header_row_index,
            "date_format": p.date_format,
            "amount_style": p.amount_style,
            "column_mapping": p.column_mapping,
            "footer_keywords": p.footer_keywords,
            "sheet_pattern": p.sheet_pattern,
            "is_active": p.is_active,
        }
        for p in saved_profiles_orm
        if p.issuer_account_id in (None, issuer_acc.id)
    ]

    try:
        res = parser.parse_fastag_statement_file(
            file_name=file_name,
            content=content,
            expected_account_identifier=issuer_acc.account_identifier,
            saved_profiles=saved_profiles,
            password=password,
        )
    except ValueError as exc:
        msg = str(exc)
        if msg == "PDF_PASSWORD_REQUIRED":
            raise AppException(status_code=400, error_code="PASSWORD_REQUIRED", message="This PDF is password-protected. Please enter the file password and upload again.")
        if msg == "PDF_PASSWORD_INVALID":
            raise AppException(status_code=400, error_code="INVALID_PASSWORD", message="Incorrect file password. Nothing stored or posted.")
        raise AppException(status_code=400, error_code="PARSE_ERROR", message=msg)

    batch_no = await _allocate_trip_number(
        session, "FASTAG_IMPORT", None, eff_office, None, "FTI",
        models.FastagImportBatch, models.FastagImportBatch.batch_number,
    )
    batch = models.FastagImportBatch(
        batch_number=batch_no[:50],
        issuing_office_id=eff_office,
        issuer_account_id=issuer_acc.id,
        parser_profile_id=res.matched_profile_id,
        file_name=file_name[:255],
        file_type=res.file_type,
        file_hash=res.file_hash,
        original_file_content=content,
        file_size_bytes=len(content),
        status="IN_REVIEW",
        uploaded_by_id=user.id if user else None,
        uploaded_by_name=(user.full_name or user.email) if user else "System",
    )
    session.add(batch)
    await session.flush()

    resp = await _populate_batch_from_parse(session, batch, issuer_acc, res)
    await accounting.record_audit(
        session, eff_office, "IMPORT_BATCH", batch.id, "UPLOAD_STATEMENT", user,
        after_state={"file_name": file_name, "file_hash": res.file_hash, "status": batch.status, "total_rows": batch.total_rows},
    )
    await session.flush()
    return resp


async def upload_pdf_draft_rows(
    session: AsyncSession,
    data: schemas.FastagPdfDraftUploadRequest,
    office_id: Optional[int],
    user: Optional[models.User] = None,
) -> schemas.FastagImportBatchResponse:
    issuer_acc = await session.get(models.FastagIssuerAccount, data.issuer_account_id)
    if not issuer_acc:
        raise AppException(status_code=404, error_code="ISSUER_ACCOUNT_NOT_FOUND", message="Selected FASTag issuer account not found.")

    eff_office = issuer_acc.issuing_office_id if issuer_acc.issuing_office_id is not None else office_id
    parsed_rows: List[parser.ParsedStatementRow] = []
    parsed_cr = Decimal("0.00")
    parsed_dr = Decimal("0.00")

    for idx, r in enumerate(data.rows, start=1):
        dt = parser.parse_statement_datetime(r.txn_datetime)
        amt = Decimal(str(r.amount)).quantize(Decimal("0.01"))
        flag = "CR" if r.dr_cr.upper().startswith("C") else "DR"
        if flag == "CR":
            parsed_cr += amt
        else:
            parsed_dr += amt
        row_type, sub_type = parser.classify_fastag_row(r.activity or "", r.description or "", r.plaza or "", flag, amt)
        parsed_rows.append(
            parser.ParsedStatementRow(
                row_number=idx,
                txn_datetime=dt,
                processed_datetime=dt,
                vehicle_no_raw=parser.clean_cell_text(r.vehicle_no),
                tag_id=parser.clean_cell_text(r.tag_id),
                group_name="",
                plaza_code=parser.clean_cell_text(r.plaza),
                plaza_name=parser.clean_cell_text(r.plaza) or parser.clean_cell_text(r.description),
                activity=parser.clean_cell_text(r.activity),
                description=parser.clean_cell_text(r.description),
                txn_id=parser.clean_cell_text(r.txn_id),
                dr_cr=flag,
                amount=amt,
                running_balance=Decimal(str(r.running_balance)).quantize(Decimal("0.01")) if r.running_balance is not None else None,
                row_type=row_type,
                sub_type=sub_type,
                raw_row=r.model_dump(mode="json"),
            )
        )

    recon_ok = True
    recon_diff = Decimal("0.00")
    msgs: List[str] = []
    exp_close = None
    if data.opening_balance is not None and data.closing_balance is not None:
        exp_close = (data.opening_balance + parsed_cr - parsed_dr).quantize(Decimal("0.01"))
        recon_diff = (data.closing_balance - exp_close).quantize(Decimal("0.01"))
        if abs(recon_diff) >= Decimal("0.01"):
            recon_ok = False
            msgs.append(f"Balance mismatch: diff Rs {recon_diff:+,.2f}")

    chain_ok, _, chain_msg = parser.validate_running_balance_chain(parsed_rows, data.opening_balance)
    if not chain_ok:
        recon_ok = False
        if chain_msg:
            msgs.append(chain_msg)

    batch_no = await _allocate_trip_number(
        session, "FASTAG_IMPORT", None, eff_office, None, "FTI",
        models.FastagImportBatch, models.FastagImportBatch.batch_number,
    )
    batch = models.FastagImportBatch(
        batch_number=batch_no[:50],
        issuing_office_id=eff_office,
        issuer_account_id=issuer_acc.id,
        file_name=data.file_name[:255],
        file_type="PDF",
        file_hash=parser.hashlib.sha256(str(data.model_dump()).encode()).hexdigest(),
        file_size_bytes=0,
        status="IN_REVIEW",
        uploaded_by_id=user.id if user else None,
        uploaded_by_name=(user.full_name or user.email) if user else "System",
    )
    session.add(batch)
    await session.flush()

    res = parser.StatementParseResult(
        file_type="PDF",
        file_hash=batch.file_hash,
        header_row_index=0,
        headers=[],
        header_fingerprint="PDF_DRAFT",
        matched_profile_source="PDF_DRAFT",
        opening_balance=data.opening_balance,
        closing_balance=data.closing_balance,
        expected_closing_balance=exp_close,
        parsed_cr_total=parsed_cr,
        parsed_dr_total=parsed_dr,
        reconciliation_passed=recon_ok,
        reconciliation_diff=recon_diff,
        reconciliation_message="; ".join(msgs) if msgs else "Totals & balance checks passed",
        is_pdf=True,
        is_scanned_pdf=data.is_scanned_pdf,
        requires_preview_confirmation=True,
        rows=parsed_rows,
    )
    return await _populate_batch_from_parse(session, batch, issuer_acc, res)


async def apply_mapping_and_reparse(
    session: AsyncSession,
    batch: models.FastagImportBatch,
    mapping_input: schemas.FastagParserProfileMappingInput,
    user: Optional[models.User] = None,
) -> schemas.FastagImportBatchResponse:
    if not batch.original_file_content:
        raise AppException(status_code=400, error_code="FILE_MISSING", message="Original uploaded file content missing on draft batch.")

    issuer_acc = await session.get(models.FastagIssuerAccount, batch.issuer_account_id)
    if not issuer_acc:
        raise AppException(status_code=404, error_code="ISSUER_ACCOUNT_NOT_FOUND", message="Issuer account not found.")

    override = {
        "header_row_index": mapping_input.header_row_index,
        "date_format": mapping_input.date_format,
        "amount_style": mapping_input.amount_style,
        "column_mapping": mapping_input.column_mapping,
        "footer_keywords": mapping_input.footer_keywords,
        "sheet_pattern": mapping_input.sheet_pattern,
    }
    res = parser.parse_fastag_statement_file(
        file_name=batch.file_name,
        content=batch.original_file_content,
        expected_account_identifier=issuer_acc.account_identifier,
        override_mapping=override,
    )

    if mapping_input.save_for_account:
        existing_same = (await session.execute(
            select(models.FastagParserProfile).where(
                models.FastagParserProfile.issuer_account_id == issuer_acc.id,
                models.FastagParserProfile.header_fingerprint == res.header_fingerprint,
            )
        )).scalars().all()
        next_ver = max([p.version for p in existing_same], default=0) + 1
        for p in existing_same:
            p.is_active = False

        prof = models.FastagParserProfile(
            issuing_office_id=batch.issuing_office_id,
            issuer_account_id=issuer_acc.id,
            name=mapping_input.profile_name,
            issuer_name=issuer_acc.issuer_name,
            version=next_ver,
            header_fingerprint=res.header_fingerprint,
            header_row_index=res.header_row_index,
            file_type=res.file_type,
            date_format=mapping_input.date_format,
            amount_style=mapping_input.amount_style,
            column_mapping=mapping_input.column_mapping,
            footer_keywords=mapping_input.footer_keywords,
            sheet_pattern=mapping_input.sheet_pattern,
            is_builtin=False,
            is_active=True,
            created_by_id=user.id if user else None,
        )
        session.add(prof)
        await session.flush()
        res.matched_profile_id = prof.id
        issuer_acc.default_parser_profile_id = prof.id
        await accounting.record_audit(
            session, batch.issuing_office_id, "PARSER_PROFILE", prof.id, "SAVE_PARSER_PROFILE", user,
            after_state={"name": prof.name, "version": prof.version, "fingerprint": prof.header_fingerprint},
        )

    return await _populate_batch_from_parse(session, batch, issuer_acc, res)

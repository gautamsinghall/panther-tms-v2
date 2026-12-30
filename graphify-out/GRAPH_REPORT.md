# Graph Report - panther-tms-v2  (2026-12-30)

## Corpus Check
- 496 files · ~882,596 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5919 nodes · 26210 edges · 209 communities (119 shown, 90 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3766 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f941b805`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- AppException
- lr_draft_service.py
- trip_service.py
- accounting.py
- test_ai_phase3_lr_creation.py
- fleet/router.py
- opening_balance_service.py
- StructuredCard
- bank_statement_service.py
- tenant_db/models.py
- accounts/router.py
- ensure_record_office_access
- profile/service.py
- fleet/schemas.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- main.py
- resolve_freight_tiger_token
- User
- typing
- general/schemas.py
- excel_import.py
- apiClient
- pytest
- Account
- home/service.py
- errors.py
- TestSIMTrackingWallet
- control/service.py
- TaxCategory
- io
- fastag_import/service.py
- package.json
- Tenant
- Voucher
- fastag-import-workspace.tsx
- fastag_import/router.py
- consignment-360/page.tsx
- httpx
- PantherKnowledgeEngine
- accounting.py
- statements/router.py
- misc/service.py
- button.tsx
- email_service.py
- settings/router.py
- TestFASTagTracking
- test_performance_optimizations.py
- FreightTigerClient
- utils.ts
- payment-voucher/page.tsx
- lr-register/page.tsx
- tenancy.py
- get_user_context
- fleet/service.py
- fastag_import/schemas.py
- transport/router.py
- LedgerEntry
- get_issuer_account_wallet_summary
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_consignee_consigner_location.py
- test_ai_real_postgres_redis.py
- balance-sheet/page.tsx
- Client Component Flow (2)
- sanitize_chat_history_for_external_llm
- Client Component Flow (3)
- normal-purchase/page.tsx
- Button
- _guard_ai_security_policy
- general/models.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- state-select.tsx
- gps-tracking-map.tsx
- get_group_company_ledger
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- StructuredCard
- BranchUpdate
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- fleet/models.py
- next
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- account-dashboard/page.tsx
- Docker Compose.Yml Component Flow (7)
- test_profile_and_notifications_resilience.py
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- ai/router.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- _cached_home_call
- einvoicing/service.py
- System Documentation & Architecture Specs
- System Documentation & Architecture Specs (2)
- Next.Config.Mjs Component Flow
- GST E-Invoicing & IRN Generation (5)
- Client Component Flow (4)
- Client Component Flow (5)
- System Documentation & Architecture Specs (3)
- System Documentation & Architecture Specs (4)
- System Documentation & Architecture Specs (5)
- UI Design System & Shared Components (2)
- UI Design System & Shared Components (3)
- UI Design System & Shared Components (4)
- UI Design System & Shared Components (5)
- toast-provider.tsx
- DataTable
- UI Design System & Shared Components (6)
- Changes No14 V3.Md Component Flow
- AI Knowledge Base & RAG Index (3)
- System Documentation & Architecture Specs (6)
- System Documentation & Architecture Specs (7)
- System Documentation & Architecture Specs (8)
- Multi-Tenant Auth & Permissions (13)
- System Documentation & Architecture Specs (9)
- System Documentation & Architecture Specs (10)
- System Documentation & Architecture Specs (11)
- System Documentation & Architecture Specs (12)
- System Documentation & Architecture Specs (13)
- GST E-Invoicing & IRN Generation (7)
- System Documentation & Architecture Specs (14)
- System Documentation & Architecture Specs (15)
- System Documentation & Architecture Specs (16)
- Multi-Tenant Auth & Permissions (14)
- System Documentation & Architecture Specs (17)
- System Documentation & Architecture Specs (18)
- Settings & Numbering Series Master (7)
- System Documentation & Architecture Specs (19)
- System Documentation & Architecture Specs (20)
- System Documentation & Architecture Specs (21)
- Logistics Truck Bg.Jpg Component Flow
- Mobile Truck Hero.Jpg Component Flow
- Panther Ai Blue Icon.Webp Component Flow
- Panther Ai Icon.Png Component Flow
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- hire-challan/page.tsx
- list_vendors
- matcher.py
- config.py
- tailwindcss
- Any
- ForbiddenException
- generate_irn
- trial-balance/page.tsx
- theme-context.tsx
- scripts
- fastag_expense_service.py
- LR
- LR
- test_live_api.py
- Voucher

## God Nodes (most connected - your core abstractions)
1. `User` - 745 edges
2. `Branch` - 721 edges
3. `Tenant` - 263 edges
4. `apiClient()` - 239 edges
5. `PageHeader()` - 225 edges
6. `resolve_office_scope()` - 212 edges
7. `AppException` - 205 edges
8. `react` - 204 edges
9. `Button` - 193 edges
10. `ensure_record_office_access()` - 181 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `initialize_tenant_schema_and_admin()` --indirect_call--> `session()`  [INFERRED]
  backend/app/control/service.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (209 total, 90 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.07
Nodes (18): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+10 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (58): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest, CategoryOverviewStat (+50 more)

### Community 2 - "AppException"
Cohesion: 0.06
Nodes (57): AppException, SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status() (+49 more)

### Community 3 - "lr_draft_service.py"
Cohesion: 0.05
Nodes (31): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+23 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (52): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+44 more)

### Community 5 - "accounting.py"
Cohesion: 0.14
Nodes (46): ensure_record_office_access(), delete_billing_client(), delete_consignee(), delete_consigner(), delete_group_company(), delete_industry(), delete_load_type(), delete_location() (+38 more)

### Community 6 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.07
Nodes (39): _build_job_response(), JobBase, JobCreate, JobResponse, JobUpdate, LRCreate, create_job(), create_lr() (+31 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.09
Nodes (55): create_document(), create_driver_settlement(), create_fastag_expense(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response(), delete_document() (+47 more)

### Community 8 - "opening_balance_service.py"
Cohesion: 0.10
Nodes (48): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+40 more)

### Community 9 - "StructuredCard"
Cohesion: 0.10
Nodes (23): build_add_vehicle_driver_response(), build_how_to_lr_response(), get_lr_explanation_markdown(), get_lr_guide_response(), NavigationSuggestion, StructuredCard, addConsigneePrompt(), driverBalance() (+15 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (29): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+21 more)

### Community 11 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (38): auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), check_and_deduct_sim_credit(), check_sim_wallet_balance(), create_manual_fastag_trip(), create_pod_record(), create_sim_trip(), simulate_sim_consent() (+30 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (82): check_entitlement_limit(), is_admin_user(), resolve_office_scope(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+74 more)

### Community 13 - "ensure_record_office_access"
Cohesion: 0.10
Nodes (51): create_billing_client(), create_load_type(), create_location(), create_vehicle_type(), delete_billing_client(), delete_consignee(), delete_consigner(), delete_group_company() (+43 more)

### Community 14 - "profile/service.py"
Cohesion: 0.12
Nodes (32): DLLookupResponse, GSTLookupResponse, PANLookupResponse, SimWalletTransactionItem, TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch() (+24 more)

### Community 15 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (40): CompanyVehicleAccountingCreate, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase (+32 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (15): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate, _calculate_loading_slip_total() (+7 more)

### Community 18 - "transport/service.py"
Cohesion: 0.03
Nodes (141): detect_telecom_operator(), ArrivalReportCreate, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult (+133 more)

### Community 19 - "auth/router.py"
Cohesion: 0.10
Nodes (29): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+21 more)

### Community 20 - "main.py"
Cohesion: 0.06
Nodes (17): seed_plans_and_entitlements(), close_all_connections(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), CacheControlMiddleware, health_check(), lifespan() (+9 more)

### Community 21 - "resolve_freight_tiger_token"
Cohesion: 0.21
Nodes (11): resolve_freight_tiger_token(), sanitize_ft_base_url(), test_wheelseye(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting() (+3 more)

### Community 22 - "User"
Cohesion: 0.05
Nodes (81): get_user_navigation(), Tenant, activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+73 more)

### Community 23 - "typing"
Cohesion: 0.08
Nodes (25): get_current_office(), PlatformAdmin, _prune_local_if_needed(), get_control_db(), _decode_wa_service_jwt(), _extract_service_token(), get_wa_acting_user(), get_wa_public_base_url() (+17 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (44): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeResponse, ConsigneeUpdate (+36 more)

### Community 25 - "excel_import.py"
Cohesion: 0.07
Nodes (28): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+20 more)

### Community 26 - "apiClient"
Cohesion: 0.05
Nodes (130): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), AccountsOverviewPage() (+122 more)

### Community 27 - "pytest"
Cohesion: 0.06
Nodes (48): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_or_create_party_account(), list_company_vehicle_ledgers(), list_vehicle_fastag_ledgers(), _serialize_fastag_ledger_item() (+40 more)

### Community 28 - "Account"
Cohesion: 0.05
Nodes (78): derive_financial_year(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary() (+70 more)

### Community 29 - "home/service.py"
Cohesion: 0.13
Nodes (29): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+21 more)

### Community 30 - "errors.py"
Cohesion: 0.09
Nodes (15): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, QuotaExceededException, RateLimitException, register_error_handlers(), app_exception_handler() (+7 more)

### Community 32 - "control/service.py"
Cohesion: 0.10
Nodes (31): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+23 more)

### Community 33 - "TaxCategory"
Cohesion: 0.12
Nodes (7): TaxCategory, e2e_session(), e2e_session(), hier_session(), e2e_session(), e2e_session(), test_session()

### Community 34 - "io"
Cohesion: 0.25
Nodes (20): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+12 more)

### Community 35 - "fastag_import/service.py"
Cohesion: 0.18
Nodes (17): _do(), _do(), _do(), _do(), _do(), FastagImportBatchResponse, FastagIssuerAccountResponse, apply_mapping_and_reparse() (+9 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (60): Plan, build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions() (+52 more)

### Community 38 - "Voucher"
Cohesion: 0.04
Nodes (80): BTHPaymentCreate, CompanyBankAccountCreate, CompanyBankAccountResponse, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate (+72 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.11
Nodes (37): change_user_password(), create_new_branch(), test_dl(), test_ewb(), test_gst(), test_pan(), test_rc(), ApiCenterTestRequest (+29 more)

### Community 40 - "fastag_import/router.py"
Cohesion: 0.23
Nodes (17): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+9 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.02
Nodes (213): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+205 more)

### Community 42 - "httpx"
Cohesion: 0.10
Nodes (15): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+7 more)

### Community 43 - "PantherKnowledgeEngine"
Cohesion: 0.07
Nodes (14): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_bilingual_glossary_enrichment(), test_frontend_pages_knowledge_chunks() (+6 more)

### Community 44 - "accounting.py"
Cohesion: 0.16
Nodes (19): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+11 more)

### Community 45 - "statements/router.py"
Cohesion: 0.11
Nodes (30): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+22 more)

### Community 46 - "misc/service.py"
Cohesion: 0.06
Nodes (71): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+63 more)

### Community 47 - "button.tsx"
Cohesion: 0.04
Nodes (79): MasterLedgerPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage() (+71 more)

### Community 49 - "settings/router.py"
Cohesion: 0.07
Nodes (69): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+61 more)

### Community 50 - "TestFASTagTracking"
Cohesion: 0.10
Nodes (6): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), TestFASTagTracking

### Community 51 - "test_performance_optimizations.py"
Cohesion: 0.13
Nodes (15): bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default(), _mark_redis_down() (+7 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.13
Nodes (3): FreightTigerClient, close_sim_trip(), TestSIMTrackingFreightTiger

### Community 53 - "utils.ts"
Cohesion: 0.04
Nodes (48): Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption (+40 more)

### Community 54 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 55 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 56 - "tenancy.py"
Cohesion: 0.10
Nodes (11): TenantInactiveException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache(), _verify_tenant_active() (+3 more)

### Community 57 - "get_user_context"
Cohesion: 0.15
Nodes (11): get_wa_acting_office(), resolve_wa_office_ids(), get_driver_own_trips(), get_loading_slips_by_date(), get_lr_count(), get_pending_pods(), get_user_context(), list_tenant_users_for_linking() (+3 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.07
Nodes (44): fy_date_bounds(), normalize_financial_year(), create_service(), update_tyre(), update_vehicle_health(), CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse (+36 more)

### Community 59 - "fastag_import/schemas.py"
Cohesion: 0.20
Nodes (16): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput (+8 more)

### Community 60 - "transport/router.py"
Cohesion: 0.03
Nodes (127): resolve_write_office_id(), ResourceNotFoundException, create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+119 more)

### Community 61 - "LedgerEntry"
Cohesion: 0.10
Nodes (22): ContraVoucherCreate, create_contra_voucher(), get_account_by_code(), update_contra_voucher(), LedgerEntry, test_arrival_report_vendor_posting_and_ledger(), e2e_session(), test_bank_to_bank_transfer_with_charges() (+14 more)

### Community 62 - "get_issuer_account_wallet_summary"
Cohesion: 0.36
Nodes (4): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do()

### Community 63 - "Location"
Cohesion: 0.07
Nodes (42): chat_with_copilot(), get_blocked_delete_message(), handle_record_prefill_intent(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft() (+34 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "test_consignee_consigner_location.py"
Cohesion: 0.19
Nodes (12): ConsigneeCreate, ConsignerCreate, create_consignee(), create_consigner(), MarketVehicleCreate, create_market_vehicle(), fetch_live_eway_bill(), format_ewb_date() (+4 more)

### Community 67 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (60): Entitlement, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), validate_and_update_hc_draft(), validate_and_update_job_draft(), confirm_job_draft() (+52 more)

### Community 68 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.12
Nodes (8): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (58): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+50 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (94): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef (+86 more)

### Community 74 - "_guard_ai_security_policy"
Cohesion: 0.17
Nodes (6): _check_restricted_module_before_rag(), clear_chat_session(), get_ai_tenant_db(), _guard_ai_security_policy(), log_blocked_rbac_attempt(), upload_and_extract_document()

### Community 75 - "general/models.py"
Cohesion: 0.20
Nodes (6): create_industry(), create_packing_method(), create_unit(), Industry, MethodOfPacking, Unit

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "get_group_company_ledger"
Cohesion: 0.24
Nodes (5): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), update_group_company(), GroupCompany

### Community 83 - "StructuredCard"
Cohesion: 0.07
Nodes (32): get_user_assigned_office_ids(), discard_active_lr_draft(), stream_chat_with_copilot(), execute_accounting_tool(), execute_branch_tool(), execute_client_tool(), execute_consigner_consignee_tool(), execute_document_tool() (+24 more)

### Community 84 - "BranchUpdate"
Cohesion: 0.29
Nodes (3): BranchUpdate, EmailSettingResponse, EmailSettingUpdate

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "fleet/models.py"
Cohesion: 0.28
Nodes (6): update_service(), RepairServiceUpdate, list_services(), update_service(), RepairServiceRecord, TripExpenseLine

### Community 88 - "next"
Cohesion: 0.05
Nodes (45): LoginPage(), PlanOption, PLANS, SignupPage(), FastagImportPage(), FastagImportPageInner(), BillAllocationDetail, DaybookEntry (+37 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "account-dashboard/page.tsx"
Cohesion: 0.33
Nodes (8): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.31
Nodes (4): CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 100 - "ai/router.py"
Cohesion: 0.04
Nodes (52): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), build_job_preview_card() (+44 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "_cached_home_call"
Cohesion: 0.50
Nodes (7): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope()

### Community 104 - "einvoicing/service.py"
Cohesion: 0.09
Nodes (14): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+6 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 143 - "DataTable"
Cohesion: 0.04
Nodes (133): ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BranchItem (+125 more)

### Community 182 - "hire-challan/page.tsx"
Cohesion: 0.06
Nodes (31): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+23 more)

### Community 183 - "list_vendors"
Cohesion: 0.40
Nodes (4): VendorCreate, create_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 185 - "matcher.py"
Cohesion: 0.26
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 186 - "config.py"
Cohesion: 0.11
Nodes (8): json_serial(), process_async_job(), WorkerSettings, test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "ForbiddenException"
Cohesion: 0.06
Nodes (39): get_current_company_admin(), get_effective_role(), _matches_permission(), require_permission(), _check_permission(), ForbiddenException, require_accounts_permission(), _check() (+31 more)

### Community 192 - "generate_irn"
Cohesion: 0.36
Nodes (5): cancel_irn(), generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 198 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 200 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.24
Nodes (15): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense(), update_fastag_expense() (+7 more)

### Community 203 - "LR"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 206 - "LR"
Cohesion: 0.04
Nodes (69): _deserialize_auth_user(), _deser_role(), get_current_user(), _serialize_auth_user(), get_all_hire_challans(), get_all_lrs(), CompanyVehicle, Consignee (+61 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "Voucher"
Cohesion: 0.07
Nodes (49): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, TransportInvoiceCreate, VoidVoucherRequest (+41 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1929 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **90 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `accounts/schemas.py`, `AppException`, `lr_draft_service.py`, `accounting.py`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `StructuredCard`, `bank_statement_service.py`, `tenant_db/models.py`, `accounts/router.py`, `profile/service.py`, `auth/router.py`, `resolve_freight_tiger_token`, `typing`, `excel_import.py`, `pytest`, `Account`, `control/service.py`, `io`, `fastag_import/service.py`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/router.py`, `httpx`, `PantherKnowledgeEngine`, `accounting.py`, `statements/router.py`, `settings/router.py`, `test_performance_optimizations.py`, `get_user_context`, `fleet/service.py`, `fastag_import/schemas.py`, `transport/router.py`, `Location`, `ForbiddenException`, `generate_irn`, `test_consignee_consigner_location.py`, `test_ai_real_postgres_redis.py`, `sanitize_chat_history_for_external_llm`, `_guard_ai_security_policy`, `LR`, `LR`, `StructuredCard`, `fleet/models.py`, `Voucher`, `ai/router.py`, `_cached_home_call`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Are the 641 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 641 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07112375533428165 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `accounting.py` to `accounts/schemas.py`, `AppException`, `lr_draft_service.py`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `opening_balance_service.py`, `StructuredCard`, `bank_statement_service.py`, `tenant_db/models.py`, `accounts/router.py`, `profile/service.py`, `field_validator`, `transport/service.py`, `auth/router.py`, `resolve_freight_tiger_token`, `User`, `typing`, `excel_import.py`, `pytest`, `home/service.py`, `control/service.py`, `TaxCategory`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/router.py`, `PantherKnowledgeEngine`, `statements/router.py`, `misc/service.py`, `settings/router.py`, `test_performance_optimizations.py`, `get_user_context`, `fleet/service.py`, `fastag_import/schemas.py`, `transport/router.py`, `LedgerEntry`, `Location`, `ForbiddenException`, `generate_irn`, `test_consignee_consigner_location.py`, `test_ai_real_postgres_redis.py`, `_guard_ai_security_policy`, `LR`, `LR`, `StructuredCard`, `fleet/models.py`, `Voucher`, `test_profile_and_notifications_resilience.py`, `test_company_nature.py`, `ai/router.py`, `_cached_home_call`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 610 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 610 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05744888023369036 - nodes in this community are weakly interconnected._
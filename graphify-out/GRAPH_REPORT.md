# Graph Report - panther-tms-v2  (2026-12-31)

## Corpus Check
- 503 files · ~892,851 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5975 nodes · 26581 edges · 211 communities (123 shown, 88 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 3454 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2656c6ef`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- series_service.py
- main.py
- trip_service.py
- ensure_record_office_access
- create_lr
- fleet/router.py
- reports/service.py
- confirm_hire_challan_draft
- bank_statement_service.py
- statements/service.py
- accounts/router.py
- statements/router.py
- profile/service.py
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- transport/router.py
- resolve_freight_tiger_token
- settings/service.py
- ForbiddenException
- general/schemas.py
- generate_lr_import_template
- apiClient
- general/service.py
- Account
- home/service.py
- SIMTripRecord
- get_balance_sheet
- control/service.py
- balance-sheet/page.tsx
- io
- AsyncSession
- package.json
- Tenant
- Voucher
- fastag-import-workspace.tsx
- fastag_import/schemas.py
- consignment-360/page.tsx
- User
- PantherKnowledgeEngine
- fastag_import/service.py
- test_gps_tracking.py
- misc/service.py
- PageHeader
- general-invoice/page.tsx
- reports/router.py
- transport/schemas.py
- list_vendors
- FreightTigerClient
- lr-register/page.tsx
- payment-voucher/page.tsx
- derive_financial_year
- AsyncSession
- test_transport_invoice_voucher_e2e.py
- fleet/schemas.py
- account-dashboard/page.tsx
- sanitize_chat_history_for_external_llm
- create_purchase_bill
- test_branch_job_import.py
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- .__init__
- test_ai_real_postgres_redis.py
- accounting.py
- Client Component Flow (2)
- knowledge.py
- Client Component Flow (3)
- master-ledger/page.tsx
- cn
- test_consignee_consigner_location.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- lr-booking/page.tsx
- gps-tracking-map.tsx
- einvoicing/router.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- StructuredCard
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- email_service.py
- auth.ts
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- Docker Compose.Yml Component Flow (7)
- test_fastag_wallet_strictly_isolates_by_office
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- einvoicing/router.py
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
- react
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
- TestFASTagTracking
- hire-challan/page.tsx
- test_clean_hq_provisioning_and_no_null_rows
- output_guards.py
- test_loading_slip.py
- handle_conversational_job_booking
- journal-voucher/page.tsx
- tailwindcss
- Any
- ForbiddenException
- test_arrival_report_vendor_posting_and_ledger
- credit-debit-notes/page.tsx
- fastag_import/router.py
- test_live_api.py
- matcher.py
- ai/router.py
- theme-context.tsx
- discard_active_lr_draft
- scripts
- process_async_job
- fastag_expense_service.py
- tenant_db/models.py
- tenant_db/models.py
- GroupCompany
- BillingClient

## God Nodes (most connected - your core abstractions)
1. `User` - 747 edges
2. `Branch` - 612 edges
3. `Tenant` - 275 edges
4. `apiClient()` - 242 edges
5. `PageHeader()` - 227 edges
6. `resolve_office_scope()` - 213 edges
7. `react` - 208 edges
8. `AppException` - 206 edges
9. `ensure_record_office_access()` - 181 edges
10. `Button` - 181 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `_load_accs()` --indirect_call--> `session()`  [INFERRED]
  backend/app/modules/misc/router.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (211 total, 88 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.06
Nodes (23): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+15 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.07
Nodes (37): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_contra_voucher(), create_journal_voucher(), get_account_by_code(), preview_journal_voucher() (+29 more)

### Community 2 - "series_service.py"
Cohesion: 0.11
Nodes (29): SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data() (+21 more)

### Community 3 - "main.py"
Cohesion: 0.03
Nodes (42): seed_plans_and_entitlements(), close_all_connections(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), health_check(), lifespan(), normalize_tenant_locations_background() (+34 more)

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (57): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+49 more)

### Community 5 - "ensure_record_office_access"
Cohesion: 0.10
Nodes (68): ensure_record_office_access(), resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+60 more)

### Community 6 - "create_lr"
Cohesion: 0.08
Nodes (30): JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), get_all_jobs(), _serialize_lr_invoice_items(), update_job() (+22 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.09
Nodes (42): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document() (+34 more)

### Community 8 - "reports/service.py"
Cohesion: 0.18
Nodes (28): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+20 more)

### Community 9 - "confirm_hire_challan_draft"
Cohesion: 0.14
Nodes (7): validate_and_update_draft(), _check_restricted_module_before_rag(), clear_chat_session(), confirm_hire_challan_draft(), _guard_ai_security_policy(), log_blocked_rbac_attempt(), upload_and_extract_document()

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (31): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+23 more)

### Community 11 - "statements/service.py"
Cohesion: 0.15
Nodes (29): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+21 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (77): bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+69 more)

### Community 13 - "statements/router.py"
Cohesion: 0.23
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 14 - "profile/service.py"
Cohesion: 0.13
Nodes (35): get_gst_pan_client(), seed_tally_chart_of_accounts_for_office(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+27 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.04
Nodes (80): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary() (+72 more)

### Community 16 - "GstPanClient"
Cohesion: 0.18
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.09
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/service.py"
Cohesion: 0.06
Nodes (78): AppException, MarketVehicleCreate, _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), close_lr_workflow(), close_own_truck_challan() (+70 more)

### Community 19 - "auth/router.py"
Cohesion: 0.07
Nodes (45): get_current_user(), _serialize_auth_user(), build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest (+37 more)

### Community 20 - "transport/router.py"
Cohesion: 0.03
Nodes (109): check_entitlement_limit(), ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response() (+101 more)

### Community 21 - "resolve_freight_tiger_token"
Cohesion: 0.38
Nodes (4): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_api_center_setting(), update_api_center_setting()

### Community 22 - "settings/service.py"
Cohesion: 0.10
Nodes (27): create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), _format_recipient_response(), get_activity_filters_service() (+19 more)

### Community 23 - "ForbiddenException"
Cohesion: 0.10
Nodes (24): _decode_wa_service_jwt(), _extract_service_token(), get_wa_acting_office(), get_wa_acting_user(), get_wa_public_base_url(), get_wa_service_secret(), is_allowed_wa_callback(), is_wa_internal_enabled() (+16 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (41): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsignerUpdate, GroupCompanyCreate, GroupCompanyLedgerResponse (+33 more)

### Community 26 - "apiClient"
Cohesion: 0.08
Nodes (77): IssuingOfficesPage(), IRNListPage(), EmployeeMasterPage(), DriverSettlementPage(), VehicleHealth, VehicleHealthPage(), BillingClientPage(), ConsigneePage() (+69 more)

### Community 27 - "general/service.py"
Cohesion: 0.08
Nodes (57): create_billing_client(), create_consignee(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+49 more)

### Community 28 - "Account"
Cohesion: 0.05
Nodes (44): ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_or_create_party_account(), list_vendor_ledgers(), verify_and_heal_chart_of_accounts(), seed_indian_accounting_chart_of_accounts(), get_os_creditor() (+36 more)

### Community 29 - "home/service.py"
Cohesion: 0.06
Nodes (51): get_current_office(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version() (+43 more)

### Community 30 - "SIMTripRecord"
Cohesion: 0.07
Nodes (18): add_sim_trip_comment(), check_and_deduct_sim_credit(), check_sim_wallet_balance(), parse_iso_or_utc(), record_tracking_ping(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip() (+10 more)

### Community 31 - "get_balance_sheet"
Cohesion: 0.19
Nodes (18): _account_opening_dr_cr(), _classify_primary_group(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_daybook(), get_profit_and_loss(), _pack_groups() (+10 more)

### Community 32 - "control/service.py"
Cohesion: 0.05
Nodes (44): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+36 more)

### Community 33 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 34 - "io"
Cohesion: 0.24
Nodes (20): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+12 more)

### Community 35 - "AsyncSession"
Cohesion: 0.09
Nodes (34): update_service(), update_tyre(), update_vehicle_health(), CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate (+26 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.03
Nodes (86): Entitlement, Plan, PlatformAdmin, Tenant, handle_conversational_lr_booking(), is_instructional_inquiry(), is_lr_booking_intent(), confirm_lr_draft() (+78 more)

### Community 38 - "Voucher"
Cohesion: 0.06
Nodes (63): CompanyBankAccountResponse, VoucherCreate, calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_payment_against_purchase() (+55 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.12
Nodes (38): get_current_company_admin(), ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse (+30 more)

### Community 40 - "fastag_import/schemas.py"
Cohesion: 0.18
Nodes (16): FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+8 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (133): BillingClientItem, LedgerEntry, VoucherRecord, EMPTY_LINE, EXPENSE_CATEGORIES, ExpenseLineRow, PAYMENT_MODES, Balances() (+125 more)

### Community 42 - "User"
Cohesion: 0.07
Nodes (67): resolve_office_scope(), get_master_ledger_summary(), list_driver_ledgers(), list_vendor_ledgers(), _csv_response(), export_driver_ledger_csv(), export_trip_profitability_csv(), export_truck_pnl_csv() (+59 more)

### Community 43 - "PantherKnowledgeEngine"
Cohesion: 0.07
Nodes (14): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_bilingual_glossary_enrichment(), test_frontend_pages_knowledge_chunks() (+6 more)

### Community 44 - "fastag_import/service.py"
Cohesion: 0.17
Nodes (17): _do(), _do(), _do(), _do(), _do(), _do(), _do(), FastagImportBatchResponse (+9 more)

### Community 45 - "test_gps_tracking.py"
Cohesion: 0.10
Nodes (20): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+12 more)

### Community 46 - "misc/service.py"
Cohesion: 0.05
Nodes (116): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+108 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (160): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+152 more)

### Community 48 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 49 - "reports/router.py"
Cohesion: 0.23
Nodes (17): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+9 more)

### Community 50 - "transport/schemas.py"
Cohesion: 0.07
Nodes (54): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+46 more)

### Community 51 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 52 - "FreightTigerClient"
Cohesion: 0.10
Nodes (9): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, close_sim_trip(), create_sim_trip(), TestSimOperatorAndRealData (+1 more)

### Community 53 - "lr-register/page.tsx"
Cohesion: 0.12
Nodes (17): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, TABLE_COLUMNS, AVAILABLE_COLUMNS (+9 more)

### Community 54 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 55 - "derive_financial_year"
Cohesion: 0.15
Nodes (24): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config() (+16 more)

### Community 56 - "AsyncSession"
Cohesion: 0.13
Nodes (34): get_permissions_schema(), check_series(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category() (+26 more)

### Community 57 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.25
Nodes (10): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_unbilled_and_invoice_register_reports() (+2 more)

### Community 58 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (42): DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase (+34 more)

### Community 59 - "account-dashboard/page.tsx"
Cohesion: 0.21
Nodes (9): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend() (+1 more)

### Community 60 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.12
Nodes (8): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 61 - "create_purchase_bill"
Cohesion: 0.08
Nodes (34): CreditDebitNoteCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_credit_debit_note() (+26 more)

### Community 62 - "test_branch_job_import.py"
Cohesion: 0.15
Nodes (14): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), import_jobs_from_excel(), _normalize_header(), _parse_date(), create_sample_excel() (+6 more)

### Community 63 - "Location"
Cohesion: 0.08
Nodes (39): build_how_to_lr_response(), chat_with_copilot(), get_blocked_delete_message(), get_capabilities_list_markdown(), get_lr_explanation_markdown(), get_lr_guide_response(), ChatMessage, ChatRequest (+31 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - ".__init__"
Cohesion: 0.18
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 67 - "test_ai_real_postgres_redis.py"
Cohesion: 0.04
Nodes (41): QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_vehicle_number(), validate_and_update_hc_draft(), validate_and_update_job_draft(), confirm_job_draft() (+33 more)

### Community 68 - "accounting.py"
Cohesion: 0.16
Nodes (16): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts() (+8 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "knowledge.py"
Cohesion: 0.12
Nodes (13): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+5 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 73 - "cn"
Cohesion: 0.04
Nodes (73): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, AVAILABLE_NOTIFICATION_TOPICS, EmailSettingData, StaffRecipient (+65 more)

### Community 75 - "test_consignee_consigner_location.py"
Cohesion: 0.14
Nodes (10): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate, ConsignerBase, ConsignerCreate, ConsignerResponse, db_session() (+2 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "lr-booking/page.tsx"
Cohesion: 0.03
Nodes (67): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+59 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "einvoicing/router.py"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 83 - "StructuredCard"
Cohesion: 0.06
Nodes (50): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), get_active_lr_draft(), get_bulk_pii_refusal_message(), stream_chat_with_copilot(), event_generator(), NavigationSuggestion, StructuredCard (+42 more)

### Community 84 - "settings/router.py"
Cohesion: 0.09
Nodes (37): create_role(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem, AdminSettingResponse (+29 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "auth.ts"
Cohesion: 0.02
Nodes (137): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchData, CompanySettingData, LedgerEntry (+129 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.16
Nodes (7): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.21
Nodes (5): CompanySettingUpdate, update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.10
Nodes (14): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+6 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 143 - "react"
Cohesion: 0.04
Nodes (161): BranchItem, EInvoiceRecord, TaxpayerDetails, EmployeeRecord, defaultInitialValues, EmployeeRecord, FleetDoc, DriverLedgerRow (+153 more)

### Community 181 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (11): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, check_and_deduct_fastag_credit(), track_fastag_vehicle(), FastagCooldown (+3 more)

### Community 182 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 184 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.19
Nodes (7): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db(), test_parth_ai_security_company_rbac_and_injection()

### Community 185 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 186 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 187 - "handle_conversational_job_booking"
Cohesion: 0.24
Nodes (4): build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_party()

### Community 188 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (5): BaseDraftBackend, InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 191 - "ForbiddenException"
Cohesion: 0.09
Nodes (34): get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), require_permission(), _check_permission(), EntitlementLockedException (+26 more)

### Community 192 - "test_arrival_report_vendor_posting_and_ledger"
Cohesion: 0.25
Nodes (4): get_arrival_lr_options(), test_arrival_lr_options_and_auto_series(), test_create_and_update_arrival_report(), test_arrival_report_vendor_posting_and_ledger()

### Community 193 - "credit-debit-notes/page.tsx"
Cohesion: 0.22
Nodes (7): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord

### Community 194 - "fastag_import/router.py"
Cohesion: 0.15
Nodes (19): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+11 more)

### Community 195 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 196 - "matcher.py"
Cohesion: 0.25
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 197 - "ai/router.py"
Cohesion: 0.03
Nodes (66): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), parse_hc_entities_from_text(), is_instructional_job_inquiry(), is_job_booking_intent() (+58 more)

### Community 198 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 200 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.17
Nodes (17): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+9 more)

### Community 206 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (60): _deserialize_auth_user(), _deser_role(), import_lrs_from_excel(), _normalize_lr_header(), _resolve_or_create_location(), AdminSetting, CompanyVehicle, Consignee (+52 more)

### Community 211 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (54): get_control_db(), _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), TenantInactiveException (+46 more)

### Community 214 - "GroupCompany"
Cohesion: 0.38
Nodes (4): _assign_billing_clients(), create_group_company(), update_group_company(), GroupCompany

### Community 216 - "BillingClient"
Cohesion: 0.12
Nodes (26): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), get_gst_output(), test_get_eligible_invoices_for_note(), test_exempt_general_invoice() (+18 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1946 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **88 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `accounts/schemas.py`, `ensure_record_office_access`, `create_lr`, `fleet/router.py`, `confirm_hire_challan_draft`, `bank_statement_service.py`, `accounts/router.py`, `statements/router.py`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `settings/service.py`, `ForbiddenException`, `Account`, `home/service.py`, `control/service.py`, `io`, `AsyncSession`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/schemas.py`, `PantherKnowledgeEngine`, `fastag_import/service.py`, `misc/service.py`, `reports/router.py`, `derive_financial_year`, `AsyncSession`, `test_clean_hq_provisioning_and_no_null_rows`, `handle_conversational_job_booking`, `sanitize_chat_history_for_external_llm`, `create_purchase_bill`, `test_branch_job_import.py`, `Location`, `ForbiddenException`, `fastag_import/router.py`, `test_ai_real_postgres_redis.py`, `accounting.py`, `ai/router.py`, `knowledge.py`, `discard_active_lr_draft`, `tenant_db/models.py`, `einvoicing/router.py`, `tenant_db/models.py`, `StructuredCard`, `settings/router.py`?**
  _High betweenness centrality (0.130) - this node is a cross-community bridge._
- **Are the 504 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 504 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05858585858585859 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `ensure_record_office_access` to `accounts/schemas.py`, `series_service.py`, `trip_service.py`, `create_lr`, `fleet/router.py`, `confirm_hire_challan_draft`, `bank_statement_service.py`, `accounts/router.py`, `statements/router.py`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `settings/service.py`, `ForbiddenException`, `Account`, `home/service.py`, `get_balance_sheet`, `control/service.py`, `AsyncSession`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/schemas.py`, `User`, `PantherKnowledgeEngine`, `misc/service.py`, `reports/router.py`, `AsyncSession`, `test_clean_hq_provisioning_and_no_null_rows`, `test_loading_slip.py`, `handle_conversational_job_booking`, `fleet/schemas.py`, `create_purchase_bill`, `test_branch_job_import.py`, `Location`, `ForbiddenException`, `test_transport_invoice_voucher_e2e.py`, `fastag_import/router.py`, `test_ai_real_postgres_redis.py`, `ai/router.py`, `knowledge.py`, `discard_active_lr_draft`, `test_consignee_consigner_location.py`, `tenant_db/models.py`, `einvoicing/router.py`, `tenant_db/models.py`, `StructuredCard`, `BillingClient`, `test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard`, `test_fastag_wallet_strictly_isolates_by_office`, `test_company_nature.py`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 501 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 501 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06982456140350878 - nodes in this community are weakly interconnected._
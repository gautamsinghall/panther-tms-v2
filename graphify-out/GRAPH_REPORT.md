# Graph Report - panther-tms-v2  (2026-12-30)

## Corpus Check
- 495 files · ~882,043 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5913 nodes · 26224 edges · 213 communities (122 shown, 91 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3864 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `04a91989`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- excel_import.py
- lr_draft_service.py
- trip_service.py
- accounting.py
- test_ai_phase3_lr_creation.py
- fleet/router.py
- opening_balance_service.py
- get_or_create_party_account
- bank_statement_service.py
- transport/service.py
- accounts/router.py
- ensure_record_office_access
- profile/service.py
- fleet/schemas.py
- GstPanClient
- field_validator
- test_gps_tracking.py
- auth/router.py
- main.py
- AsyncSession
- Branch
- sqlalchemy_ext_asyncio
- general/schemas.py
- excel_import.py
- apiClient
- tenant_db/models.py
- Account
- home/service.py
- errors.py
- TestSIMTrackingWallet
- control/service.py
- create_purchase_bill
- io
- fastag_import/service.py
- package.json
- Tenant
- transport/models.py
- fastag-import-workspace.tsx
- fastag_import/router.py
- consignment-360/page.tsx
- test_branch_job_import.py
- PantherKnowledgeEngine
- accounting.py
- statements/router.py
- misc/service.py
- button.tsx
- email_service.py
- settings/router.py
- TestFASTagTracking
- GSPProviderInterface
- FreightTigerClient
- utils.ts
- payment-voucher/page.tsx
- lr-register/page.tsx
- tenancy.py
- test_ai_phase4_job_and_challan.py
- fleet/service.py
- fastag_import/schemas.py
- transport/router.py
- ArrivalReport
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_consignee_consigner_location.py
- test_ai_real_postgres_redis.py
- balance-sheet/page.tsx
- Client Component Flow (2)
- get_hc_register
- Client Component Flow (3)
- normal-purchase/page.tsx
- Button
- test_clean_hq_provisioning_and_no_null_rows
- EmailSetting
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- state-select.tsx
- gps-tracking-map.tsx
- test_transport_invoice_voucher_e2e.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- StructuredCard
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_internal_wa_api.py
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
- CompanySetting
- ai/router.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- test_auth.py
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
- TripAdvanceResponse
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- DriverSettlementResponse
- hire-challan/page.tsx
- list_vendors
- matcher.py
- asyncio
- CacheControlMiddleware
- tailwindcss
- Any
- UserOfficeAssignment
- generate_irn
- trial-balance/page.tsx
- tasks.py
- theme-context.tsx
- scripts
- fastag_expense_service.py
- LR
- Location
- test_live_api.py
- Voucher

## God Nodes (most connected - your core abstractions)
1. `User` - 746 edges
2. `Branch` - 725 edges
3. `Tenant` - 274 edges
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
- `create_ath_payment()` --uses--> `ATHPaymentCreate`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/accounts/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (213 total, 91 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.05
Nodes (23): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, rewrite_followup_query() (+15 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (45): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+37 more)

### Community 2 - "excel_import.py"
Cohesion: 0.11
Nodes (28): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+20 more)

### Community 3 - "lr_draft_service.py"
Cohesion: 0.05
Nodes (38): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+30 more)

### Community 4 - "trip_service.py"
Cohesion: 0.13
Nodes (37): LinkedAdvanceSummaryItem, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements() (+29 more)

### Community 5 - "accounting.py"
Cohesion: 0.10
Nodes (69): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+61 more)

### Community 6 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.08
Nodes (27): JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), _serialize_lr_invoice_items(), update_job(), update_lr() (+19 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.10
Nodes (61): discard_active_lr_draft(), create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre() (+53 more)

### Community 8 - "opening_balance_service.py"
Cohesion: 0.14
Nodes (42): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+34 more)

### Community 9 - "get_or_create_party_account"
Cohesion: 0.08
Nodes (33): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail() (+25 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.09
Nodes (24): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+16 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (99): AppException, LoadingSlipCreate, MarketVehicleCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total() (+91 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (81): check_entitlement_limit(), resolve_office_scope(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+73 more)

### Community 13 - "ensure_record_office_access"
Cohesion: 0.08
Nodes (57): _assign_billing_clients(), create_billing_client(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+49 more)

### Community 14 - "profile/service.py"
Cohesion: 0.12
Nodes (31): sanitize_ft_base_url(), TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_api_center_setting(), get_branches() (+23 more)

### Community 15 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (41): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput, RepairServiceBase (+33 more)

### Community 16 - "GstPanClient"
Cohesion: 0.10
Nodes (8): resolve_freight_tiger_token(), get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.09
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "test_gps_tracking.py"
Cohesion: 0.05
Nodes (69): clean_vehicle_number(), ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+61 more)

### Community 19 - "auth/router.py"
Cohesion: 0.16
Nodes (16): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+8 more)

### Community 20 - "main.py"
Cohesion: 0.08
Nodes (16): seed_plans_and_entitlements(), close_all_connections(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), generate_tenant_id(), get_tenant_id_from_request(), health_check() (+8 more)

### Community 21 - "AsyncSession"
Cohesion: 0.11
Nodes (26): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+18 more)

### Community 22 - "Branch"
Cohesion: 0.11
Nodes (42): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+34 more)

### Community 23 - "sqlalchemy_ext_asyncio"
Cohesion: 0.06
Nodes (50): _deserialize_auth_user(), get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission() (+42 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.08
Nodes (42): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+34 more)

### Community 25 - "excel_import.py"
Cohesion: 0.10
Nodes (18): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location(), JobStatus, test_resolve_location_autocreate_when_missing() (+10 more)

### Community 26 - "apiClient"
Cohesion: 0.05
Nodes (130): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), AccountsOverviewPage() (+122 more)

### Community 27 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (71): verify_and_heal_chart_of_accounts(), PaymentAllocationItem, PaymentVoucherCreate, seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), get_all_hire_challans(), BillingClient, CompanyBankAccount (+63 more)

### Community 28 - "Account"
Cohesion: 0.06
Nodes (75): derive_financial_year(), normalize_financial_year(), _extract_vendor_voucher_tds(), get_master_ledger_summary(), list_billing_client_ledgers(), list_company_bank_account_ledgers(), list_driver_ledgers(), list_duties_and_taxes_ledgers() (+67 more)

### Community 29 - "home/service.py"
Cohesion: 0.08
Nodes (48): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+40 more)

### Community 30 - "errors.py"
Cohesion: 0.12
Nodes (11): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+3 more)

### Community 31 - "TestSIMTrackingWallet"
Cohesion: 0.14
Nodes (3): check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 32 - "control/service.py"
Cohesion: 0.12
Nodes (30): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+22 more)

### Community 33 - "create_purchase_bill"
Cohesion: 0.16
Nodes (13): PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_get_open_bills_for_vendor(), e2e_session(), test_hire_challan_integration_and_duplicate_prevention(), test_ineligible_blocked_itc_section_17_5() (+5 more)

### Community 34 - "io"
Cohesion: 0.19
Nodes (21): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+13 more)

### Community 35 - "fastag_import/service.py"
Cohesion: 0.16
Nodes (19): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+11 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.03
Nodes (85): Plan, Tenant, build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), resolve_navigation_suggestions(), classify_operational_intent() (+77 more)

### Community 38 - "transport/models.py"
Cohesion: 0.04
Nodes (100): CompanyBankAccountCreate, CompanyBankAccountResponse, ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance() (+92 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.14
Nodes (40): update_user_account(), ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse (+32 more)

### Community 40 - "fastag_import/router.py"
Cohesion: 0.23
Nodes (17): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+9 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.02
Nodes (213): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+205 more)

### Community 42 - "test_branch_job_import.py"
Cohesion: 0.15
Nodes (14): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), list_locations_page(), import_jobs_from_excel(), _normalize_header(), create_sample_excel() (+6 more)

### Community 43 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 44 - "accounting.py"
Cohesion: 0.19
Nodes (16): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+8 more)

### Community 45 - "statements/router.py"
Cohesion: 0.13
Nodes (29): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+21 more)

### Community 46 - "misc/service.py"
Cohesion: 0.06
Nodes (73): list_staff_imprest_ledgers(), _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate (+65 more)

### Community 47 - "button.tsx"
Cohesion: 0.04
Nodes (79): MasterLedgerPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage() (+71 more)

### Community 49 - "settings/router.py"
Cohesion: 0.05
Nodes (99): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+91 more)

### Community 50 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (11): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+3 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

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
Cohesion: 0.14
Nodes (8): TenantInactiveException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), invalidate_tenant_cache(), sanitize_company_code(), _verify_tenant_active(), test_sanitize_company_code()

### Community 57 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.05
Nodes (29): QuotaExceededException, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number(), parse_hc_entities_from_text() (+21 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.08
Nodes (36): fy_date_bounds(), CompanyVehicleAccountingSummary, TripProfitabilityItem, TripProfitabilityResponse, TruckPnLResponse, TruckPnLSummary, TruckPnLTripDrilldownItem, TruckPnLVehicleItem (+28 more)

### Community 59 - "fastag_import/schemas.py"
Cohesion: 0.17
Nodes (17): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput (+9 more)

### Community 60 - "transport/router.py"
Cohesion: 0.04
Nodes (104): resolve_write_office_id(), ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response() (+96 more)

### Community 61 - "ArrivalReport"
Cohesion: 0.23
Nodes (9): ArrivalReportCreate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_report_by_id(), ArrivalReport, test_arrival_lr_options_and_auto_series(), test_create_and_update_arrival_report() (+1 more)

### Community 62 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.16
Nodes (7): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 63 - "Location"
Cohesion: 0.06
Nodes (47): chat_with_copilot(), handle_record_prefill_intent(), ChatMessage, ChatRequest, test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved() (+39 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "test_consignee_consigner_location.py"
Cohesion: 0.20
Nodes (12): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee() (+4 more)

### Community 67 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (47): AIDraft, AIDraftStore, _build_job_idempotent_response(), _build_lr_idempotent_response(), confirm_job_draft(), confirm_lr_draft(), AIStatusResponse, ChatResponse (+39 more)

### Community 68 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "get_hc_register"
Cohesion: 0.35
Nodes (8): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (58): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+50 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (94): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef (+86 more)

### Community 74 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 75 - "EmailSetting"
Cohesion: 0.25
Nodes (7): update_api_center(), update_branch_details(), update_email(), update_fastag_cooldown(), get_email_setting(), update_email_setting(), EmailSetting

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

### Community 80 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.22
Nodes (11): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), e2e_session(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split() (+3 more)

### Community 83 - "StructuredCard"
Cohesion: 0.06
Nodes (48): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), get_active_lr_draft(), get_lr_guide_response(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool() (+40 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_internal_wa_api.py"
Cohesion: 0.24
Nodes (8): get_control_db(), get_current_tenant(), _make_service_token(), test_admin_and_employee_scoped_endpoints(), test_disabled_flag_blocks_all_requests(), test_inactive_user_and_unassigned_branch_blocked(), test_invalid_or_missing_service_token_rejected(), test_permissions_multibranch_driver_and_handoff()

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

### Community 95 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.29
Nodes (3): get_fastag_wallet_info(), test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "CompanySetting"
Cohesion: 0.14
Nodes (6): update_company(), CompanySettingUpdate, update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

### Community 100 - "ai/router.py"
Cohesion: 0.03
Nodes (55): is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), get_page_registry_entry(), parse_page_context(), extract_claim_tokens() (+47 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "test_auth.py"
Cohesion: 0.23
Nodes (12): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), update_existing_user(), test_demo_admin_auto_reactivation_on_login(), test_jwt_token_payload_and_tenant_isolation() (+4 more)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.20
Nodes (12): get_gsp_provider(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn() (+4 more)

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

### Community 178 - "TripAdvanceResponse"
Cohesion: 0.43
Nodes (8): TripAdvanceResponse, Config, get_trip_advance(), list_trip_advances(), serialize_trip_advance(), settle_trip_advance(), _trip_advance_load_options(), void_trip_advance()

### Community 181 - "DriverSettlementResponse"
Cohesion: 0.48
Nodes (7): DriverSettlementResponse, Config, _driver_settlement_load_options(), get_driver_settlement(), list_driver_settlements(), _serialize_driver_settlement(), void_driver_settlement()

### Community 182 - "hire-challan/page.tsx"
Cohesion: 0.06
Nodes (31): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+23 more)

### Community 183 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 185 - "matcher.py"
Cohesion: 0.27
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 186 - "asyncio"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "UserOfficeAssignment"
Cohesion: 0.11
Nodes (17): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserOfficeAssignment, audit_db(), test_activity_logging_records_exact_details() (+9 more)

### Community 192 - "generate_irn"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 197 - "tasks.py"
Cohesion: 0.22
Nodes (4): get_redis_client(), json_serial(), process_async_job(), WorkerSettings

### Community 198 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 200 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.21
Nodes (18): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense(), update_fastag_expense() (+10 more)

### Community 203 - "LR"
Cohesion: 0.11
Nodes (36): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+28 more)

### Community 206 - "Location"
Cohesion: 0.04
Nodes (41): _deser_role(), Entitlement, PlatformAdmin, Consignee, Consigner, Location, MarketVehicle, Role (+33 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "Voucher"
Cohesion: 0.09
Nodes (32): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+24 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1925 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **91 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `accounting.py` to `test_ai_perfect_tms_enhancements.py`, `excel_import.py`, `lr_draft_service.py`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `get_or_create_party_account`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `profile/service.py`, `auth/router.py`, `AsyncSession`, `Branch`, `sqlalchemy_ext_asyncio`, `excel_import.py`, `tenant_db/models.py`, `Account`, `home/service.py`, `control/service.py`, `create_purchase_bill`, `Tenant`, `transport/models.py`, `fastag-import-workspace.tsx`, `fastag_import/router.py`, `test_branch_job_import.py`, `statements/router.py`, `misc/service.py`, `settings/router.py`, `test_ai_phase4_job_and_challan.py`, `fastag_import/schemas.py`, `transport/router.py`, `ArrivalReport`, `Location`, `generate_irn`, `UserOfficeAssignment`, `test_consignee_consigner_location.py`, `test_ai_real_postgres_redis.py`, `get_hc_register`, `test_clean_hq_provisioning_and_no_null_rows`, `EmailSetting`, `LR`, `Location`, `test_transport_invoice_voucher_e2e.py`, `StructuredCard`, `test_internal_wa_api.py`, `Voucher`, `test_profile_and_notifications_resilience.py`, `CompanySetting`, `ai/router.py`, `test_auth.py`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Are the 644 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 644 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05176470588235294 - nodes in this community are weakly interconnected._
- **Why does `User` connect `fleet/router.py` to `test_ai_perfect_tms_enhancements.py`, `lr_draft_service.py`, `accounting.py`, `test_ai_phase3_lr_creation.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `profile/service.py`, `auth/router.py`, `AsyncSession`, `Branch`, `sqlalchemy_ext_asyncio`, `excel_import.py`, `tenant_db/models.py`, `Account`, `home/service.py`, `control/service.py`, `io`, `fastag_import/service.py`, `Tenant`, `transport/models.py`, `fastag-import-workspace.tsx`, `fastag_import/router.py`, `test_branch_job_import.py`, `accounting.py`, `statements/router.py`, `settings/router.py`, `test_ai_phase4_job_and_challan.py`, `fastag_import/schemas.py`, `transport/router.py`, `Location`, `generate_irn`, `UserOfficeAssignment`, `test_ai_real_postgres_redis.py`, `get_hc_register`, `test_clean_hq_provisioning_and_no_null_rows`, `EmailSetting`, `LR`, `Location`, `StructuredCard`, `test_internal_wa_api.py`, `CompanySetting`, `ai/router.py`, `test_auth.py`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 617 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 617 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08325624421831637 - nodes in this community are weakly interconnected._
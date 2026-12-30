# Graph Report - panther-tms-v2  (2026-12-30)

## Corpus Check
- 497 files · ~883,346 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5927 nodes · 26215 edges · 209 communities (111 shown, 98 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3588 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1494ae7b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- AppException
- typing
- trip_service.py
- log_activity
- test_ai_phase3_lr_creation.py
- fleet/router.py
- opening_balance_service.py
- Branch
- bank_statement_service.py
- statements/service.py
- accounts/router.py
- profile/router.py
- profile/service.py
- test_gps_tracking.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- main.py
- resolve_freight_tiger_token
- ensure_record_office_access
- internal_wa/router.py
- general/schemas.py
- test_branch_job_import.py
- apiClient
- tenant_db/models.py
- Account
- home/service.py
- register_error_handlers
- AsyncSession
- control/service.py
- settings/service.py
- io
- LR
- package.json
- Tenant
- Voucher
- fastag-import-workspace.tsx
- fastag_import/router.py
- consignment-360/page.tsx
- get_ai_status
- PantherKnowledgeEngine
- accounting.py
- statements/router.py
- misc/service.py
- button.tsx
- email_service.py
- settings/router.py
- transport/schemas.py
- test_performance_optimizations.py
- FreightTigerClient
- utils.ts
- payment-voucher/page.tsx
- lr-register/page.tsx
- tenancy.py
- auth/dependencies.py
- fleet/service.py
- test_auth.py
- transport/router.py
- create_purchase_bill
- GSPProviderInterface
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_ai_real_postgres_redis.py
- balance-sheet/page.tsx
- Client Component Flow (2)
- handle_conversational_job_booking
- Client Component Flow (3)
- normal-purchase/page.tsx
- Button
- test_clean_hq_provisioning_and_no_null_rows
- create_role
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- state-select.tsx
- gps-tracking-map.tsx
- update_email_settings
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- StructuredCard
- list_activity_logs
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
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
- seed_tally_chart_of_accounts_for_office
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
- tailwindcss
- Any
- test_activity_audit_log_system.py
- generate_irn
- trial-balance/page.tsx
- theme-context.tsx
- scripts
- fastag_expense_service.py
- LR
- Location
- Voucher

## God Nodes (most connected - your core abstractions)
1. `User` - 748 edges
2. `Branch` - 673 edges
3. `Tenant` - 265 edges
4. `apiClient()` - 239 edges
5. `PageHeader()` - 225 edges
6. `resolve_office_scope()` - 213 edges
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

## Communities (209 total, 98 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (27): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, rewrite_followup_query() (+19 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.04
Nodes (78): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+70 more)

### Community 2 - "AppException"
Cohesion: 0.05
Nodes (47): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+39 more)

### Community 3 - "typing"
Cohesion: 0.03
Nodes (41): compute_canonical_hash(), normalize_val(), clean_party_name(), extract_booking_entities_via_llm(), is_grounded_in_text(), is_lr_booking_intent(), is_valid_location_name(), is_valid_party_name() (+33 more)

### Community 4 - "trip_service.py"
Cohesion: 0.08
Nodes (60): fy_date_bounds(), normalize_financial_year(), DriverSettlementPreviewResponse, DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config (+52 more)

### Community 5 - "log_activity"
Cohesion: 0.05
Nodes (95): resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+87 more)

### Community 6 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.08
Nodes (38): create_load_type(), create_vehicle_type(), list_vehicle_types(), update_vehicle_type(), _build_job_response(), JobCreate, JobUpdate, LRCreate (+30 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.12
Nodes (53): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+45 more)

### Community 8 - "opening_balance_service.py"
Cohesion: 0.10
Nodes (48): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+40 more)

### Community 9 - "Branch"
Cohesion: 0.04
Nodes (67): Plan, Tenant, QuotaExceededException, handle_conversational_lr_booking(), confirm_lr_draft(), discard_active_lr_draft(), get_active_lr_draft(), Branch (+59 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (31): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+23 more)

### Community 11 - "statements/service.py"
Cohesion: 0.14
Nodes (33): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+25 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (79): check_entitlement_limit(), resolve_office_scope(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+71 more)

### Community 13 - "profile/router.py"
Cohesion: 0.14
Nodes (31): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+23 more)

### Community 14 - "profile/service.py"
Cohesion: 0.11
Nodes (35): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+27 more)

### Community 15 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (18): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+10 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.07
Nodes (16): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate (+8 more)

### Community 18 - "transport/service.py"
Cohesion: 0.04
Nodes (89): AppException, MarketVehicleCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), check_and_deduct_fastag_credit() (+81 more)

### Community 19 - "auth/router.py"
Cohesion: 0.14
Nodes (18): build_user_navigation(), get_me(), get_user_navigation(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+10 more)

### Community 20 - "main.py"
Cohesion: 0.08
Nodes (9): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root() (+1 more)

### Community 21 - "resolve_freight_tiger_token"
Cohesion: 0.22
Nodes (10): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+2 more)

### Community 22 - "ensure_record_office_access"
Cohesion: 0.08
Nodes (69): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+61 more)

### Community 23 - "internal_wa/router.py"
Cohesion: 0.10
Nodes (20): _decode_wa_service_jwt(), _extract_service_token(), get_wa_acting_office(), get_wa_acting_user(), get_wa_public_base_url(), get_wa_service_secret(), is_allowed_wa_callback(), is_wa_internal_enabled() (+12 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (50): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate (+42 more)

### Community 25 - "test_branch_job_import.py"
Cohesion: 0.21
Nodes (11): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates() (+3 more)

### Community 26 - "apiClient"
Cohesion: 0.05
Nodes (130): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), AccountsOverviewPage() (+122 more)

### Community 27 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (88): ensure_fastag_ledger_hierarchy(), verify_and_heal_chart_of_accounts(), TripExpenseCreate, TripExpenseLineInput, create_billing_client(), create_industry(), create_packing_method(), create_unit() (+80 more)

### Community 28 - "Account"
Cohesion: 0.06
Nodes (63): derive_financial_year(), create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+55 more)

### Community 29 - "home/service.py"
Cohesion: 0.11
Nodes (37): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+29 more)

### Community 30 - "register_error_handlers"
Cohesion: 0.19
Nodes (8): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db()

### Community 31 - "AsyncSession"
Cohesion: 0.14
Nodes (22): create_series_category(), create_series_master(), create_user(), delete_role(), delete_series_category(), delete_series_master(), list_series_categories(), set_default_series() (+14 more)

### Community 32 - "control/service.py"
Cohesion: 0.08
Nodes (41): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+33 more)

### Community 33 - "settings/service.py"
Cohesion: 0.16
Nodes (17): create_staff_recipient(), delete_staff_recipient(), list_users(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient() (+9 more)

### Community 34 - "io"
Cohesion: 0.25
Nodes (19): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+11 more)

### Community 35 - "LR"
Cohesion: 0.21
Nodes (17): get_unbilled_lrs(), get_all_lrs(), LR, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence() (+9 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.05
Nodes (40): detect_language(), resolve_navigation_suggestions(), is_instructional_inquiry(), classify_operational_intent(), test_api_context_suggestions_endpoint(), test_api_status_endpoint(), test_call_llm_handles_401_unauthorized(), test_call_llm_handles_429_rate_limit() (+32 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (78): CompanyBankAccountResponse, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoidVoucherRequest, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill() (+70 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.10
Nodes (31): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse, DLLookupResponse (+23 more)

### Community 40 - "fastag_import/router.py"
Cohesion: 0.11
Nodes (34): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+26 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.02
Nodes (213): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+205 more)

### Community 43 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 44 - "accounting.py"
Cohesion: 0.06
Nodes (44): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+36 more)

### Community 45 - "statements/router.py"
Cohesion: 0.24
Nodes (16): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+8 more)

### Community 46 - "misc/service.py"
Cohesion: 0.10
Nodes (37): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadResponse, ChargeHeadUpdate, EmployeeImprestActivationRequest (+29 more)

### Community 47 - "button.tsx"
Cohesion: 0.04
Nodes (79): MasterLedgerPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage() (+71 more)

### Community 48 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 49 - "settings/router.py"
Cohesion: 0.16
Nodes (27): get_permissions_schema(), map_user_to_list_item(), update_user(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+19 more)

### Community 50 - "transport/schemas.py"
Cohesion: 0.04
Nodes (65): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate (+57 more)

### Community 51 - "test_performance_optimizations.py"
Cohesion: 0.22
Nodes (13): bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default(), _mark_redis_down() (+5 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (13): detect_telecom_operator(), FreightTigerClient, check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip(), create_sim_trip(), simulate_sim_consent(), sync_sim_trip() (+5 more)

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
Cohesion: 0.08
Nodes (19): DuplicateResourceException, InternalServerException, RateLimitException, TenantInactiveException, TenantNotFoundException, ValidationException, generate_tenant_id(), get_tenant_by_company_code() (+11 more)

### Community 57 - "auth/dependencies.py"
Cohesion: 0.08
Nodes (43): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission() (+35 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.05
Nodes (75): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+67 more)

### Community 59 - "test_auth.py"
Cohesion: 0.22
Nodes (13): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), change_password(), update_existing_user(), test_demo_admin_auto_reactivation_on_login() (+5 more)

### Community 60 - "transport/router.py"
Cohesion: 0.04
Nodes (111): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+103 more)

### Community 61 - "create_purchase_bill"
Cohesion: 0.14
Nodes (21): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor() (+13 more)

### Community 63 - "Location"
Cohesion: 0.07
Nodes (38): ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved(), test_find_vehicle_dl01_searches_both_masters_and_lrs() (+30 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 67 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (56): AIDraft, AIDraftStore, build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft(), parse_job_entities_from_text() (+48 more)

### Community 68 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "handle_conversational_job_booking"
Cohesion: 0.21
Nodes (5): build_job_preview_card(), handle_conversational_job_booking(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft()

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

### Community 75 - "create_role"
Cohesion: 0.27
Nodes (10): create_role(), list_roles(), update_role(), RoleBase, RoleCreate, RoleResponse, RoleUpdate, create_new_role() (+2 more)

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

### Community 80 - "update_email_settings"
Cohesion: 0.22
Nodes (5): get_email_settings(), update_email_settings(), EmailSettingUpdate, get_email_setting(), update_email_setting()

### Community 83 - "StructuredCard"
Cohesion: 0.06
Nodes (49): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+41 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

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
Cohesion: 0.17
Nodes (5): BranchUpdate, CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 100 - "ai/router.py"
Cohesion: 0.04
Nodes (61): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), build_system_prompt(), format_page_registry_entry() (+53 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.19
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

### Community 182 - "hire-challan/page.tsx"
Cohesion: 0.06
Nodes (31): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+23 more)

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "test_activity_audit_log_system.py"
Cohesion: 0.08
Nodes (28): BillingClientResponse, check_series(), get_activity_filters(), get_activity_stats(), get_manual_series_ranges(), get_permissions_schema_endpoint(), import_default_series_template(), initialize_standard_series() (+20 more)

### Community 192 - "generate_irn"
Cohesion: 0.25
Nodes (7): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), get_tenant_db()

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
Cohesion: 0.19
Nodes (17): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+9 more)

### Community 203 - "LR"
Cohesion: 0.13
Nodes (28): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+20 more)

### Community 206 - "Location"
Cohesion: 0.04
Nodes (55): _deserialize_auth_user(), _deser_role(), Entitlement, PlatformAdmin, create_consignee(), create_consigner(), get_consignee(), get_consigner() (+47 more)

### Community 216 - "Voucher"
Cohesion: 0.09
Nodes (30): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), get_tax_categories() (+22 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1934 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **98 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `AppException`, `typing`, `log_activity`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `opening_balance_service.py`, `bank_statement_service.py`, `accounts/router.py`, `profile/router.py`, `profile/service.py`, `field_validator`, `transport/service.py`, `auth/router.py`, `ensure_record_office_access`, `internal_wa/router.py`, `general/schemas.py`, `test_branch_job_import.py`, `tenant_db/models.py`, `Account`, `home/service.py`, `AsyncSession`, `control/service.py`, `settings/service.py`, `LR`, `Tenant`, `Voucher`, `fastag_import/router.py`, `statements/router.py`, `misc/service.py`, `email_service.py`, `settings/router.py`, `auth/dependencies.py`, `test_auth.py`, `transport/router.py`, `create_purchase_bill`, `test_activity_audit_log_system.py`, `generate_irn`, `Location`, `test_ai_real_postgres_redis.py`, `handle_conversational_job_booking`, `test_clean_hq_provisioning_and_no_null_rows`, `LR`, `Location`, `update_email_settings`, `StructuredCard`, `Voucher`, `test_profile_and_notifications_resilience.py`, `test_company_nature.py`, `ai/router.py`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 591 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 591 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04262295081967213 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `AppException`, `typing`, `log_activity`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `Branch`, `bank_statement_service.py`, `accounts/router.py`, `profile/router.py`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `ensure_record_office_access`, `internal_wa/router.py`, `test_branch_job_import.py`, `tenant_db/models.py`, `Account`, `home/service.py`, `AsyncSession`, `control/service.py`, `settings/service.py`, `io`, `LR`, `Tenant`, `Voucher`, `fastag_import/router.py`, `get_ai_status`, `accounting.py`, `statements/router.py`, `email_service.py`, `settings/router.py`, `auth/dependencies.py`, `test_auth.py`, `create_purchase_bill`, `test_activity_audit_log_system.py`, `generate_irn`, `Location`, `test_ai_real_postgres_redis.py`, `handle_conversational_job_booking`, `test_clean_hq_provisioning_and_no_null_rows`, `create_role`, `LR`, `Location`, `update_email_settings`, `StructuredCard`, `list_activity_logs`, `ai/router.py`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 560 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 560 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04152923538230885 - nodes in this community are weakly interconnected._
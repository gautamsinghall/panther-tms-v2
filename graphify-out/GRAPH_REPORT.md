# Graph Report - panther-tms-v2  (2026-12-31)

## Corpus Check
- 499 files · ~886,579 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5956 nodes · 26391 edges · 226 communities (125 shown, 101 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3616 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9c98c876`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- AppException
- typing
- trip_service.py
- ensure_record_office_access
- test_ai_phase3_lr_creation.py
- fleet/router.py
- opening_balance_service.py
- lr_draft_service.py
- bank_statement_service.py
- statements/service.py
- accounts/router.py
- profile/router.py
- profile/service.py
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- base.py
- resolve_freight_tiger_token
- ensure_record_office_access
- auth/dependencies.py
- general/schemas.py
- session
- formatDate
- general/service.py
- Account
- home/service.py
- register_error_handlers
- AsyncSession
- control/router.py
- settings/service.py
- io
- fleet/service.py
- package.json
- Tenant
- Voucher
- fastag-import-workspace.tsx
- fastag_import/schemas.py
- consignment-360/page.tsx
- main.py
- PantherKnowledgeEngine
- fastag_import/service.py
- statements/router.py
- misc/service.py
- PageHeader
- email_service.py
- settings/router.py
- transport/schemas.py
- list_vendors
- FreightTigerClient
- master-ledger/page.tsx
- payment-voucher/page.tsx
- lr-register/page.tsx
- tenancy.py
- statements/router.py
- fleet/schemas.py
- test_auth.py
- transport/router.py
- pytest
- GSPProviderInterface
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_ai_real_postgres_redis.py
- accounting.py
- Client Component Flow (2)
- control/service.py
- Client Component Flow (3)
- general-purchase/page.tsx
- Button
- test_clean_hq_provisioning_and_no_null_rows
- test_arrival_reports_vendor_vouchers.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- lr-booking/page.tsx
- gps-tracking-map.tsx
- update_email_settings
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- StructuredCard
- AsyncSession
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_market_and_own_vehicle_e2e.py
- auth.ts
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- Docker Compose.Yml Component Flow (7)
- test_profile_and_notifications_resilience.py
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- BranchUpdate
- re
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- test_consignee_consigner_location.py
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
- transport_reports/router.py
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- hire-challan/page.tsx
- normal-purchase/page.tsx
- tailwindcss
- Any
- test_activity_audit_log_system.py
- generate_irn
- test_tenancy.py
- output_guards.py
- theme-context.tsx
- scripts
- daybook/page.tsx
- fastag_expense_service.py
- transport_reports/service.py
- tenant_db/models.py
- test_internal_wa_api.py
- TripAdvanceResponse
- get_group_company_ledger
- DriverSettlementResponse
- Voucher
- CacheControlMiddleware
- update_admin_settings
- sales-register/page.tsx
- get_permissions_schema

## God Nodes (most connected - your core abstractions)
1. `User` - 749 edges
2. `Branch` - 678 edges
3. `Tenant` - 263 edges
4. `apiClient()` - 241 edges
5. `PageHeader()` - 227 edges
6. `resolve_office_scope()` - 213 edges
7. `AppException` - 205 edges
8. `react` - 205 edges
9. `Button` - 195 edges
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
- `normalize_tenant_locations_background()` --indirect_call--> `session()`  [INFERRED]
  backend/app/main.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (226 total, 101 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (38): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, build_system_prompt() (+30 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.07
Nodes (34): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), _ensure_test_bank_account(), get_account_by_code(), preview_journal_voucher() (+26 more)

### Community 2 - "AppException"
Cohesion: 0.06
Nodes (45): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+37 more)

### Community 3 - "typing"
Cohesion: 0.03
Nodes (35): compute_canonical_hash(), normalize_val(), _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+27 more)

### Community 4 - "trip_service.py"
Cohesion: 0.14
Nodes (36): LinkedAdvanceSummaryItem, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements() (+28 more)

### Community 5 - "ensure_record_office_access"
Cohesion: 0.12
Nodes (46): ensure_record_office_access(), delete_billing_client(), delete_consignee(), delete_consigner(), delete_group_company(), delete_industry(), delete_load_type(), delete_location() (+38 more)

### Community 6 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.05
Nodes (63): create_vehicle_type(), list_vehicle_types(), get_arrival_report_register(), get_hire_challan_register(), get_lr_booking_register(), get_unbilled_lrs(), get_unused_series(), _build_job_response() (+55 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.08
Nodes (82): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+74 more)

### Community 8 - "opening_balance_service.py"
Cohesion: 0.06
Nodes (75): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), get_company_vehicle_accounting_summary(), post_company_vehicle_accounting_entry(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem (+67 more)

### Community 9 - "lr_draft_service.py"
Cohesion: 0.06
Nodes (33): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_valid_indian_vehicle(), is_valid_location_name(), is_valid_party_name() (+25 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (30): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+22 more)

### Community 11 - "statements/service.py"
Cohesion: 0.11
Nodes (31): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+23 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (92): check_entitlement_limit(), resolve_office_scope(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+84 more)

### Community 13 - "profile/router.py"
Cohesion: 0.14
Nodes (31): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+23 more)

### Community 14 - "profile/service.py"
Cohesion: 0.10
Nodes (38): get_gst_pan_client(), CompanySettingUpdate, TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch() (+30 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (43): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+35 more)

### Community 16 - "GstPanClient"
Cohesion: 0.18
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (10): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRResponse, LRUpdate (+2 more)

### Community 18 - "transport/service.py"
Cohesion: 0.04
Nodes (93): AppException, clean_vehicle_number(), GPSVehicleItem, MarketVehicleCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants() (+85 more)

### Community 19 - "auth/router.py"
Cohesion: 0.24
Nodes (15): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+7 more)

### Community 20 - "base.py"
Cohesion: 0.20
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 21 - "resolve_freight_tiger_token"
Cohesion: 0.36
Nodes (5): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, get_api_center_setting(), update_api_center_setting()

### Community 22 - "ensure_record_office_access"
Cohesion: 0.12
Nodes (40): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+32 more)

### Community 23 - "auth/dependencies.py"
Cohesion: 0.05
Nodes (58): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission() (+50 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (40): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsignerUpdate, GroupCompanyCreate, GroupCompanyLedgerResponse (+32 more)

### Community 25 - "session"
Cohesion: 0.09
Nodes (23): list_consignees(), list_consigners(), list_locations(), generate_lr_import_template(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates() (+15 more)

### Community 26 - "formatDate"
Cohesion: 0.06
Nodes (59): CompanyVehicleOption, FastagLedgerPage(), GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem (+51 more)

### Community 27 - "general/service.py"
Cohesion: 0.09
Nodes (54): create_billing_client(), create_consignee(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+46 more)

### Community 28 - "Account"
Cohesion: 0.05
Nodes (64): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+56 more)

### Community 29 - "home/service.py"
Cohesion: 0.08
Nodes (47): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+39 more)

### Community 30 - "register_error_handlers"
Cohesion: 0.19
Nodes (8): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db()

### Community 31 - "AsyncSession"
Cohesion: 0.13
Nodes (27): create_series_category(), create_user(), delete_role(), delete_series_category(), delete_series_master(), set_default_series(), update_series_category(), SeriesCategoryCreate (+19 more)

### Community 32 - "control/router.py"
Cohesion: 0.14
Nodes (19): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+11 more)

### Community 33 - "settings/service.py"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 34 - "io"
Cohesion: 0.24
Nodes (20): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+12 more)

### Community 35 - "fleet/service.py"
Cohesion: 0.11
Nodes (22): TripExpenseCategorySubtotal, TripExpenseRegisterItem, TripExpenseRegisterResponse, VehicleDocumentCreate, create_document(), delete_document(), delete_tyre(), _generate_advance_number() (+14 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (74): Entitlement, Plan, Tenant, resolve_navigation_suggestions(), is_instructional_inquiry(), is_lr_booking_intent(), call_llm(), get_ai_tenant_db() (+66 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (78): CompanyBankAccountCreate, CompanyBankAccountResponse, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate, calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment() (+70 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.08
Nodes (39): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse (+31 more)

### Community 40 - "fastag_import/schemas.py"
Cohesion: 0.27
Nodes (13): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput (+5 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.02
Nodes (175): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord (+167 more)

### Community 42 - "main.py"
Cohesion: 0.12
Nodes (12): TenantProvisionRequest, seed_plans_and_entitlements(), close_all_connections(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), health_check(), lifespan() (+4 more)

### Community 43 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 44 - "fastag_import/service.py"
Cohesion: 0.15
Nodes (20): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+12 more)

### Community 45 - "statements/router.py"
Cohesion: 0.23
Nodes (17): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+9 more)

### Community 46 - "misc/service.py"
Cohesion: 0.06
Nodes (74): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+66 more)

### Community 47 - "PageHeader"
Cohesion: 0.02
Nodes (159): Branch, CompanyBankAccount, INDIAN_BANKS, MasterLedgerPage(), AccountsOverviewPage(), VoucherRecord, ApiCenterData, DLApiPage() (+151 more)

### Community 48 - "email_service.py"
Cohesion: 0.14
Nodes (7): test_email_gateway(), EmailTestRequest, get_email_setting(), send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 49 - "settings/router.py"
Cohesion: 0.15
Nodes (32): create_role(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+24 more)

### Community 50 - "transport/schemas.py"
Cohesion: 0.04
Nodes (67): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response (+59 more)

### Community 51 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 52 - "FreightTigerClient"
Cohesion: 0.07
Nodes (7): detect_telecom_operator(), FreightTigerClient, check_sim_wallet_balance(), create_sim_trip(), SimWalletTransaction, TestSIMTrackingFreightTiger, TestSIMTrackingWallet

### Community 53 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 54 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 55 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 56 - "tenancy.py"
Cohesion: 0.19
Nodes (7): TenantInactiveException, TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), invalidate_tenant_cache(), _verify_tenant_active()

### Community 57 - "statements/router.py"
Cohesion: 0.25
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 58 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (45): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+37 more)

### Community 59 - "test_auth.py"
Cohesion: 0.24
Nodes (11): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), test_demo_admin_auto_reactivation_on_login(), test_jwt_token_payload_and_tenant_isolation(), test_non_demo_user_inactive_raises_error() (+3 more)

### Community 60 - "transport/router.py"
Cohesion: 0.05
Nodes (106): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_loading_slip_response(), _build_otc_response(), _build_shipment_status_email_html(), cancel_own_truck_challan() (+98 more)

### Community 61 - "pytest"
Cohesion: 0.06
Nodes (42): CreditDebitNoteCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_credit_debit_note() (+34 more)

### Community 63 - "Location"
Cohesion: 0.04
Nodes (48): PlatformAdmin, get_ai_status(), get_context_suggestions(), AIStatusResponse, ChatMessage, ChatRequest, ChatResponse, ContextSuggestionResponse (+40 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 67 - "test_ai_real_postgres_redis.py"
Cohesion: 0.04
Nodes (45): AIDraft, AIDraftStore, confirm_job_draft(), confirm_lr_draft(), ConfirmJobDraftRequest, ConfirmLRDraftRequest, AIOperationIdempotency, UserActivity (+37 more)

### Community 68 - "accounting.py"
Cohesion: 0.21
Nodes (15): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts() (+7 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.20
Nodes (7): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob(), DLTestRequest, test_dl_connection()

### Community 70 - "control/service.py"
Cohesion: 0.17
Nodes (11): WebhookEvent, create_postgres_database(), _default_locations_seeded(), initialize_tenant_schema_and_admin(), initiate_signup(), _insert_missing_default_locations(), normalize_tenant_locations(), process_razorpay_webhook_event() (+3 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "general-purchase/page.tsx"
Cohesion: 0.06
Nodes (43): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+35 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (105): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+97 more)

### Community 74 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 75 - "test_arrival_reports_vendor_vouchers.py"
Cohesion: 0.19
Nodes (12): ArrivalReportCreate, ArrivalReportUpdate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report() (+4 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "lr-booking/page.tsx"
Cohesion: 0.06
Nodes (42): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+34 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 83 - "StructuredCard"
Cohesion: 0.04
Nodes (80): get_user_assigned_office_ids(), anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_add_vehicle_driver_response(), _build_hc_idempotent_response(), build_how_to_lr_response(), build_human_handoff_response() (+72 more)

### Community 84 - "AsyncSession"
Cohesion: 0.18
Nodes (15): check_series(), create_series_master(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), import_default_series_template(), initialize_standard_series() (+7 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_market_and_own_vehicle_e2e.py"
Cohesion: 0.28
Nodes (13): _build_hire_challan_response(), _load_hcs(), CompanyVehicleCreate, DriverCreate, OwnTruckChallanCloseRequest, OwnTruckChallanCreate, create_company_vehicle(), create_driver() (+5 more)

### Community 88 - "auth.ts"
Cohesion: 0.03
Nodes (81): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES (+73 more)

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
Cohesion: 0.23
Nodes (6): get_account_net_dr_balance(), export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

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

### Community 100 - "re"
Cohesion: 0.05
Nodes (43): QuotaExceededException, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text() (+35 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "test_consignee_consigner_location.py"
Cohesion: 0.24
Nodes (10): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate, ConsignerBase, ConsignerCreate, ConsignerResponse, db_session() (+2 more)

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
Nodes (151): BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, IssuingOfficesPage(), EInvoiceRecord, IRNListPage(), EmployeeImprestPage() (+143 more)

### Community 178 - "transport_reports/router.py"
Cohesion: 0.36
Nodes (8): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series()

### Community 182 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 188 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "test_activity_audit_log_system.py"
Cohesion: 0.12
Nodes (15): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+7 more)

### Community 192 - "generate_irn"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 193 - "test_tenancy.py"
Cohesion: 0.23
Nodes (7): generate_tenant_id(), get_tenant_id_from_request(), sanitize_company_code(), test_generate_tenant_id(), test_get_tenant_id_from_headers(), test_sanitize_company_code(), test_tenant_engine_isolation()

### Community 197 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 198 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 200 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 201 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (18): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+10 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.28
Nodes (13): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+5 more)

### Community 206 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (65): _deserialize_auth_user(), _deser_role(), update_tyre(), get_pending_hire_challans(), _serialize_lr_invoice_items(), BillingClient, CompanyVehicle, Consignee (+57 more)

### Community 211 - "test_internal_wa_api.py"
Cohesion: 0.31
Nodes (7): get_control_db(), _make_service_token(), test_admin_and_employee_scoped_endpoints(), test_disabled_flag_blocks_all_requests(), test_inactive_user_and_unassigned_branch_blocked(), test_invalid_or_missing_service_token_rejected(), test_permissions_multibranch_driver_and_handoff()

### Community 212 - "TripAdvanceResponse"
Cohesion: 0.31
Nodes (10): TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, get_trip_advance(), list_trip_advances(), serialize_trip_advance(), settle_trip_advance() (+2 more)

### Community 214 - "get_group_company_ledger"
Cohesion: 0.25
Nodes (4): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), GroupCompany

### Community 215 - "DriverSettlementResponse"
Cohesion: 0.48
Nodes (7): DriverSettlementResponse, Config, _driver_settlement_load_options(), get_driver_settlement(), list_driver_settlements(), _serialize_driver_settlement(), void_driver_settlement()

### Community 216 - "Voucher"
Cohesion: 0.13
Nodes (20): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), test_exempt_general_invoice(), test_general_invoice_reporting_and_gst_statements(), test_general_invoice_tax_categories_0_5_18() (+12 more)

### Community 218 - "update_admin_settings"
Cohesion: 0.40
Nodes (5): update_admin_settings(), update_series_master(), update_user(), UserUpdate, update_existing_user()

### Community 219 - "sales-register/page.tsx"
Cohesion: 0.33
Nodes (3): SalesRegisterItem, SalesRegisterPage(), SalesRegisterResponse

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1950 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **101 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `transport/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `AppException`, `ensure_record_office_access`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `opening_balance_service.py`, `lr_draft_service.py`, `bank_statement_service.py`, `accounts/router.py`, `profile/router.py`, `profile/service.py`, `field_validator`, `transport/service.py`, `auth/router.py`, `ensure_record_office_access`, `auth/dependencies.py`, `session`, `Account`, `home/service.py`, `AsyncSession`, `settings/service.py`, `Tenant`, `Voucher`, `fastag_import/schemas.py`, `statements/router.py`, `misc/service.py`, `email_service.py`, `settings/router.py`, `transport_reports/router.py`, `statements/router.py`, `pytest`, `test_activity_audit_log_system.py`, `generate_irn`, `Location`, `test_ai_real_postgres_redis.py`, `control/service.py`, `test_clean_hq_provisioning_and_no_null_rows`, `test_arrival_reports_vendor_vouchers.py`, `tenant_db/models.py`, `update_email_settings`, `StructuredCard`, `AsyncSession`, `test_internal_wa_api.py`, `test_market_and_own_vehicle_e2e.py`, `Voucher`, `update_admin_settings`, `test_profile_and_notifications_resilience.py`, `re`, `test_consignee_consigner_location.py`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 592 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 592 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03296703296703297 - nodes in this community are weakly interconnected._
- **Why does `User` connect `fleet/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `AppException`, `ensure_record_office_access`, `test_ai_phase3_lr_creation.py`, `opening_balance_service.py`, `lr_draft_service.py`, `bank_statement_service.py`, `accounts/router.py`, `profile/router.py`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `ensure_record_office_access`, `auth/dependencies.py`, `session`, `Account`, `home/service.py`, `AsyncSession`, `settings/service.py`, `io`, `Tenant`, `Voucher`, `fastag_import/schemas.py`, `fastag_import/service.py`, `statements/router.py`, `email_service.py`, `settings/router.py`, `transport_reports/router.py`, `statements/router.py`, `test_auth.py`, `transport/router.py`, `pytest`, `Location`, `generate_irn`, `test_activity_audit_log_system.py`, `test_ai_real_postgres_redis.py`, `accounting.py`, `control/service.py`, `test_clean_hq_provisioning_and_no_null_rows`, `tenant_db/models.py`, `update_email_settings`, `StructuredCard`, `AsyncSession`, `test_internal_wa_api.py`, `update_admin_settings`, `get_permissions_schema`, `re`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 564 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 564 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07412587412587412 - nodes in this community are weakly interconnected._
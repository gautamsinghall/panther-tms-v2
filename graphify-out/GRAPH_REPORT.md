# Graph Report - panther-tms-v2  (2026-11-28)

## Corpus Check
- 450 files · ~733,950 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5038 nodes · 20161 edges · 215 communities (107 shown, 108 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 2592 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b8aa1eea`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- badge.tsx
- StructuredCard
- sqlalchemy
- AIDraftStore
- Button
- AsyncSession
- cn
- Fleet & Vehicle Maintenance Operations
- tools.py
- general-purchase/page.tsx
- tenancy.py
- transport/service.py
- User
- AsyncSession
- misc/router.py
- test_issuing_office_system.py
- General Consignor & Consignee Masters
- FreightTigerClient
- TestFASTagTracking
- errors.py
- general/router.py
- check_series_status
- chat_with_copilot
- react
- general/schemas.py
- formatCurrency
- tenant_db/models.py
- general-invoice/page.tsx
- reports/router.py
- home/service.py
- misc/schemas.py
- create_general_invoice
- misc/service.py
- transport_reports/service.py
- FASTag Toll & Tracking Service (6)
- settings/router.py
- accounts/service.py
- package.json
- auth/service.py
- FASTag Toll & Tracking Service (7)
- settings/service.py
- getStoredAuth
- control/service.py
- reports/service.py
- list_activity_logs
- test_job_origin_destination.py
- LR
- track_gps_single_vehicle
- test_ai_perfect_tms_enhancements.py
- Branch
- einvoicing/router.py
- test_sim_tracking_wallet.py
- Client Component Flow
- asyncio
- ai/router.py
- BaseDraftBackend
- Any
- statements/service.py
- transport/schemas.py
- accounts/schemas.py
- einvoicing/provider.py
- Any
- dependencies
- toast-provider.tsx
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- activity/page.tsx
- put
- session
- Client Component Flow (2)
- AsyncSession
- Client Component Flow (3)
- get_all_tenant_db_names
- PageHeader
- hire-challan/page.tsx
- create_employee
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- _resolve_or_create_location
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- PantherKnowledgeEngine
- uuid
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- create_primary_group
- test_loading_slip.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- dependencies.py
- Docker Compose.Yml Component Flow (7)
- test_transport_invoice_voucher_e2e.py
- Docker Compose.Yml Component Flow (8)
- Multi-Tenant Auth & Permissions (9)
- create_subgroup
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- create_tax_category
- update_primary_group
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
- Panther Logo.Jpg Component Flow
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- test_live_api.py
- update_subgroup
- test_issuing_office_system.py
- theme-context.tsx
- process_async_job
- scripts
- tailwindcss
- resolve_freight_tiger_token
- email_service.py
- test_phase6_exit_criteria.py
- CacheControlMiddleware
- master_ledger_service.py
- discard_active_lr_draft

## God Nodes (most connected - your core abstractions)
1. `User` - 575 edges
2. `Branch` - 326 edges
3. `Tenant` - 259 edges
4. `apiClient()` - 209 edges
5. `PageHeader()` - 204 edges
6. `react` - 182 edges
7. `Button` - 171 edges
8. `lucide-react` - 157 edges
9. `cn()` - 144 edges
10. `chat_with_copilot()` - 141 edges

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

## Communities (215 total, 108 thin omitted)

### Community 0 - "badge.tsx"
Cohesion: 0.03
Nodes (66): Branch, CompanyBankAccount, INDIAN_BANKS, AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm (+58 more)

### Community 1 - "StructuredCard"
Cohesion: 0.09
Nodes (25): build_job_preview_card(), build_add_vehicle_driver_response(), build_how_to_lr_response(), get_lr_explanation_markdown(), get_lr_guide_response(), get_safe_general_or_refusal_response(), NavigationSuggestion, StructuredCard (+17 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.10
Nodes (21): seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), lifespan(), normalize_tenant_locations_background(), seed_demo() (+13 more)

### Community 3 - "AIDraftStore"
Cohesion: 0.07
Nodes (15): AIDraft, AIDraftStore, anyio_backend(), assert_strict_isolation_guards(), get_pg_url(), test_real_postgres_cross_tenant_isolation(), test_real_postgres_hire_challan_financial_precision(), test_real_postgres_job_creation() (+7 more)

### Community 4 - "Button"
Cohesion: 0.05
Nodes (69): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+61 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (102): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html() (+94 more)

### Community 6 - "cn"
Cohesion: 0.04
Nodes (85): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+77 more)

### Community 7 - "Fleet & Vehicle Maintenance Operations"
Cohesion: 0.06
Nodes (91): create_document(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_trip_expense(), delete_tyre() (+83 more)

### Community 8 - "tools.py"
Cohesion: 0.05
Nodes (38): _matches_permission(), get_active_lr_draft(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), stream_chat_with_copilot(), event_generator(), execute_accounting_tool(), execute_branch_tool() (+30 more)

### Community 9 - "general-purchase/page.tsx"
Cohesion: 0.05
Nodes (36): ContraAccountOption, ContraType, LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption, EligibleInvoice (+28 more)

### Community 10 - "tenancy.py"
Cohesion: 0.12
Nodes (12): TenantInactiveException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code(), _verify_tenant_active() (+4 more)

### Community 11 - "transport/service.py"
Cohesion: 0.06
Nodes (58): AppException, ArrivalReportCreate, add_sim_trip_comment(), check_and_deduct_sim_credit(), close_sim_trip(), create_arrival_report(), create_company_vehicle(), create_driver() (+50 more)

### Community 12 - "User"
Cohesion: 0.04
Nodes (74): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+66 more)

### Community 13 - "AsyncSession"
Cohesion: 0.12
Nodes (35): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+27 more)

### Community 14 - "misc/router.py"
Cohesion: 0.16
Nodes (27): activate_employee_imprest_endpoint(), create_charge_head(), deactivate_employee_imprest_endpoint(), delete_account(), delete_charge_head(), delete_employee(), delete_group_in_primary(), delete_primary_group() (+19 more)

### Community 15 - "test_issuing_office_system.py"
Cohesion: 0.10
Nodes (22): get_current_company_admin(), require_permission(), _check_permission(), ForbiddenException, require_accounts_permission(), _check(), require_reports_permission(), _check() (+14 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.07
Nodes (65): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+57 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.08
Nodes (15): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+7 more)

### Community 19 - "errors.py"
Cohesion: 0.12
Nodes (13): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+5 more)

### Community 20 - "general/router.py"
Cohesion: 0.10
Nodes (51): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+43 more)

### Community 21 - "check_series_status"
Cohesion: 0.12
Nodes (19): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), ensure_series_table_schema(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc() (+11 more)

### Community 22 - "chat_with_copilot"
Cohesion: 0.05
Nodes (51): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), chat_with_copilot(), filter_nav_suggestions(), get_capabilities_list_markdown(), _log_ai_turn() (+43 more)

### Community 23 - "react"
Cohesion: 0.04
Nodes (129): BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationItem, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord (+121 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (46): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+38 more)

### Community 25 - "formatCurrency"
Cohesion: 0.03
Nodes (108): BalanceSheetPage(), LedgerReportPage(), TrialBalancePage(), OpeningBalanceDetailsPage(), OutstandingCreditorsPage(), OutstandingDebtorsPage(), TDSReturnPage(), Consignment360Content() (+100 more)

### Community 26 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (61): answer_line_question(), bulk_confirm_ready_lines(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess(), normalize_text() (+53 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "reports/router.py"
Cohesion: 0.17
Nodes (15): get_current_office(), get_current_user(), download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+7 more)

### Community 29 - "home/service.py"
Cohesion: 0.13
Nodes (30): get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), ActiveTransitMovement, BusinessOverviewData, CorridorVolume (+22 more)

### Community 30 - "misc/schemas.py"
Cohesion: 0.16
Nodes (21): create_account(), AccountBase, AccountCreate, AccountResponse, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+13 more)

### Community 31 - "create_general_invoice"
Cohesion: 0.09
Nodes (30): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), test_commercial_note_without_gst_adjustment() (+22 more)

### Community 32 - "misc/service.py"
Cohesion: 0.14
Nodes (30): create_group_in_primary(), GroupInPrimaryCreate, create_charge_head(), create_group_in_primary(), deactivate_employee_imprest(), delete_account(), delete_charge_head(), delete_employee() (+22 more)

### Community 33 - "transport_reports/service.py"
Cohesion: 0.19
Nodes (20): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+12 more)

### Community 34 - "FASTag Toll & Tracking Service (6)"
Cohesion: 0.10
Nodes (27): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, CompanySettingResponse, CompanySettingUpdate (+19 more)

### Community 35 - "settings/router.py"
Cohesion: 0.08
Nodes (68): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+60 more)

### Community 36 - "accounts/service.py"
Cohesion: 0.05
Nodes (86): confirm_and_post_line(), CompanyBankAccountCreate, CompanyBankAccountResponse, ContraVoucherCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate (+78 more)

### Community 37 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 38 - "auth/service.py"
Cohesion: 0.10
Nodes (30): build_user_navigation(), get_me(), get_user_navigation(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+22 more)

### Community 39 - "FASTag Toll & Tracking Service (7)"
Cohesion: 0.14
Nodes (38): get_gst_pan_client(), GSTLookupResponse, GSTTestRequest, GSTTestResponse, PANLookupResponse, PANTestRequest, PANTestResponse, RCLookupResponse (+30 more)

### Community 40 - "settings/service.py"
Cohesion: 0.07
Nodes (35): get_activity_filters(), create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_series_master() (+27 more)

### Community 41 - "getStoredAuth"
Cohesion: 0.03
Nodes (101): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchData, CompanySettingData, HireChallanOption (+93 more)

### Community 42 - "control/service.py"
Cohesion: 0.12
Nodes (30): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+22 more)

### Community 43 - "reports/service.py"
Cohesion: 0.13
Nodes (38): trigger_report_export(), BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse (+30 more)

### Community 45 - "test_job_origin_destination.py"
Cohesion: 0.20
Nodes (15): compute_canonical_hash(), HireChallanCreate, JobCreate, JobUpdate, create_hire_challan(), create_job(), get_all_jobs(), update_job() (+7 more)

### Community 46 - "LR"
Cohesion: 0.03
Nodes (71): Entitlement, QuotaExceededException, validate_and_update_job_draft(), handle_conversational_lr_booking(), confirm_lr_draft(), ConfirmLRDraftRequest, LRCreate, create_lr() (+63 more)

### Community 47 - "track_gps_single_vehicle"
Cohesion: 0.11
Nodes (11): extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db(), reverse_geocode_point(), track_gps_single_vehicle() (+3 more)

### Community 48 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (43): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, build_system_prompt() (+35 more)

### Community 49 - "Branch"
Cohesion: 0.04
Nodes (79): Plan, PlatformAdmin, Tenant, handle_conversational_job_booking(), resolve_or_create_job_location(), get_authorized_navigation_catalog(), sanitize_ai_output(), classify_operational_intent() (+71 more)

### Community 50 - "einvoicing/router.py"
Cohesion: 0.20
Nodes (10): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), CancelIRNRequest, EInvoiceResponse (+2 more)

### Community 51 - "test_sim_tracking_wallet.py"
Cohesion: 0.14
Nodes (4): check_sim_wallet_balance(), SIMTripRecord, SimWalletTransaction, TestSIMTrackingWallet

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "asyncio"
Cohesion: 0.17
Nodes (7): test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer(), test_get_contra_eligible_accounts(), test_invalid_account_type_rejection(), test_same_account_transfer_rejection()

### Community 54 - "ai/router.py"
Cohesion: 0.03
Nodes (84): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft() (+76 more)

### Community 56 - "Any"
Cohesion: 0.26
Nodes (7): _build_search_variants(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name(), get_consignment_360(), search_consignment_360_suggestions()

### Community 57 - "statements/service.py"
Cohesion: 0.24
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "transport/schemas.py"
Cohesion: 0.06
Nodes (62): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleCreate, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+54 more)

### Community 59 - "accounts/schemas.py"
Cohesion: 0.05
Nodes (64): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+56 more)

### Community 61 - "Any"
Cohesion: 0.07
Nodes (4): InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "activity/page.tsx"
Cohesion: 0.12
Nodes (20): ActivityLog, ActivityStats, FilterOptions, UserActivityLogPage(), FastagTrackingPage(), FastagTripSummary, LRSummary, computePathDistanceKm() (+12 more)

### Community 67 - "put"
Cohesion: 0.24
Nodes (10): update_account(), update_charge_head(), update_group_in_primary(), update_tax_category(), AccountUpdate, GroupInPrimaryUpdate, TaxCategoryUpdate, update_account() (+2 more)

### Community 68 - "session"
Cohesion: 0.09
Nodes (25): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _parse_date() (+17 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "AsyncSession"
Cohesion: 0.35
Nodes (8): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "get_all_tenant_db_names"
Cohesion: 0.33
Nodes (3): get_all_tenant_db_names(), rollback_migration(), run_migration()

### Community 73 - "PageHeader"
Cohesion: 0.05
Nodes (131): CompanyBankAccountsPage(), ContraVoucherPage(), CreditDebitNotesPage(), GeneralInvoicePage(), JournalVouchersPage(), MasterLedgerPage(), PaymentVoucherPage(), ProformaInvoicePage() (+123 more)

### Community 74 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 75 - "create_employee"
Cohesion: 0.60
Nodes (4): create_employee(), EmployeeMasterCreate, create_employee(), test_create_employee_with_banking_and_auto_code()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "_resolve_or_create_location"
Cohesion: 0.70
Nodes (3): _resolve_or_create_location(), test_resolve_location_autocreate_when_missing(), test_resolve_location_city_state_pincode()

### Community 83 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 84 - "uuid"
Cohesion: 0.06
Nodes (16): health_check(), root(), test_accounts_double_entry_reconciliation_and_void(), test_cross_tenant_and_cross_user_isolation(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e() (+8 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "create_primary_group"
Cohesion: 1.00
Nodes (3): create_primary_group(), PrimaryGroupCreate, create_primary_group()

### Community 88 - "test_loading_slip.py"
Cohesion: 0.09
Nodes (15): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate, _calculate_loading_slip_total() (+7 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "dependencies.py"
Cohesion: 0.47
Nodes (7): get_gst_input(), get_gst_output(), get_opening_balance_details(), get_os_creditor(), get_os_debtor(), get_tds_payable(), get_tds_return()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.12
Nodes (13): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), TaxCategory, e2e_session(), e2e_session(), e2e_session(), test_gta_rcm_transport_invoice() (+5 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "create_subgroup"
Cohesion: 1.00
Nodes (3): create_subgroup(), SubgroupInGroupCreate, create_subgroup()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "create_tax_category"
Cohesion: 1.00
Nodes (3): create_tax_category(), TaxCategoryCreate, create_tax_category()

### Community 104 - "update_primary_group"
Cohesion: 1.00
Nodes (3): update_primary_group(), PrimaryGroupUpdate, update_primary_group()

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 183 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 184 - "update_subgroup"
Cohesion: 1.00
Nodes (3): update_subgroup(), SubgroupInGroupUpdate, update_subgroup()

### Community 187 - "test_issuing_office_system.py"
Cohesion: 0.24
Nodes (15): get_unbilled_lrs(), UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping() (+7 more)

### Community 188 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 195 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 196 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 197 - "resolve_freight_tiger_token"
Cohesion: 0.22
Nodes (10): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+2 more)

### Community 204 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 210 - "master_ledger_service.py"
Cohesion: 0.07
Nodes (37): ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary(), get_or_create_party_account() (+29 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1707 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **108 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `StructuredCard`, `AIDraftStore`, `Fleet & Vehicle Maintenance Operations`, `tools.py`, `User`, `AsyncSession`, `misc/router.py`, `test_issuing_office_system.py`, `general/router.py`, `chat_with_copilot`, `tenant_db/models.py`, `reports/router.py`, `home/service.py`, `transport_reports/service.py`, `settings/router.py`, `accounts/service.py`, `auth/service.py`, `FASTag Toll & Tracking Service (7)`, `settings/service.py`, `control/service.py`, `reports/service.py`, `list_activity_logs`, `test_job_origin_destination.py`, `LR`, `test_ai_perfect_tms_enhancements.py`, `Branch`, `ai/router.py`, `accounts/schemas.py`, `test_issuing_office_system.py`, `session`, `AsyncSession`, `master_ledger_service.py`, `discard_active_lr_draft`, `uuid`, `dependencies.py`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Are the 514 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `get_current_company_admin()`) actually correct?**
  _`User` has 514 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `badge.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.029605263157894735 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `StructuredCard`, `AIDraftStore`, `AsyncSession`, `tools.py`, `transport/service.py`, `User`, `test_issuing_office_system.py`, `general/router.py`, `check_series_status`, `chat_with_copilot`, `general/schemas.py`, `tenant_db/models.py`, `reports/router.py`, `home/service.py`, `create_general_invoice`, `transport_reports/service.py`, `FASTag Toll & Tracking Service (6)`, `settings/router.py`, `accounts/service.py`, `auth/service.py`, `FASTag Toll & Tracking Service (7)`, `settings/service.py`, `control/service.py`, `test_job_origin_destination.py`, `LR`, `test_ai_perfect_tms_enhancements.py`, `ai/router.py`, `accounts/schemas.py`, `test_issuing_office_system.py`, `session`, `AsyncSession`, `master_ledger_service.py`, `test_loading_slip.py`, `test_transport_invoice_voucher_e2e.py`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 251 inferred relationships involving `Branch` (e.g. with `get_current_office()` and `get_user_office_context()`) actually correct?**
  _`Branch` has 251 INFERRED edges - model-reasoned connections that need verification._
- **Should `StructuredCard` be split into smaller, more focused modules?**
  _Cohesion score 0.0851063829787234 - nodes in this community are weakly interconnected._
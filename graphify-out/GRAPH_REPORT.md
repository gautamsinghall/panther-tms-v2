# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 510 files · ~903,123 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6022 nodes · 26986 edges · 215 communities (116 shown, 99 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3754 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8ab98e4c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- utils.ts
- tools.py
- settings/service.py
- accounts/schemas.py
- trip_service.py
- typing
- general/service.py
- misc/service.py
- hire-challan/page.tsx
- DataTable
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- AsyncSession
- get_company_setting
- tenant_db/models.py
- GstPanClient
- field_validator
- transport/service.py
- test_issuing_office_system.py
- transport/router.py
- test_general_invoice_voucher_e2e.py
- pytest
- ForbiddenException
- general/schemas.py
- session
- general-invoice/page.tsx
- Consigner
- Branch
- home/service.py
- fleet/service.py
- test_ai_phase3_lr_creation.py
- register_error_handlers
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/schemas.py
- dependencies
- TestFASTagTracking
- accounts/service.py
- fastag-import-workspace.tsx
- rag.py
- consignment-360/page.tsx
- fastag_expense_service.py
- Tenant
- _run_safe
- state-select.tsx
- ai/router.py
- PageHeader
- normal-purchase/page.tsx
- statements/service.py
- User
- transport/models.py
- FreightTigerClient
- AsyncSession
- test_clean_hq_provisioning_and_no_null_rows
- errors.py
- test_performance_optimizations.py
- test_party_duplicate_filters
- accounting.py
- test_company_nature.py
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- parser.py
- fastag_import/service.py
- Client Component Flow (2)
- TrialBalancePage
- Client Component Flow (3)
- test_ai_real_postgres_redis.py
- fleet/router.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- auth.ts
- gps-tracking-map.tsx
- DataTable
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- package.json
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_transport_invoice_voucher_e2e.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- GSPProviderInterface
- Docker Compose.Yml Component Flow (8)
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- Multi-Tenant Auth & Permissions (9)
- fastag_import/schemas.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- classify_intent_and_entities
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
- VehicleOwner
- journal-voucher/page.tsx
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
- test_profile_and_notifications_resilience.py
- resolve_freight_tiger_token
- main.py
- test_live_api.py
- cached_tenant_call
- output_guards.py
- update_tyre
- Any
- log_activity
- cancel_irn
- test_packing_job_series_branch_isolation_no_lr_and_vehicle_types
- test_otc_register_and_pending_otc_report
- match_batch_rows
- test_master_duplicate_filters.py
- theme-context.tsx
- get_group_company_ledger
- otc-register/page.tsx
- formatDate
- toast-provider.tsx
- scripts
- tailwindcss

## God Nodes (most connected - your core abstractions)
1. `User` - 754 edges
2. `Branch` - 739 edges
3. `Tenant` - 286 edges
4. `apiClient()` - 243 edges
5. `PageHeader()` - 228 edges
6. `resolve_office_scope()` - 218 edges
7. `AppException` - 212 edges
8. `react` - 212 edges
9. `Button` - 185 edges
10. `ensure_record_office_access()` - 174 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `chat_with_copilot()` --uses--> `NavigationSuggestion`  [INFERRED]
  backend/app/modules/ai/router.py → backend/app/modules/ai/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (215 total, 99 thin omitted)

### Community 0 - "utils.ts"
Cohesion: 0.05
Nodes (54): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse (+46 more)

### Community 1 - "tools.py"
Cohesion: 0.05
Nodes (52): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), build_how_to_lr_response(), _check_restricted_module_before_rag(), clear_chat_session(), _filter_history_for_office(), get_lr_explanation_markdown(), _guard_ai_security_policy() (+44 more)

### Community 2 - "settings/service.py"
Cohesion: 0.04
Nodes (53): _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc() (+45 more)

### Community 3 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (59): create_manual_fastag_ledger(), update_manual_fastag_ledger(), ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem (+51 more)

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (58): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+50 more)

### Community 5 - "typing"
Cohesion: 0.05
Nodes (46): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+38 more)

### Community 6 - "general/service.py"
Cohesion: 0.09
Nodes (51): create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), delete_billing_client(), delete_consignee(), delete_consigner() (+43 more)

### Community 7 - "misc/service.py"
Cohesion: 0.07
Nodes (70): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+62 more)

### Community 8 - "hire-challan/page.tsx"
Cohesion: 0.06
Nodes (37): CompanyVehicleRecord, CompanyVehiclesPageProps, DriverOption, OwnerOption, BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption (+29 more)

### Community 9 - "DataTable"
Cohesion: 0.06
Nodes (102): CompanyBankAccountsPage(), GeneralInvoicePage(), IssuingOfficesPage(), IRNListPage(), EmployeeImprestPage(), defaultInitialValues, EmployeeMasterPage(), EmployeeRecord (+94 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.16
Nodes (24): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+16 more)

### Community 11 - "reports/service.py"
Cohesion: 0.08
Nodes (56): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse, BankReconClearRequest (+48 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (70): check_entitlement_limit(), resolve_office_scope(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+62 more)

### Community 13 - "AsyncSession"
Cohesion: 0.19
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 14 - "get_company_setting"
Cohesion: 0.15
Nodes (32): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+24 more)

### Community 15 - "tenant_db/models.py"
Cohesion: 0.06
Nodes (28): _deserialize_auth_user(), get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), PlatformAdmin, initialize_tenant_schema_and_admin(), EntitlementLockedException (+20 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (5): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/service.py"
Cohesion: 0.06
Nodes (73): AppException, get_pending_otcs(), ArrivalReportCreate, LoadingSlipCreate, add_sim_trip_comment(), _allocate_otc_number(), _build_search_variants(), _calculate_loading_slip_total() (+65 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.08
Nodes (45): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+37 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (117): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response() (+109 more)

### Community 21 - "test_general_invoice_voucher_e2e.py"
Cohesion: 0.09
Nodes (33): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), test_commercial_note_without_gst_adjustment() (+25 more)

### Community 22 - "pytest"
Cohesion: 0.03
Nodes (74): ensure_fastag_ledger_hierarchy(), get_or_create_party_account(), verify_and_heal_chart_of_accounts(), CompanyBankAccountCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_company_bank_account(), _load_accs() (+66 more)

### Community 23 - "ForbiddenException"
Cohesion: 0.07
Nodes (44): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), _check_permission(), build_user_navigation() (+36 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.10
Nodes (36): BillingClientBase, BillingClientRef, BillingClientResponse, ConsigneeBase, ConsigneeResponse, GroupCompanyCreate, GroupCompanyLedgerResponse, GroupCompanyLedgerTransaction (+28 more)

### Community 25 - "session"
Cohesion: 0.07
Nodes (28): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+20 more)

### Community 26 - "general-invoice/page.tsx"
Cohesion: 0.04
Nodes (67): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+59 more)

### Community 27 - "Consigner"
Cohesion: 0.04
Nodes (59): _deser_role(), JobUpdate, LRCreate, LRUpdate, create_lr(), get_all_jobs(), get_all_lrs(), _serialize_lr_invoice_items() (+51 more)

### Community 28 - "Branch"
Cohesion: 0.12
Nodes (42): resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+34 more)

### Community 29 - "home/service.py"
Cohesion: 0.10
Nodes (37): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+29 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.08
Nodes (36): create_document(), update_document(), update_service(), update_vehicle_health(), CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TripProfitabilityItem (+28 more)

### Community 31 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.04
Nodes (47): QuotaExceededException, clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent() (+39 more)

### Community 32 - "register_error_handlers"
Cohesion: 0.09
Nodes (15): get_control_db(), _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), test_fastag_expense_summary_filters_vehicle_date_and_office() (+7 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.07
Nodes (53): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+45 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.07
Nodes (36): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_contra_voucher(), create_journal_voucher(), get_account_by_code(), preview_journal_voucher() (+28 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (42): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+34 more)

### Community 36 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 37 - "TestFASTagTracking"
Cohesion: 0.06
Nodes (19): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+11 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (71): CompanyBankAccountResponse, VoucherCreate, _assert_voucher_balanced(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment(), create_bth_payment() (+63 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.15
Nodes (31): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest, CompanySettingResponse (+23 more)

### Community 40 - "rag.py"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (159): CreditDebitNotesPage(), JournalVouchersPage(), loadData(), getSelectionStorageKey(), PurchaseRegisterPage(), loadPurchaseRegister(), loadSettings(), Consignment360Content() (+151 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.17
Nodes (17): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+9 more)

### Community 43 - "Tenant"
Cohesion: 0.04
Nodes (71): Plan, Tenant, get_authorized_navigation_catalog(), resolve_navigation_suggestions(), get_ai_tenant_db(), classify_operational_intent(), execute_hire_challan_tool(), execute_lr_tool() (+63 more)

### Community 44 - "_run_safe"
Cohesion: 0.21
Nodes (17): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+9 more)

### Community 45 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 46 - "ai/router.py"
Cohesion: 0.03
Nodes (74): build_job_preview_card(), handle_conversational_job_booking(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party() (+66 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (125): FastagLedgerPage(), AccountsOverviewPage(), ProformaInvoicePage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData (+117 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (58): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+50 more)

### Community 49 - "statements/service.py"
Cohesion: 0.04
Nodes (95): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), _as_utc_dt(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail() (+87 more)

### Community 50 - "User"
Cohesion: 0.10
Nodes (58): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+50 more)

### Community 51 - "transport/models.py"
Cohesion: 0.07
Nodes (20): auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), create_manual_fastag_trip(), get_fastag_trip_details(), list_fastag_trips(), parse_iso_or_utc(), record_tracking_ping(), simulate_sim_consent() (+12 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (15): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip() (+7 more)

### Community 54 - "AsyncSession"
Cohesion: 0.09
Nodes (43): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+35 more)

### Community 55 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.17
Nodes (8): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db(), test_extended_office_segregation_across_modules(), test_parth_ai_security_company_rbac_and_injection()

### Community 58 - "errors.py"
Cohesion: 0.09
Nodes (9): DuplicateResourceException, InternalServerException, RateLimitException, TenantInactiveException, ValidationException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code() (+1 more)

### Community 59 - "test_performance_optimizations.py"
Cohesion: 0.12
Nodes (13): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+5 more)

### Community 60 - "test_party_duplicate_filters"
Cohesion: 0.19
Nodes (9): create_billing_client(), create_consigner(), create_vendor(), _ensure_unique_party(), list_vendors(), normalize_and_resolve_route_lanes(), update_vendor(), test_vendor_full_lifecycle() (+1 more)

### Community 61 - "accounting.py"
Cohesion: 0.19
Nodes (15): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts() (+7 more)

### Community 62 - "test_company_nature.py"
Cohesion: 0.21
Nodes (5): CompanySettingUpdate, update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

### Community 63 - "ChatMessage"
Cohesion: 0.04
Nodes (63): detect_language(), chat_with_copilot(), detect_language_with_history(), get_active_lr_draft(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling() (+55 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 67 - "parser.py"
Cohesion: 0.27
Nodes (19): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+11 more)

### Community 68 - "fastag_import/service.py"
Cohesion: 0.14
Nodes (21): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+13 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "TrialBalancePage"
Cohesion: 0.40
Nodes (3): Balances(), GroupedBalance(), TrialBalancePage()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "test_ai_real_postgres_redis.py"
Cohesion: 0.04
Nodes (50): Entitlement, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent() (+42 more)

### Community 75 - "fleet/router.py"
Cohesion: 0.09
Nodes (53): create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), _csv_response(), delete_document(), delete_fastag_expense() (+45 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "auth.ts"
Cohesion: 0.03
Nodes (117): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), ActiveTab, DashboardPage() (+109 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "DataTable"
Cohesion: 0.03
Nodes (137): Branch, CompanyBankAccount, INDIAN_BANKS, BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory (+129 more)

### Community 83 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 84 - "settings/router.py"
Cohesion: 0.07
Nodes (72): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+64 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.19
Nodes (12): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split() (+4 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "master-ledger-workspace.tsx"
Cohesion: 0.10
Nodes (23): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+15 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "GSPProviderInterface"
Cohesion: 0.08
Nodes (15): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+7 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.43
Nodes (4): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do()

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "fastag_import/schemas.py"
Cohesion: 0.12
Nodes (19): FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+11 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "classify_intent_and_entities"
Cohesion: 0.10
Nodes (14): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+6 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "VehicleOwner"
Cohesion: 0.17
Nodes (14): CompanyVehicleUpdate, MarketVehicleCreate, MarketVehicleUpdate, create_company_vehicle(), create_market_vehicle(), create_vehicle_owner(), _ensure_unique_vehicle(), fetch_live_eway_bill() (+6 more)

### Community 143 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 182 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.21
Nodes (5): FastagWalletTransactionItem, get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 183 - "resolve_freight_tiger_token"
Cohesion: 0.15
Nodes (16): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+8 more)

### Community 184 - "main.py"
Cohesion: 0.04
Nodes (23): download_export_file(), get_export_job_status(), _verify_export_job_access(), get_redis_client(), json_serial(), WorkerSettings, test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup() (+15 more)

### Community 186 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 187 - "cached_tenant_call"
Cohesion: 0.24
Nodes (14): cached_tenant_call(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_profit_and_loss(), get_purchase_register() (+6 more)

### Community 188 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 189 - "update_tyre"
Cohesion: 0.27
Nodes (10): create_tyre(), update_tyre(), TyreBase, TyreCreate, TyreResponse, Config, TyreUpdate, create_tyre() (+2 more)

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "log_activity"
Cohesion: 0.14
Nodes (17): SeriesMasterCreate, create_series_master(), build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserActivity, test_activity_logging_records_exact_details() (+9 more)

### Community 192 - "cancel_irn"
Cohesion: 0.36
Nodes (5): cancel_irn(), generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 194 - "test_packing_job_series_branch_isolation_no_lr_and_vehicle_types"
Cohesion: 0.40
Nodes (4): create_vehicle_type(), list_vehicle_types(), VehicleType, test_packing_job_series_branch_isolation_no_lr_and_vehicle_types()

### Community 199 - "test_master_duplicate_filters.py"
Cohesion: 0.13
Nodes (21): BillingClientCreate, BillingClientUpdate, ConsigneeCreate, ConsigneeUpdate, ConsignerBase, ConsignerCreate, ConsignerResponse, ConsignerUpdate (+13 more)

### Community 201 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 202 - "get_group_company_ledger"
Cohesion: 0.38
Nodes (4): _assign_billing_clients(), create_group_company(), update_group_company(), GroupCompany

### Community 205 - "otc-register/page.tsx"
Cohesion: 0.18
Nodes (14): AVAILABLE_COLUMNS, ColumnConfig, formatOfficeName(), getDefaultFinancialYearDates(), OTCRegisterPage(), OTCRegisterRow, toOtcPrintRecord(), VehicleOption (+6 more)

### Community 206 - "formatDate"
Cohesion: 0.04
Nodes (49): DrCrRow, FastagExpenseContent(), FastagExpensePage(), FastagImportPage(), FastagImportPageInner(), AccountDashboardPage(), compact, Dashboard (+41 more)

### Community 210 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 214 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 216 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1961 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **99 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `transport/router.py` to `tools.py`, `settings/service.py`, `typing`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `AsyncSession`, `get_company_setting`, `tenant_db/models.py`, `VehicleOwner`, `test_issuing_office_system.py`, `pytest`, `ForbiddenException`, `session`, `Consigner`, `Branch`, `home/service.py`, `fleet/service.py`, `test_ai_phase3_lr_creation.py`, `register_error_handlers`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `Tenant`, `_run_safe`, `ai/router.py`, `statements/service.py`, `User`, `AsyncSession`, `test_clean_hq_provisioning_and_no_null_rows`, `main.py`, `test_performance_optimizations.py`, `cached_tenant_call`, `accounting.py`, `update_tyre`, `ChatMessage`, `cancel_irn`, `log_activity`, `parser.py`, `fastag_import/service.py`, `test_otc_register_and_pending_otc_report`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `settings/router.py`, `fastag_import/schemas.py`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 647 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 647 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `utils.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.04528158295281583 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `AsyncSession` to `tools.py`, `settings/service.py`, `accounts/schemas.py`, `typing`, `misc/service.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `AsyncSession`, `get_company_setting`, `tenant_db/models.py`, `VehicleOwner`, `transport/service.py`, `test_issuing_office_system.py`, `transport/router.py`, `test_general_invoice_voucher_e2e.py`, `pytest`, `ForbiddenException`, `session`, `Consigner`, `Branch`, `home/service.py`, `fleet/service.py`, `test_ai_phase3_lr_creation.py`, `register_error_handlers`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `Tenant`, `ai/router.py`, `statements/service.py`, `User`, `test_profile_and_notifications_resilience.py`, `test_clean_hq_provisioning_and_no_null_rows`, `main.py`, `test_performance_optimizations.py`, `cached_tenant_call`, `update_tyre`, `test_company_nature.py`, `ChatMessage`, `cancel_irn`, `log_activity`, `test_packing_job_series_branch_isolation_no_lr_and_vehicle_types`, `test_otc_register_and_pending_otc_report`, `test_master_duplicate_filters.py`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `settings/router.py`, `test_transport_invoice_voucher_e2e.py`, `fastag_import/schemas.py`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 624 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 624 INFERRED edges - model-reasoned connections that need verification._
- **Should `tools.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04811353409484251 - nodes in this community are weakly interconnected._
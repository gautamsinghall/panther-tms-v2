# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 531 files · ~910,712 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6091 nodes · 27812 edges · 207 communities (125 shown, 82 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 4020 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7577944d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- cn
- accounts/schemas.py
- series_service.py
- master_ledger_service.py
- trip_service.py
- re
- general/service.py
- misc/service.py
- panther-table/index.ts
- main.py
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- reports/router.py
- get_company_setting
- Job
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- transport/router.py
- test_general_invoice_voucher_e2e.py
- Account
- auth/dependencies.py
- general/schemas.py
- session
- control/service.py
- errors.py
- Branch
- home/service.py
- fleet/service.py
- tools.py
- create_purchase_bill
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/schemas.py
- dependencies
- TestFASTagTracking
- accounts/service.py
- fastag-import-workspace.tsx
- test_ai_perfect_tms_enhancements.py
- consignment-360/page.tsx
- fastag_expense_service.py
- pytest
- _run_safe
- state-select.tsx
- ai/router.py
- PageHeader
- normal-purchase/page.tsx
- statements/service.py
- User
- settings/service.py
- FreightTigerClient
- tenancy.py
- AsyncSession
- typing
- VehicleOwner
- AsyncSession
- einvoicing/service.py
- log_user_activity
- get_balance_sheet
- accounting.py
- test_company_nature.py
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- transport/models.py
- parser.py
- fastag_import/service.py
- Client Component Flow (2)
- opening_balance_service.py
- Client Component Flow (3)
- knowledge.py
- CompanyBankAccount
- balance-sheet/page.tsx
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
- test_gps_tracking.py
- test_transport_invoice_voucher_e2e.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- lr-status-drawer.tsx
- Docker Compose.Yml Component Flow (8)
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- Multi-Tenant Auth & Permissions (9)
- fastag_import/schemas.py
- email_service.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- test_direct_upload_without_issuer_account_records_dr_only
- ArrivalReport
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
- get_permissions_schema
- StaffEmailRecipient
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
- resolve_freight_tiger_token
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- output_guards.py
- serialize_batch
- TripExpense
- lr_draft_service.py
- update_email_settings
- discard_active_lr_draft
- process_async_job
- AIDraft
- query_activity_logs
- AsyncSession
- tenant_db/models.py
- test_clean_hq_provisioning_and_no_null_rows
- cancel_irn
- test_consignee_consigner_location.py
- theme-context.tsx
- test_live_api.py
- button.tsx
- Tenant
- toast-provider.tsx
- scripts
- tailwindcss
- matcher.py

## God Nodes (most connected - your core abstractions)
1. `Branch` - 757 edges
2. `User` - 754 edges
3. `Tenant` - 286 edges
4. `apiClient()` - 243 edges
5. `react` - 230 edges
6. `resolve_office_scope()` - 218 edges
7. `AppException` - 213 edges
8. `PageHeader()` - 205 edges
9. `cn()` - 195 edges
10. `Button` - 183 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `fastag_db()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_fastag_import_e2e.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (207 total, 82 thin omitted)

### Community 0 - "cn"
Cohesion: 0.03
Nodes (91): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+83 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.07
Nodes (49): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem (+41 more)

### Community 2 - "series_service.py"
Cohesion: 0.09
Nodes (33): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+25 more)

### Community 3 - "master_ledger_service.py"
Cohesion: 0.08
Nodes (41): derive_financial_year(), _as_utc_dt(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+33 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (56): DriverSettlementPreviewResponse, DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config (+48 more)

### Community 5 - "re"
Cohesion: 0.05
Nodes (37): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft() (+29 more)

### Community 6 - "general/service.py"
Cohesion: 0.07
Nodes (65): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+57 more)

### Community 7 - "misc/service.py"
Cohesion: 0.06
Nodes (77): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+69 more)

### Community 8 - "panther-table/index.ts"
Cohesion: 0.03
Nodes (179): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, CompanyVehicleOption, FastagLedgerPage(), GroupInPrimaryOption, LedgerStatementResponse (+171 more)

### Community 9 - "main.py"
Cohesion: 0.04
Nodes (22): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud() (+14 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.10
Nodes (40): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+32 more)

### Community 11 - "reports/service.py"
Cohesion: 0.15
Nodes (33): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse (+25 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (71): check_entitlement_limit(), resolve_office_scope(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+63 more)

### Community 13 - "reports/router.py"
Cohesion: 0.10
Nodes (30): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+22 more)

### Community 14 - "get_company_setting"
Cohesion: 0.12
Nodes (34): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+26 more)

### Community 15 - "Job"
Cohesion: 0.06
Nodes (48): create_vehicle_type(), list_vehicle_types(), _build_job_response(), HireChallanCreate, JobCreate, JobUpdate, LRCreate, LRUpdate (+40 more)

### Community 16 - "GstPanClient"
Cohesion: 0.18
Nodes (5): get_adaequare_client(), GstPanClient, test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (5): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (75): AppException, get_pending_otcs(), LoadingSlipCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total() (+67 more)

### Community 19 - "auth/router.py"
Cohesion: 0.12
Nodes (28): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+20 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (116): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+108 more)

### Community 21 - "test_general_invoice_voucher_e2e.py"
Cohesion: 0.11
Nodes (25): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, create_credit_debit_note(), create_general_invoice(), _prepare_general_invoice_payload(), test_commercial_note_without_gst_adjustment(), test_credit_note_over_adjustment_prevention() (+17 more)

### Community 22 - "Account"
Cohesion: 0.07
Nodes (32): create_manual_fastag_ledger(), ensure_fastag_ledger_hierarchy(), get_account_net_dr_balance(), seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), Account, BillingClient, GroupInPrimary (+24 more)

### Community 23 - "auth/dependencies.py"
Cohesion: 0.07
Nodes (44): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), _check_permission(), ForbiddenException (+36 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (55): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+47 more)

### Community 25 - "session"
Cohesion: 0.06
Nodes (37): list_consignees(), list_consigners(), list_locations(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header() (+29 more)

### Community 26 - "control/service.py"
Cohesion: 0.07
Nodes (43): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+35 more)

### Community 27 - "errors.py"
Cohesion: 0.07
Nodes (13): build_user_navigation(), initialize_tenant_schema_and_admin(), _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler() (+5 more)

### Community 28 - "Branch"
Cohesion: 0.14
Nodes (41): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+33 more)

### Community 29 - "home/service.py"
Cohesion: 0.11
Nodes (36): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+28 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.07
Nodes (40): fy_date_bounds(), normalize_financial_year(), update_service(), CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, RepairServiceCreate, RepairServiceUpdate (+32 more)

### Community 31 - "tools.py"
Cohesion: 0.06
Nodes (45): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), _filter_history_for_office(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+37 more)

### Community 32 - "create_purchase_bill"
Cohesion: 0.14
Nodes (21): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_market_vehicle_full_workflow_and_guards(), test_driver_advance_is_current_asset_not_immediate_expense() (+13 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.07
Nodes (50): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+42 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.08
Nodes (34): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_contra_voucher(), create_journal_voucher(), generate_voucher_number(), get_account_by_code(), e2e_session() (+26 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (39): CompanyVehicleAccountingCreate, DriverSettlementCreate, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, RepairServiceBase, RepairServiceResponse, Config (+31 more)

### Community 36 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 37 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (11): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+3 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (57): VoucherCreate, _assert_voucher_balanced(), calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment(), create_bth_payment() (+49 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.11
Nodes (29): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, CompanySettingResponse, DLLookupResponse, DLTestRequest (+21 more)

### Community 40 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (32): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, _dynamic_navigation_chunks() (+24 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (116): BillingClientItem, LedgerEntry, VoucherRecord, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage (+108 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.19
Nodes (17): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+9 more)

### Community 43 - "pytest"
Cohesion: 0.03
Nodes (71): _deserialize_auth_user(), _deser_role(), Entitlement, confirm_lr_draft(), ConfirmLRDraftRequest, AIOperationIdempotency, CompanyVehicle, Consignee (+63 more)

### Community 44 - "_run_safe"
Cohesion: 0.20
Nodes (18): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+10 more)

### Community 45 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 46 - "ai/router.py"
Cohesion: 0.04
Nodes (48): handle_conversational_job_booking(), is_job_cancel_intent(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), anonymize_system_context(), sanitize_chat_history_for_external_llm() (+40 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (179): CreditDebitNotesPage(), GeneralInvoicePage(), AccountsOverviewPage(), ProformaInvoicePage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem (+171 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (76): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption (+68 more)

### Community 49 - "statements/service.py"
Cohesion: 0.15
Nodes (31): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+23 more)

### Community 50 - "User"
Cohesion: 0.10
Nodes (59): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+51 more)

### Community 51 - "settings/service.py"
Cohesion: 0.10
Nodes (23): create_series_category(), test_email_gateway(), EmailTestRequest, SeriesCategoryCreate, create_series_category(), delete_existing_role(), delete_series_category(), get_activity_filters_service() (+15 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.10
Nodes (9): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, close_sim_trip(), create_sim_trip(), TestSimOperatorAndRealData (+1 more)

### Community 53 - "tenancy.py"
Cohesion: 0.09
Nodes (11): DuplicateResourceException, InternalServerException, RateLimitException, TenantInactiveException, TenantNotFoundException, ValidationException, get_tenant_by_company_code(), get_tenant_by_id() (+3 more)

### Community 54 - "AsyncSession"
Cohesion: 0.12
Nodes (33): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+25 more)

### Community 55 - "typing"
Cohesion: 0.09
Nodes (21): get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get() (+13 more)

### Community 56 - "VehicleOwner"
Cohesion: 0.23
Nodes (11): CompanyVehicleCreate, CompanyVehicleUpdate, create_company_vehicle(), create_market_vehicle(), create_vehicle_owner(), _ensure_unique_vehicle(), update_company_vehicle(), VehicleOwner (+3 more)

### Community 57 - "AsyncSession"
Cohesion: 0.18
Nodes (16): check_series(), create_series_master(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), import_default_series_template(), initialize_standard_series() (+8 more)

### Community 58 - "einvoicing/service.py"
Cohesion: 0.10
Nodes (14): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+6 more)

### Community 59 - "log_user_activity"
Cohesion: 0.18
Nodes (16): delete_role(), delete_series_category(), delete_series_master(), update_admin_settings(), update_role(), update_series_category(), update_series_master(), update_user() (+8 more)

### Community 60 - "get_balance_sheet"
Cohesion: 0.13
Nodes (23): _account_opening_dr_cr(), _classify_primary_group(), _effective_entry_clearance(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), _pack_bs_groups(), get_daybook() (+15 more)

### Community 61 - "accounting.py"
Cohesion: 0.22
Nodes (15): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts() (+7 more)

### Community 62 - "test_company_nature.py"
Cohesion: 0.15
Nodes (7): BranchUpdate, CompanySettingUpdate, EmailSettingResponse, EmailSettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 63 - "ChatMessage"
Cohesion: 0.07
Nodes (43): build_how_to_lr_response(), chat_with_copilot(), detect_language_with_history(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), get_lr_explanation_markdown(), get_lr_guide_response() (+35 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "transport/models.py"
Cohesion: 0.07
Nodes (16): check_and_deduct_sim_credit(), check_sim_wallet_balance(), parse_iso_or_utc(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), update_sim_trip(), FastagCooldown (+8 more)

### Community 67 - "parser.py"
Cohesion: 0.29
Nodes (16): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+8 more)

### Community 68 - "fastag_import/service.py"
Cohesion: 0.21
Nodes (16): StatementParseResult, _do(), _do(), _do(), _do(), FastagImportBatchResponse, FastagIssuerAccountResponse, create_issuer_account() (+8 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "opening_balance_service.py"
Cohesion: 0.16
Nodes (24): bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_opening_balance_details(), get_or_create_fy_config(), import_opening_balances() (+16 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "knowledge.py"
Cohesion: 0.12
Nodes (13): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+5 more)

### Community 73 - "CompanyBankAccount"
Cohesion: 0.20
Nodes (15): CompanyBankAccountCreate, CompanyBankAccountResponse, create_company_bank_account(), delete_company_bank_account(), get_company_bank_account(), get_default_bank_account_for_office(), list_company_bank_accounts(), lookup_ifsc() (+7 more)

### Community 74 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 75 - "fleet/router.py"
Cohesion: 0.09
Nodes (58): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+50 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "auth.ts"
Cohesion: 0.03
Nodes (115): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), ACTIONS, buildModuleDefinitionsFromNav() (+107 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "DataTable"
Cohesion: 0.04
Nodes (152): VoucherRecord, BranchItem, EInvoiceRecord, TaxpayerDetails, EmployeeRecord, defaultInitialValues, EmployeeRecord, DriverLedgerRow (+144 more)

### Community 83 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 84 - "settings/router.py"
Cohesion: 0.14
Nodes (32): create_role(), create_user(), map_user_to_list_item(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+24 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_gps_tracking.py"
Cohesion: 0.10
Nodes (20): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+12 more)

### Community 88 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.16
Nodes (13): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), update_transport_invoice(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm() (+5 more)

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
Nodes (22): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+14 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "lr-status-drawer.tsx"
Cohesion: 0.27
Nodes (7): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawer(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.25
Nodes (5): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "fastag_import/schemas.py"
Cohesion: 0.15
Nodes (17): _do(), _do(), FastagImportRowDecision, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput (+9 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "test_direct_upload_without_issuer_account_records_dr_only"
Cohesion: 0.22
Nodes (4): _build_icici_xlsx(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db(), test_direct_upload_without_issuer_account_records_dr_only()

### Community 104 - "ArrivalReport"
Cohesion: 0.18
Nodes (12): ArrivalReportCreate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report() (+4 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 178 - "resolve_freight_tiger_token"
Cohesion: 0.22
Nodes (10): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+2 more)

### Community 181 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 182 - "serialize_batch"
Cohesion: 0.22
Nodes (7): _do(), _do(), _do(), _do(), FastagImportRowResponse, serialize_batch(), _serialize_row()

### Community 183 - "TripExpense"
Cohesion: 0.38
Nodes (3): _sum_expense_buckets(), _sum_expense_buckets_6(), TripExpense

### Community 184 - "lr_draft_service.py"
Cohesion: 0.04
Nodes (42): compute_canonical_hash(), normalize_val(), clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry() (+34 more)

### Community 185 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 190 - "AIDraft"
Cohesion: 0.04
Nodes (9): AIDraft, AIDraftStore, BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend, build_job_preview_card(), test_real_redis_draft_persistence_and_locking() (+1 more)

### Community 191 - "query_activity_logs"
Cohesion: 0.20
Nodes (11): query_activity_logs(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility(), test_log_activity_sanitizes_zero_and_invalid_offices(), test_log_activity_with_complex_json_and_model_preservation(), test_lr_creation_activity_with_or_without_current_office() (+3 more)

### Community 193 - "AsyncSession"
Cohesion: 0.33
Nodes (10): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_otc_register(), get_pending_hc(), get_pending_otc() (+2 more)

### Community 194 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (29): AdminSetting, BankStatementImport, BankStatementLine, FastagAuditLog, FastagExpenseLine, FastagImportRow, FastagIssuerAccount, FastagPayerAlias (+21 more)

### Community 197 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.19
Nodes (7): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db(), test_parth_ai_security_company_rbac_and_injection()

### Community 198 - "cancel_irn"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 199 - "test_consignee_consigner_location.py"
Cohesion: 0.15
Nodes (3): db_session(), test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 201 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 203 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 206 - "button.tsx"
Cohesion: 0.03
Nodes (71): FastagImportPage(), FastagImportPageInner(), AuditLogItem, CarryForwardPreview, CATEGORIES, CategorySummary, ENTITY_TYPES, FRAMEWORKS (+63 more)

### Community 208 - "Tenant"
Cohesion: 0.04
Nodes (63): Plan, PlatformAdmin, Tenant, detect_language(), get_authorized_navigation_catalog(), get_active_lr_draft(), sanitize_ai_output(), execute_lr_tool() (+55 more)

### Community 210 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 214 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 216 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 221 - "matcher.py"
Cohesion: 0.31
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1954 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **82 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `accounts/schemas.py`, `series_service.py`, `master_ledger_service.py`, `re`, `misc/service.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `reports/router.py`, `get_company_setting`, `StaffEmailRecipient`, `Job`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `test_general_invoice_voucher_e2e.py`, `Account`, `auth/dependencies.py`, `general/schemas.py`, `session`, `control/service.py`, `errors.py`, `home/service.py`, `fleet/service.py`, `tools.py`, `create_purchase_bill`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `test_ai_perfect_tms_enhancements.py`, `pytest`, `_run_safe`, `ai/router.py`, `User`, `settings/service.py`, `AsyncSession`, `typing`, `lr_draft_service.py`, `AsyncSession`, `discard_active_lr_draft`, `log_user_activity`, `update_email_settings`, `get_balance_sheet`, `test_company_nature.py`, `ChatMessage`, `query_activity_logs`, `AsyncSession`, `tenant_db/models.py`, `test_clean_hq_provisioning_and_no_null_rows`, `cancel_irn`, `test_consignee_consigner_location.py`, `knowledge.py`, `CompanyBankAccount`, `fleet/router.py`, `Tenant`, `settings/router.py`, `test_transport_invoice_voucher_e2e.py`, `fastag_import/schemas.py`, `ArrivalReport`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Are the 643 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 643 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `cn` be split into smaller, more focused modules?**
  _Cohesion score 0.031578947368421054 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `re`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `reports/router.py`, `get_company_setting`, `StaffEmailRecipient`, `get_permissions_schema`, `Job`, `auth/router.py`, `Account`, `auth/dependencies.py`, `general/schemas.py`, `session`, `control/service.py`, `errors.py`, `Branch`, `home/service.py`, `fleet/service.py`, `tools.py`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `test_ai_perfect_tms_enhancements.py`, `pytest`, `_run_safe`, `ai/router.py`, `User`, `settings/service.py`, `AsyncSession`, `typing`, `lr_draft_service.py`, `AsyncSession`, `discard_active_lr_draft`, `log_user_activity`, `get_balance_sheet`, `accounting.py`, `update_email_settings`, `ChatMessage`, `query_activity_logs`, `AsyncSession`, `tenant_db/models.py`, `fastag_import/service.py`, `test_clean_hq_provisioning_and_no_null_rows`, `cancel_irn`, `opening_balance_service.py`, `knowledge.py`, `fleet/router.py`, `Tenant`, `settings/router.py`, `fastag_import/schemas.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 663 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 663 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06885245901639345 - nodes in this community are weakly interconnected._
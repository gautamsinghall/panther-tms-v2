# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 509 files · ~900,336 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5980 nodes · 26802 edges · 219 communities (123 shown, 96 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3822 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0e52b419`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- apiClient
- create_contra_voucher
- series_service.py
- test_phase6_exit_criteria.py
- trip_service.py
- ensure_record_office_access
- SeriesMaster
- Branch
- ai/router.py
- Any
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- resolve_office_scope
- profile/service.py
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- transport/router.py
- tools.py
- settings/service.py
- typing
- general/schemas.py
- otc-register/page.tsx
- test_live_api.py
- general/service.py
- tenant_db/models.py
- home/service.py
- test_otc_register_and_pending_otc_report
- statements/service.py
- control/router.py
- transport/schemas.py
- io
- fleet/schemas.py
- package.json
- test_ai_phase3_lr_creation.py
- accounts/service.py
- fastag-import-workspace.tsx
- rag.py
- consignment-360/page.tsx
- fastag_expense_service.py
- test_ai_perfect_tms_enhancements.py
- fastag_import/service.py
- cached_tenant_call
- misc/service.py
- PageHeader
- derive_financial_year
- test_transport_invoice_voucher_e2e.py
- test_gps_tracking.py
- list_vendors
- FreightTigerClient
- fleet/service.py
- utils.ts
- dependencies
- settings/router.py
- test_clean_hq_provisioning_and_no_null_rows
- create_purchase_bill
- trial-balance/page.tsx
- test_branch_job_import.py
- get_group_company_ledger
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- uuid
- test_ai_real_postgres_redis.py
- accounting.py
- Client Component Flow (2)
- einvoicing/router.py
- Client Component Flow (3)
- test_journal_voucher_e2e.py
- cn
- theme-context.tsx
- generate_report_export_job
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- general-invoice/page.tsx
- gps-tracking-map.tsx
- main.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- output_guards.py
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- email_service.py
- auth.ts
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- get_voucher_by_id
- Docker Compose.Yml Component Flow (7)
- Docker Compose.Yml Component Flow (8)
- fastag_import/schemas.py
- Multi-Tenant Auth & Permissions (9)
- CompanySetting
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- toast-provider.tsx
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
- CacheControlMiddleware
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
- scripts
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- TestFASTagTracking
- control/service.py
- tailwindcss
- AIDraftStore
- test_series_master_all_vouchers.py
- CompanyBankAccount
- intent_router.py
- master-ledger-workspace.tsx
- classify_intent_and_entities
- RedisDraftBackend
- test_issuing_office_system.py
- BaseDraftBackend
- InMemoryDraftBackend
- fastag_import/router.py
- test_loading_slip.py
- matcher.py
- daybook/page.tsx
- Any
- hc-register/page.tsx
- transport-invoice/page.tsx
- test_tenancy.py
- credit-debit-notes/page.tsx
- route-lanes-selector.tsx
- KnowledgeChunk
- User
- json_serial
- generate_lr_import_template
- register_error_handlers
- seed_tally_chart_of_accounts_for_office
- GeneralInvoiceCreate

## God Nodes (most connected - your core abstractions)
1. `User` - 753 edges
2. `Branch` - 747 edges
3. `Tenant` - 285 edges
4. `apiClient()` - 243 edges
5. `PageHeader()` - 229 edges
6. `resolve_office_scope()` - 218 edges
7. `react` - 212 edges
8. `AppException` - 204 edges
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
- `test_series_allocation_and_manual_enforcement()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_series_master_all_vouchers.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (219 total, 96 thin omitted)

### Community 0 - "apiClient"
Cohesion: 0.04
Nodes (177): BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, IssuingOfficesPage(), EInvoiceRecord, IRNListPage(), EmployeeRecord (+169 more)

### Community 1 - "create_contra_voucher"
Cohesion: 0.11
Nodes (22): ContraVoucherCreate, create_contra_voucher(), get_account_by_code(), update_contra_voucher(), update_journal_voucher(), LedgerEntry, e2e_session(), test_bank_to_bank_transfer_with_charges() (+14 more)

### Community 2 - "series_service.py"
Cohesion: 0.12
Nodes (21): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+13 more)

### Community 3 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (54): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripContextByHCResponse (+46 more)

### Community 5 - "ensure_record_office_access"
Cohesion: 0.10
Nodes (58): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+50 more)

### Community 6 - "SeriesMaster"
Cohesion: 0.04
Nodes (70): _deser_role(), import_lrs_from_excel(), _normalize_lr_header(), _resolve_or_create_location(), _build_job_response(), JobCreate, JobUpdate, LRCreate (+62 more)

### Community 7 - "Branch"
Cohesion: 0.09
Nodes (64): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+56 more)

### Community 8 - "ai/router.py"
Cohesion: 0.02
Nodes (95): is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), build_system_prompt(), format_page_registry_entry(), get_page_registry_entry() (+87 more)

### Community 9 - "Any"
Cohesion: 0.10
Nodes (21): get_pending_otcs(), _build_search_variants(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), create_arrival_report(), _fmt_city(), _fmt_date(), _fmt_money() (+13 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.12
Nodes (36): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+28 more)

### Community 11 - "reports/service.py"
Cohesion: 0.09
Nodes (53): mark_bank_entry_cleared_endpoint(), mark_bank_entry_uncleared_endpoint(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem (+45 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (70): check_entitlement_limit(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+62 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.08
Nodes (55): resolve_office_scope(), change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup() (+47 more)

### Community 14 - "profile/service.py"
Cohesion: 0.14
Nodes (26): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+18 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (41): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem (+33 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (66): AppException, MarketVehicleCreate, add_sim_trip_comment(), _allocate_otc_number(), cancel_own_truck_challan(), check_and_deduct_fastag_credit(), close_lr_workflow(), close_own_truck_challan() (+58 more)

### Community 19 - "auth/router.py"
Cohesion: 0.13
Nodes (27): get_me(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse, TokenResponse, UserAuthSummary (+19 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (115): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+107 more)

### Community 21 - "tools.py"
Cohesion: 0.03
Nodes (123): get_user_assigned_office_ids(), Plan, Tenant, detect_language(), get_authorized_navigation_catalog(), resolve_navigation_suggestions(), build_add_vehicle_driver_response(), clear_chat_session() (+115 more)

### Community 22 - "settings/service.py"
Cohesion: 0.10
Nodes (27): create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), _format_recipient_response() (+19 more)

### Community 23 - "typing"
Cohesion: 0.03
Nodes (80): _deserialize_auth_user(), get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission() (+72 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (50): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+42 more)

### Community 25 - "otc-register/page.tsx"
Cohesion: 0.24
Nodes (9): AVAILABLE_COLUMNS, ColumnConfig, formatOfficeName(), getDefaultFinancialYearDates(), OTCRegisterPage(), OTCRegisterRow, toOtcPrintRecord(), VehicleOption (+1 more)

### Community 26 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 27 - "general/service.py"
Cohesion: 0.08
Nodes (57): create_billing_client(), create_consignee(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+49 more)

### Community 28 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (109): _as_utc_dt(), create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail() (+101 more)

### Community 29 - "home/service.py"
Cohesion: 0.10
Nodes (32): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+24 more)

### Community 31 - "statements/service.py"
Cohesion: 0.13
Nodes (34): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+26 more)

### Community 32 - "control/router.py"
Cohesion: 0.16
Nodes (19): create_subscription(), get_tenant_info(), list_plans(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest, CreateSubscriptionResponse (+11 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.06
Nodes (61): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+53 more)

### Community 34 - "io"
Cohesion: 0.23
Nodes (20): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+12 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (42): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+34 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.09
Nodes (24): handle_conversational_lr_booking(), confirm_lr_draft(), ConfirmLRDraftRequest, anyio_backend(), test_atomic_database_idempotency_record_created(), test_concurrent_confirmation_distributed_lock(), test_conversational_lr_creation_hinglish(), test_conversational_lr_creation_multiturn_english() (+16 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.07
Nodes (43): VoucherCreate, _assert_voucher_balanced(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment(), create_bth_payment(), create_payment_against_purchase(), create_payment_voucher() (+35 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.10
Nodes (46): sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse (+38 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.02
Nodes (207): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+199 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.23
Nodes (15): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+7 more)

### Community 43 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.10
Nodes (9): rewrite_followup_query(), test_bilingual_glossary_enrichment(), test_frontend_pages_knowledge_chunks(), test_lr_nine_statuses_in_knowledge(), test_missing_enums_knowledge_chunks(), test_output_guards_expanded_document_ids(), test_page_registry_all_modules_and_dynamic_fallback(), test_synonym_map_multilingual_expansion() (+1 more)

### Community 44 - "fastag_import/service.py"
Cohesion: 0.13
Nodes (22): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+14 more)

### Community 45 - "cached_tenant_call"
Cohesion: 0.13
Nodes (29): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), cached_tenant_call(), _get_redis(), get_tenant_cache_version() (+21 more)

### Community 46 - "misc/service.py"
Cohesion: 0.06
Nodes (71): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+63 more)

### Community 47 - "PageHeader"
Cohesion: 0.02
Nodes (165): CompanyVehicleOption, FastagLedgerPage(), GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem (+157 more)

### Community 48 - "derive_financial_year"
Cohesion: 0.14
Nodes (25): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), get_trip_profitability_report(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv() (+17 more)

### Community 49 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.12
Nodes (16): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_receipt_against_invoice(), create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), test_general_invoice_tax_categories_0_5_18(), test_general_invoice_void_protection_and_reversal(), test_inter_state_general_invoice_and_bill_wise_settlement() (+8 more)

### Community 50 - "test_gps_tracking.py"
Cohesion: 0.12
Nodes (17): GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle() (+9 more)

### Community 51 - "list_vendors"
Cohesion: 0.29
Nodes (5): create_vendor(), normalize_and_resolve_route_lanes(), update_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (14): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance() (+6 more)

### Community 53 - "fleet/service.py"
Cohesion: 0.09
Nodes (32): CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate (+24 more)

### Community 54 - "utils.ts"
Cohesion: 0.04
Nodes (110): FleetDoc, FleetDocumentsPage(), DriverLedgerReportPage(), DriverSettlementPage(), DriverSettlementRow, PreviewData, RepairServicePage(), ServiceRecord (+102 more)

### Community 55 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 56 - "settings/router.py"
Cohesion: 0.12
Nodes (38): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+30 more)

### Community 57 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 58 - "create_purchase_bill"
Cohesion: 0.14
Nodes (20): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_tds_194i_206aa_double_deduction_and_charge_head_mapping(), test_driver_advance_is_current_asset_not_immediate_expense() (+12 more)

### Community 59 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 61 - "test_branch_job_import.py"
Cohesion: 0.09
Nodes (21): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), import_jobs_from_excel(), _normalize_header(), _parse_date(), create_sample_excel() (+13 more)

### Community 62 - "get_group_company_ledger"
Cohesion: 0.24
Nodes (5): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), update_group_company(), GroupCompany

### Community 63 - "Location"
Cohesion: 0.05
Nodes (56): PlatformAdmin, build_how_to_lr_response(), chat_with_copilot(), detect_language_with_history(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), get_lr_explanation_markdown() (+48 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "uuid"
Cohesion: 0.06
Nodes (12): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+4 more)

### Community 67 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (63): Entitlement, AIDraft, compute_canonical_hash(), build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number(), parse_hc_entities_from_text() (+55 more)

### Community 68 - "accounting.py"
Cohesion: 0.17
Nodes (17): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+9 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "einvoicing/router.py"
Cohesion: 0.36
Nodes (5): cancel_irn(), generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "test_journal_voucher_e2e.py"
Cohesion: 0.13
Nodes (18): JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), generate_voucher_number(), preview_journal_voucher(), journal_session(), test_accrued_income_accounting() (+10 more)

### Community 73 - "cn"
Cohesion: 0.03
Nodes (88): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef (+80 more)

### Community 74 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 75 - "generate_report_export_job"
Cohesion: 0.18
Nodes (8): get_export_job_status(), trigger_report_export(), ExportJobResponse, generate_report_export_job(), get_redis_client(), json_serial(), process_async_job(), WorkerSettings

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "main.py"
Cohesion: 0.14
Nodes (14): provision_new_tenant(), TenantProvisionRequest, provision_tenant(), seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker() (+6 more)

### Community 83 - "output_guards.py"
Cohesion: 0.27
Nodes (4): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), _norm()

### Community 84 - "settings/router.py"
Cohesion: 0.11
Nodes (30): ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem, AdminSettingResponse, AdminSettingsBulkUpdate, AssignedOfficeInfo (+22 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "auth.ts"
Cohesion: 0.03
Nodes (113): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), SeriesMasterPage(), UsersPage() (+105 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "get_voucher_by_id"
Cohesion: 0.15
Nodes (16): CreditDebitNoteCreate, VoidVoucherRequest, create_credit_debit_note(), get_eligible_invoices_for_note(), get_voucher_by_id(), post_draft_journal_voucher(), reverse_journal_voucher(), void_voucher() (+8 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "fastag_import/schemas.py"
Cohesion: 0.15
Nodes (18): FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+10 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 100 - "CompanySetting"
Cohesion: 0.15
Nodes (9): update_company(), CompanySettingUpdate, get_email_setting(), update_company_setting(), update_email_setting(), CompanySetting, EmailSetting, db_session() (+1 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 104 - "einvoicing/service.py"
Cohesion: 0.09
Nodes (15): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+7 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 178 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 181 - "TestFASTagTracking"
Cohesion: 0.08
Nodes (12): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTripCreate, auto_sync_all_in_transit_fastag() (+4 more)

### Community 182 - "control/service.py"
Cohesion: 0.20
Nodes (8): WebhookEvent, create_postgres_database(), _default_locations_seeded(), initialize_tenant_schema_and_admin(), _insert_missing_default_locations(), normalize_tenant_locations(), process_razorpay_webhook_event(), seed_default_locations()

### Community 183 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 184 - "AIDraftStore"
Cohesion: 0.15
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 185 - "test_series_master_all_vouchers.py"
Cohesion: 0.27
Nodes (10): SeriesMasterCreate, SeriesMasterUpdate, create_series_master(), update_series_master(), test_delete_series_rules_used_and_automatic_replacement(), test_initialize_all_standard_series(), test_purchase_and_voucher_schemas_support_selected_series_and_allocation(), test_series_month_count_and_number_length() (+2 more)

### Community 186 - "CompanyBankAccount"
Cohesion: 0.14
Nodes (14): CompanyBankAccountCreate, CompanyBankAccountResponse, calculate_bank_account_balance(), create_company_bank_account(), get_company_bank_account(), list_company_bank_accounts(), lookup_ifsc(), mask_account_number() (+6 more)

### Community 187 - "intent_router.py"
Cohesion: 0.13
Nodes (6): clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult

### Community 188 - "master-ledger-workspace.tsx"
Cohesion: 0.10
Nodes (22): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+14 more)

### Community 189 - "classify_intent_and_entities"
Cohesion: 0.15
Nodes (8): classify_intent_and_entities(), test_english_50_cases_intent_and_slots(), test_hindi_hinglish_16_cases(), test_unseen_20_paraphrases(), test_job_creation_routed_to_how_to_guide(), test_lr_creation_routed_to_how_to_guide(), test_intent_router_new_intents_english_hindi(), test_language_detection_devanagari_and_greetings()

### Community 191 - "test_issuing_office_system.py"
Cohesion: 0.15
Nodes (15): delete_series_master(), build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+7 more)

### Community 194 - "fastag_import/router.py"
Cohesion: 0.18
Nodes (19): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+11 more)

### Community 195 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 196 - "matcher.py"
Cohesion: 0.15
Nodes (7): build_dedup_key(), compute_fallback_hash(), match_batch_rows(), export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do()

### Community 197 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 199 - "hc-register/page.tsx"
Cohesion: 0.24
Nodes (9): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, OwnerOption (+1 more)

### Community 200 - "transport-invoice/page.tsx"
Cohesion: 0.20
Nodes (8): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord

### Community 201 - "test_tenancy.py"
Cohesion: 0.28
Nodes (6): generate_tenant_id(), sanitize_company_code(), test_generate_tenant_id(), test_get_tenant_id_from_headers(), test_sanitize_company_code(), test_tenant_engine_isolation()

### Community 202 - "credit-debit-notes/page.tsx"
Cohesion: 0.22
Nodes (7): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord

### Community 203 - "route-lanes-selector.tsx"
Cohesion: 0.31
Nodes (7): formatLocationLabel(), LocationApiRow, RouteLanePayload, RouteLanesSelector(), RouteLanesSelectorProps, toSelectOption(), SearchableSelectOption

### Community 204 - "KnowledgeChunk"
Cohesion: 0.29
Nodes (4): _dynamic_navigation_chunks(), KnowledgeChunk, sanitize_chunk_text(), _tms_knowledge_chunks()

### Community 205 - "User"
Cohesion: 0.12
Nodes (41): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+33 more)

### Community 211 - "register_error_handlers"
Cohesion: 0.19
Nodes (7): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), test_vendor_and_vehicle_owner_multiple_route_lanes()

### Community 216 - "GeneralInvoiceCreate"
Cohesion: 0.15
Nodes (18): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, create_general_invoice(), test_exempt_general_invoice(), test_general_invoice_reporting_and_gst_statements(), test_intra_state_general_invoice_fcm(), test_balance_sheet_prior_fy_cutover_warning() (+10 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1935 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **96 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `create_contra_voucher`, `series_service.py`, `ensure_record_office_access`, `SeriesMaster`, `ai/router.py`, `Any`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `resolve_office_scope`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `tools.py`, `settings/service.py`, `typing`, `general/schemas.py`, `tenant_db/models.py`, `home/service.py`, `test_otc_register_and_pending_otc_report`, `test_ai_phase3_lr_creation.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `test_ai_perfect_tms_enhancements.py`, `cached_tenant_call`, `misc/service.py`, `test_transport_invoice_voucher_e2e.py`, `control/service.py`, `settings/router.py`, `test_clean_hq_provisioning_and_no_null_rows`, `CompanyBankAccount`, `create_purchase_bill`, `test_series_master_all_vouchers.py`, `test_branch_job_import.py`, `Location`, `test_issuing_office_system.py`, `fastag_import/router.py`, `test_ai_real_postgres_redis.py`, `test_loading_slip.py`, `accounting.py`, `einvoicing/router.py`, `test_journal_voucher_e2e.py`, `generate_report_export_job`, `User`, `register_error_handlers`, `GeneralInvoiceCreate`, `get_voucher_by_id`, `fastag_import/schemas.py`, `CompanySetting`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 661 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 661 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `apiClient` be split into smaller, more focused modules?**
  _Cohesion score 0.035528135304754814 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `create_contra_voucher`, `ensure_record_office_access`, `SeriesMaster`, `Branch`, `ai/router.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `resolve_office_scope`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `tools.py`, `settings/service.py`, `typing`, `tenant_db/models.py`, `test_otc_register_and_pending_otc_report`, `io`, `test_ai_phase3_lr_creation.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `test_ai_perfect_tms_enhancements.py`, `fastag_import/service.py`, `cached_tenant_call`, `derive_financial_year`, `control/service.py`, `settings/router.py`, `test_clean_hq_provisioning_and_no_null_rows`, `CompanyBankAccount`, `test_branch_job_import.py`, `Location`, `test_issuing_office_system.py`, `fastag_import/router.py`, `test_ai_real_postgres_redis.py`, `accounting.py`, `einvoicing/router.py`, `test_journal_voucher_e2e.py`, `generate_report_export_job`, `User`, `register_error_handlers`, `get_voucher_by_id`, `fastag_import/schemas.py`, `CompanySetting`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Are the 630 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 630 INFERRED edges - model-reasoned connections that need verification._
- **Should `create_contra_voucher` be split into smaller, more focused modules?**
  _Cohesion score 0.10917874396135266 - nodes in this community are weakly interconnected._
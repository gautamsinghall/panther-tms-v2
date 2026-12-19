# Graph Report - panther-tms-v2  (2026-12-19)

## Corpus Check
- 464 files · ~821,129 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5517 nodes · 23521 edges · 240 communities (113 shown, 127 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 2390 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cbb2cde4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- trip-advance/page.tsx
- typing
- StructuredCard
- trip_service.py
- AsyncSession
- fleet/service.py
- fleet/router.py
- payment-voucher/page.tsx
- test_activity_audit_log_system.py
- transport/service.py
- resolve_office_scope
- test_ai_real_postgres_redis.py
- profile/service.py
- Account
- GstPanClient
- FreightTigerClient
- transport/schemas.py
- auth/router.py
- VehiclePlate
- bank_statement_service.py
- PageHeader
- api-client.ts
- general/schemas.py
- apiClient
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- ChatMessage
- Job
- uuid
- Location
- ai/router.py
- test_transport_invoice_voucher_e2e.py
- httpx
- excel_import.py
- Voucher
- profile/schemas.py
- test_voucher_edit_e2e.py
- getStoredAuth
- panther-ai-panel.tsx
- reports/service.py
- classify_intent_and_entities
- lr-register/page.tsx
- User
- tenant_db/models.py
- settings/router.py
- package.json
- ArrivalReport
- RedisDraftBackend
- cache.py
- AIDraftStore
- toast-provider.tsx
- statements/service.py
- ForbiddenException
- Any
- test_branch_job_import.py
- test_lr_excel_import.py
- dependencies
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- resolve_write_office_id
- test_phase6_exit_criteria.py
- Client Component Flow (2)
- general-purchase/page.tsx
- Client Component Flow (3)
- hc-register/page.tsx
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- PantherKnowledgeEngine
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- get_active_lr_draft
- field_validator
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- TestFASTagTracking
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- track_gps_single_vehicle
- Docker Compose.Yml Component Flow (7)
- pytest
- Docker Compose.Yml Component Flow (8)
- normal-purchase/page.tsx
- Multi-Tenant Auth & Permissions (9)
- errors.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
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
- theme-context.tsx
- daybook/page.tsx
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
- Any
- AsyncSession
- GSPProviderInterface
- test_gps_tracking.py
- TestSIMTrackingWallet
- TestFASTagTracking
- trial-balance/page.tsx
- TripExpense
- email_service.py
- compute_canonical_hash
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- tools.py
- test_loading_slip.py
- get_gst_input
- test_live_api.py
- rag.py
- sync_sim_trip
- cancel_irn
- register_error_handlers
- seed_tally_chart_of_accounts_for_office
- asyncio
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 671 edges
2. `Branch` - 458 edges
3. `Tenant` - 240 edges
4. `apiClient()` - 231 edges
5. `PageHeader()` - 217 edges
6. `react` - 196 edges
7. `resolve_office_scope()` - 195 edges
8. `Button` - 183 edges
9. `lucide-react` - 166 edges
10. `ensure_record_office_access()` - 165 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `_format_sim_trip()` --calls--> `detect_telecom_operator()`  [INFERRED]
  backend/app/modules/transport/router.py → backend/app/integrations/freight_tiger/client.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (240 total, 127 thin omitted)

### Community 0 - "react"
Cohesion: 0.03
Nodes (78): LoginPage(), PlanOption, PLANS, SignupPage(), Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption (+70 more)

### Community 1 - "trip-advance/page.tsx"
Cohesion: 0.04
Nodes (37): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+29 more)

### Community 2 - "typing"
Cohesion: 0.06
Nodes (43): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+35 more)

### Community 3 - "StructuredCard"
Cohesion: 0.09
Nodes (30): build_add_vehicle_driver_response(), _build_hc_idempotent_response(), build_how_to_lr_response(), _build_job_idempotent_response(), _build_lr_idempotent_response(), get_lr_explanation_markdown(), get_lr_guide_response(), get_safe_general_or_refusal_response() (+22 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (49): derive_financial_year(), DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripExpenseResponse, Config (+41 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (103): resolve_office_scope(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response() (+95 more)

### Community 6 - "fleet/service.py"
Cohesion: 0.07
Nodes (42): fy_date_bounds(), normalize_financial_year(), update_document(), update_service(), update_vehicle_health(), CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse (+34 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.08
Nodes (56): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+48 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 10 - "test_activity_audit_log_system.py"
Cohesion: 0.13
Nodes (14): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+6 more)

### Community 11 - "transport/service.py"
Cohesion: 0.09
Nodes (44): AppException, _allocate_otc_number(), cancel_own_truck_challan(), close_lr_workflow(), close_own_truck_challan(), create_driver(), create_eway_bill(), create_manual_fastag_trip() (+36 more)

### Community 12 - "resolve_office_scope"
Cohesion: 0.06
Nodes (53): bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_company_bank_account(), create_manual_fastag_ledger_endpoint(), _ensure_bank_statement_line_access(), get_bank_statement_import(), get_billing_client_ledger_detail(), get_billing_clients_with_due_bills_endpoint() (+45 more)

### Community 13 - "test_ai_real_postgres_redis.py"
Cohesion: 0.04
Nodes (48): Entitlement, PlatformAdmin, QuotaExceededException, AIDraft, build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), validate_and_update_hc_draft() (+40 more)

### Community 14 - "profile/service.py"
Cohesion: 0.12
Nodes (34): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+26 more)

### Community 15 - "Account"
Cohesion: 0.04
Nodes (82): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail() (+74 more)

### Community 16 - "GstPanClient"
Cohesion: 0.14
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (3): detect_telecom_operator(), FreightTigerClient, TestSIMTrackingFreightTiger

### Community 18 - "transport/schemas.py"
Cohesion: 0.05
Nodes (74): create_pod_record(), ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+66 more)

### Community 19 - "auth/router.py"
Cohesion: 0.09
Nodes (33): get_current_user(), build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+25 more)

### Community 20 - "VehiclePlate"
Cohesion: 0.09
Nodes (27): TripDrilldown, TruckPnLData, TruckPnLVehicle, VehicleHealth, VehicleHealthPage(), FastagTrackingPage(), FastagTripSummary, LRSummary (+19 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.05
Nodes (47): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+39 more)

### Community 22 - "PageHeader"
Cohesion: 0.03
Nodes (88): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+80 more)

### Community 23 - "api-client.ts"
Cohesion: 0.06
Nodes (40): CompanyVehicleRecord, CompanyVehiclesPageProps, DriverOption, OwnerOption, BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption (+32 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (47): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+39 more)

### Community 25 - "apiClient"
Cohesion: 0.03
Nodes (162): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord (+154 more)

### Community 26 - "general/service.py"
Cohesion: 0.09
Nodes (53): _assign_billing_clients(), create_billing_client(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+45 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (48): CompanyVehicleAccountingCreate, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput, RepairServiceBase, RepairServiceCreate, RepairServiceResponse (+40 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (32): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+24 more)

### Community 30 - "ChatMessage"
Cohesion: 0.04
Nodes (67): chat_with_copilot(), handle_record_prefill_intent(), ChatMessage, ChatRequest, ChatResponse, MarketVehicle, RolePermission, anyio_backend() (+59 more)

### Community 31 - "Job"
Cohesion: 0.11
Nodes (22): JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), get_all_jobs(), update_job(), Job (+14 more)

### Community 32 - "uuid"
Cohesion: 0.06
Nodes (13): test_accounts_double_entry_reconciliation_and_void(), test_real_postgres_migration_idempotent_and_archival_rollback(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions() (+5 more)

### Community 33 - "Location"
Cohesion: 0.08
Nodes (20): create_consignee(), get_consignee(), update_consignee(), _resolve_or_create_location(), Consignee, Consigner, Location, setup_level2_test_db() (+12 more)

### Community 34 - "ai/router.py"
Cohesion: 0.03
Nodes (72): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), is_instructional_job_inquiry(), is_job_booking_intent(), clean_party_name(), extract_booking_entities_via_llm() (+64 more)

### Community 35 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.19
Nodes (12): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), _assert_trial_balance_zero_diff(), test_market_vehicle_full_workflow_and_guards(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm() (+4 more)

### Community 36 - "httpx"
Cohesion: 0.12
Nodes (11): _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm(), _stream_nvidia() (+3 more)

### Community 37 - "excel_import.py"
Cohesion: 0.09
Nodes (24): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+16 more)

### Community 38 - "Voucher"
Cohesion: 0.06
Nodes (64): delete_company_bank_account(), update_company_bank_account(), CompanyBankAccountCreate, CompanyBankAccountResponse, CompanyBankAccountUpdate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance() (+56 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.10
Nodes (29): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, CompanySettingResponse, CompanySettingUpdate (+21 more)

### Community 40 - "test_voucher_edit_e2e.py"
Cohesion: 0.06
Nodes (39): create_contra_voucher_endpoint(), preview_journal_voucher_endpoint(), reverse_journal_voucher_endpoint(), update_journal_voucher_endpoint(), ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, JournalVoucherReverseRequest (+31 more)

### Community 41 - "getStoredAuth"
Cohesion: 0.02
Nodes (137): DashboardLayout(), WorkspaceCanvas(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog (+129 more)

### Community 42 - "panther-ai-panel.tsx"
Cohesion: 0.13
Nodes (18): AICardTargetInput, AIPrintTarget, PrintableEntityType, resolvePrintTarget(), PantherAIContext, PantherAIContextType, PantherAIProvider(), usePantherAI() (+10 more)

### Community 43 - "reports/service.py"
Cohesion: 0.07
Nodes (55): download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+47 more)

### Community 44 - "classify_intent_and_entities"
Cohesion: 0.04
Nodes (40): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, build_system_prompt() (+32 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 47 - "User"
Cohesion: 0.04
Nodes (69): Plan, Tenant, clean_vehicle_number(), get_authorized_navigation_catalog(), handle_conversational_lr_booking(), call_llm(), is_provider_configured(), confirm_lr_draft() (+61 more)

### Community 48 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (74): activate_employee_imprest(), _ensure_driver_accounts(), get_accounts(), get_charge_heads(), get_employees(), get_groups_in_primary(), get_primary_groups(), get_subgroups() (+66 more)

### Community 49 - "settings/router.py"
Cohesion: 0.05
Nodes (101): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+93 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "ArrivalReport"
Cohesion: 0.21
Nodes (10): ArrivalReportCreate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), update_arrival_report(), test_arrival_lr_options_and_auto_series() (+2 more)

### Community 53 - "cache.py"
Cohesion: 0.11
Nodes (14): get_current_office(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version() (+6 more)

### Community 55 - "AIDraftStore"
Cohesion: 0.09
Nodes (10): AIDraftStore, test_real_postgres_cross_tenant_isolation(), test_real_postgres_hire_challan_financial_precision(), test_real_postgres_job_creation(), test_real_postgres_lr_creation_and_series_numbering(), test_real_postgres_rbac_permission_rejection(), test_real_postgres_unique_constraint_enforcement(), test_real_redis_draft_persistence_and_locking() (+2 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.10
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "ForbiddenException"
Cohesion: 0.29
Nodes (17): get_effective_role(), is_admin_user(), _matches_permission(), _check_permission(), ForbiddenException, list_vouchers(), require_accounts_permission(), _check() (+9 more)

### Community 59 - "Any"
Cohesion: 0.14
Nodes (12): auto_sync_all_in_transit_fastag(), _build_search_variants(), check_and_deduct_fastag_credit(), compute_otc_closure_diagnostics(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+4 more)

### Community 60 - "test_branch_job_import.py"
Cohesion: 0.18
Nodes (13): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), import_jobs_from_excel(), _normalize_header(), create_sample_excel(), test_db() (+5 more)

### Community 61 - "test_lr_excel_import.py"
Cohesion: 0.12
Nodes (14): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _parse_date(), create_sample_lr_excel(), test_db(), test_lr_import_chronological_ordering_and_job_autocreation() (+6 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "resolve_write_office_id"
Cohesion: 0.05
Nodes (98): resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+90 more)

### Community 68 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "general-purchase/page.tsx"
Cohesion: 0.17
Nodes (9): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+1 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "hc-register/page.tsx"
Cohesion: 0.21
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, MONTH_NAMES (+2 more)

### Community 73 - "react"
Cohesion: 0.04
Nodes (164): BranchItem, IssuingOfficesPage(), EInvoiceRecord, IRNListPage(), EmployeeImprestPage(), EmployeeRecord, defaultInitialValues, EmployeeMasterPage() (+156 more)

### Community 74 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 75 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 83 - "get_active_lr_draft"
Cohesion: 0.22
Nodes (5): get_active_lr_draft(), get_ai_status(), get_context_suggestions(), AIStatusResponse, ContextSuggestionResponse

### Community 84 - "field_validator"
Cohesion: 0.09
Nodes (9): ArrivalReportBase, ArrivalReportResponse, LoadingSlipBase, LoadingSlipResponse, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRResponse (+1 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "TestFASTagTracking"
Cohesion: 0.12
Nodes (8): FastagCooldownUpdate, FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), FastagWalletTransaction, TestFASTagTracking, test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "track_gps_single_vehicle"
Cohesion: 0.11
Nodes (12): GPSTripInfo, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db(), reverse_geocode_point() (+4 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "pytest"
Cohesion: 0.06
Nodes (53): check_entitlement_limit(), create_ath_payment(), create_bth_payment(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint(), create_general_invoice_payment(), create_invoice_payment(), create_journal_voucher_endpoint() (+45 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.06
Nodes (20): get_current_company_admin(), require_permission(), get_control_db(), get_tenant_session_maker(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException (+12 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.22
Nodes (13): get_gsp_provider(), get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher() (+5 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 143 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 182 - "AsyncSession"
Cohesion: 0.13
Nodes (35): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+27 more)

### Community 186 - "test_gps_tracking.py"
Cohesion: 0.22
Nodes (11): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+3 more)

### Community 187 - "TestSIMTrackingWallet"
Cohesion: 0.18
Nodes (3): SIMTripRecord, SimWalletTransaction, TestSIMTrackingWallet

### Community 190 - "TestFASTagTracking"
Cohesion: 0.14
Nodes (4): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates()

### Community 191 - "trial-balance/page.tsx"
Cohesion: 0.25
Nodes (5): TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 192 - "TripExpense"
Cohesion: 0.22
Nodes (4): _sum_expense_buckets(), _sum_expense_buckets_6(), TripExpense, test_trip_expenses_no_n_plus_1_and_no_selectin_cascade()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.16
Nodes (22): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+14 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.08
Nodes (43): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+35 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "tools.py"
Cohesion: 0.09
Nodes (28): get_user_assigned_office_ids(), discard_active_lr_draft(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), stream_chat_with_copilot(), execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+20 more)

### Community 206 - "test_loading_slip.py"
Cohesion: 0.38
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 207 - "get_gst_input"
Cohesion: 0.42
Nodes (7): get_gst_input(), get_gst_output(), get_opening_balance_details(), get_os_creditor(), get_os_debtor(), get_tds_payable(), get_tds_return()

### Community 211 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 225 - "sync_sim_trip"
Cohesion: 0.08
Nodes (15): add_sim_trip_comment(), check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip(), create_sim_trip(), get_latest_tracking_pings(), get_sim_trip_by_id(), get_sim_trip_by_uid() (+7 more)

### Community 226 - "cancel_irn"
Cohesion: 0.36
Nodes (5): cancel_irn(), generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 227 - "register_error_handlers"
Cohesion: 0.36
Nodes (6): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler()

### Community 231 - "User"
Cohesion: 0.14
Nodes (53): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+45 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1878 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **127 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `typing`, `StructuredCard`, `fleet/service.py`, `fleet/router.py`, `test_activity_audit_log_system.py`, `resolve_office_scope`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `Account`, `transport/schemas.py`, `auth/router.py`, `bank_statement_service.py`, `home/service.py`, `ChatMessage`, `Job`, `Location`, `ai/router.py`, `excel_import.py`, `Voucher`, `test_voucher_edit_e2e.py`, `reports/service.py`, `classify_intent_and_entities`, `User`, `tenant_db/models.py`, `settings/router.py`, `cache.py`, `AsyncSession`, `AIDraftStore`, `ForbiddenException`, `test_branch_job_import.py`, `test_lr_excel_import.py`, `resolve_write_office_id`, `transport_reports/service.py`, `tools.py`, `get_gst_input`, `get_active_lr_draft`, `pytest`, `cancel_irn`, `errors.py`, `User`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 378 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 378 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.031135531135531136 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `resolve_office_scope` to `typing`, `StructuredCard`, `AsyncSession`, `fleet/service.py`, `fleet/router.py`, `test_activity_audit_log_system.py`, `transport/service.py`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `Account`, `auth/router.py`, `bank_statement_service.py`, `general/schemas.py`, `home/service.py`, `ChatMessage`, `Job`, `Location`, `ai/router.py`, `test_transport_invoice_voucher_e2e.py`, `excel_import.py`, `Voucher`, `profile/schemas.py`, `test_voucher_edit_e2e.py`, `reports/service.py`, `classify_intent_and_entities`, `User`, `tenant_db/models.py`, `settings/router.py`, `cache.py`, `AsyncSession`, `AIDraftStore`, `ForbiddenException`, `test_branch_job_import.py`, `test_lr_excel_import.py`, `TripExpense`, `resolve_write_office_id`, `transport_reports/service.py`, `tools.py`, `test_loading_slip.py`, `get_gst_input`, `get_active_lr_draft`, `TestFASTagTracking`, `pytest`, `cancel_irn`, `errors.py`, `User`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 362 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 362 INFERRED edges - model-reasoned connections that need verification._
- **Should `trip-advance/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.044897959183673466 - nodes in this community are weakly interconnected._
# Graph Report - panther-tms-v2  (2026-12-22)

## Corpus Check
- 464 files · ~822,156 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5520 nodes · 23503 edges · 243 communities (116 shown, 127 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2196 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2290a961`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- trip-advance/page.tsx
- typing
- field_validator
- trip_service.py
- AsyncSession
- fleet/service.py
- fleet/router.py
- payment-voucher/page.tsx
- ForbiddenException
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
- tenant_db/models.py
- PageHeader
- api-client.ts
- general/schemas.py
- apiClient
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- test_ai_phase3_lr_creation.py
- session.py
- uuid
- settings/service.py
- AsyncSession
- test_issuing_office_system.py
- httpx
- excel_import.py
- Voucher
- profile/schemas.py
- test_voucher_edit_e2e.py
- getStoredAuth
- panther-ai-panel.tsx
- reports/service.py
- ai/router.py
- lr-register/page.tsx
- Tenant
- transport/models.py
- settings/router.py
- package.json
- log_user_activity
- reports/router.py
- cache.py
- test_ai_real_postgres_redis.py
- toast-provider.tsx
- statements/service.py
- ensure_record_office_access
- Any
- put
- test_lr_excel_import.py
- dependencies
- Branch
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- StaffEmailRecipient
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
- normalize_financial_year
- update_vendor
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_profile_and_notifications_resilience.py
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
- ApiCenterSettingResponse
- update_company
- TestFASTagTracking
- trial-balance/page.tsx
- update_consigner
- email_service.py
- update_consignee
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- tools.py
- test_loading_slip.py
- get_gst_input
- create_series_category
- create_series_master
- create_user
- cancel_irn
- test_phase5_end_to_end_exit_criteria
- seed_tally_chart_of_accounts_for_office
- asyncio
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 672 edges
2. `Branch` - 407 edges
3. `Tenant` - 240 edges
4. `apiClient()` - 231 edges
5. `PageHeader()` - 217 edges
6. `react` - 196 edges
7. `resolve_office_scope()` - 195 edges
8. `Button` - 183 edges
9. `ensure_record_office_access()` - 166 edges
10. `lucide-react` - 166 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `e2e_session()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_market_and_own_vehicle_e2e.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (243 total, 127 thin omitted)

### Community 0 - "react"
Cohesion: 0.03
Nodes (78): LoginPage(), PlanOption, PLANS, SignupPage(), Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption (+70 more)

### Community 1 - "trip-advance/page.tsx"
Cohesion: 0.04
Nodes (37): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+29 more)

### Community 2 - "typing"
Cohesion: 0.08
Nodes (38): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+30 more)

### Community 3 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (48): derive_financial_year(), LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseLineResponse (+40 more)

### Community 5 - "AsyncSession"
Cohesion: 0.06
Nodes (77): resolve_write_office_id(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+69 more)

### Community 6 - "fleet/service.py"
Cohesion: 0.09
Nodes (33): CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate (+25 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.07
Nodes (88): resolve_office_scope(), create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre() (+80 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 10 - "ForbiddenException"
Cohesion: 0.08
Nodes (36): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), ForbiddenException, create_voucher() (+28 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (64): ArrivalReportCreate, FastagTripUpdate, add_sim_trip_comment(), check_and_deduct_sim_credit(), close_lr_workflow(), close_sim_trip(), create_arrival_report(), create_driver() (+56 more)

### Community 12 - "resolve_office_scope"
Cohesion: 0.04
Nodes (71): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+63 more)

### Community 13 - "test_ai_real_postgres_redis.py"
Cohesion: 0.05
Nodes (31): QuotaExceededException, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text() (+23 more)

### Community 14 - "profile/service.py"
Cohesion: 0.15
Nodes (30): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+22 more)

### Community 15 - "Account"
Cohesion: 0.04
Nodes (81): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail() (+73 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "FreightTigerClient"
Cohesion: 0.06
Nodes (13): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_sim_wallet_balance(), update_sim_trip() (+5 more)

### Community 18 - "transport/schemas.py"
Cohesion: 0.06
Nodes (66): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+58 more)

### Community 19 - "auth/router.py"
Cohesion: 0.11
Nodes (26): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+18 more)

### Community 20 - "VehiclePlate"
Cohesion: 0.09
Nodes (27): TripDrilldown, TruckPnLData, TruckPnLVehicle, VehicleHealth, VehicleHealthPage(), FastagTrackingPage(), FastagTripSummary, LRSummary (+19 more)

### Community 21 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (61): answer_line_question(), bulk_confirm_ready_lines(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess(), normalize_text() (+53 more)

### Community 22 - "PageHeader"
Cohesion: 0.03
Nodes (88): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+80 more)

### Community 23 - "api-client.ts"
Cohesion: 0.06
Nodes (40): CompanyVehicleRecord, CompanyVehiclesPageProps, DriverOption, OwnerOption, BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption (+32 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (39): BillingClientBase, BillingClientCreate, BillingClientRef, ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate, ConsignerBase (+31 more)

### Community 25 - "apiClient"
Cohesion: 0.03
Nodes (162): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord (+154 more)

### Community 26 - "general/service.py"
Cohesion: 0.09
Nodes (53): _assign_billing_clients(), create_billing_client(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+45 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (53): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+45 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.04
Nodes (46): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+38 more)

### Community 31 - "session.py"
Cohesion: 0.13
Nodes (13): TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code(), _verify_tenant_active() (+5 more)

### Community 32 - "uuid"
Cohesion: 0.03
Nodes (19): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_auth_login_and_me(), test_control_plans_and_tenant() (+11 more)

### Community 33 - "settings/service.py"
Cohesion: 0.13
Nodes (18): delete_existing_role(), delete_series_category(), delete_series_master(), get_activity_filters_service(), get_activity_logs(), get_activity_stats_service(), get_admin_settings(), get_all_roles() (+10 more)

### Community 34 - "AsyncSession"
Cohesion: 0.15
Nodes (16): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), get_permissions_schema_endpoint(), import_default_series_template() (+8 more)

### Community 35 - "test_issuing_office_system.py"
Cohesion: 0.24
Nodes (14): get_user_office_context(), UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping() (+6 more)

### Community 36 - "httpx"
Cohesion: 0.07
Nodes (16): _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm(), _stream_nvidia() (+8 more)

### Community 37 - "excel_import.py"
Cohesion: 0.11
Nodes (22): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+14 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (78): update_company_bank_account(), update_transport_invoice_endpoint(), ATHPaymentCreate, BTHPaymentCreate, CompanyBankAccountCreate, CompanyBankAccountResponse, CompanyBankAccountUpdate, ReceiptAgainstInvoiceCreate (+70 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.09
Nodes (30): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest, CompanySettingResponse (+22 more)

### Community 40 - "test_voucher_edit_e2e.py"
Cohesion: 0.07
Nodes (36): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_contra_voucher(), create_journal_voucher(), get_account_by_code(), preview_journal_voucher() (+28 more)

### Community 41 - "getStoredAuth"
Cohesion: 0.02
Nodes (137): DashboardLayout(), WorkspaceCanvas(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog (+129 more)

### Community 42 - "panther-ai-panel.tsx"
Cohesion: 0.13
Nodes (18): AICardTargetInput, AIPrintTarget, PrintableEntityType, resolvePrintTarget(), PantherAIContext, PantherAIContextType, PantherAIProvider(), usePantherAI() (+10 more)

### Community 43 - "reports/service.py"
Cohesion: 0.09
Nodes (40): BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse, ExportJobCreate (+32 more)

### Community 44 - "ai/router.py"
Cohesion: 0.02
Nodes (78): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, build_system_prompt() (+70 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 47 - "Tenant"
Cohesion: 0.05
Nodes (63): Plan, PlatformAdmin, Tenant, get_authorized_navigation_catalog(), resolve_navigation_suggestions(), call_llm(), get_ai_tenant_db(), sanitize_ai_output() (+55 more)

### Community 48 - "transport/models.py"
Cohesion: 0.22
Nodes (9): FastagCooldown, HireChallanStatus, LRStatus, OwnTruckChallanStatus, PODCondition, PODVerificationStatus, SIMConsentStatus, TollLog (+1 more)

### Community 49 - "settings/router.py"
Cohesion: 0.12
Nodes (34): create_role(), list_roles(), map_user_to_list_item(), test_email_gateway(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse (+26 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "log_user_activity"
Cohesion: 0.16
Nodes (16): delete_role(), delete_series_category(), delete_series_master(), update_admin_settings(), update_email_settings(), update_series_category(), update_series_master(), update_user() (+8 more)

### Community 52 - "reports/router.py"
Cohesion: 0.40
Nodes (12): download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+4 more)

### Community 53 - "cache.py"
Cohesion: 0.15
Nodes (20): get_current_office(), get_current_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis() (+12 more)

### Community 55 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (65): AIDraft, AIDraftStore, validate_and_update_hc_draft(), validate_and_update_job_draft(), confirm_job_draft(), ConfirmJobDraftRequest, _build_job_response(), HireChallanCreate (+57 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.10
Nodes (27): trigger_report_export(), GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem (+19 more)

### Community 58 - "ensure_record_office_access"
Cohesion: 0.11
Nodes (47): ensure_record_office_access(), update_receipt_voucher_endpoint(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+39 more)

### Community 59 - "Any"
Cohesion: 0.21
Nodes (12): _build_search_variants(), cancel_own_truck_challan(), close_own_truck_challan(), compute_otc_closure_diagnostics(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+4 more)

### Community 60 - "put"
Cohesion: 0.12
Nodes (15): update_billing_client(), update_group_company(), update_industry(), update_load_type(), update_location(), update_packing_method(), update_unit(), BillingClientUpdate (+7 more)

### Community 61 - "test_lr_excel_import.py"
Cohesion: 0.07
Nodes (28): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+20 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "Branch"
Cohesion: 0.03
Nodes (101): Entitlement, initialize_tenant_schema_and_admin(), ChatMessage, ChatRequest, Branch, CompanySetting, CompanyVehicle, Consignee (+93 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.05
Nodes (75): ensure_fastag_ledger_hierarchy(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+67 more)

### Community 68 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "general-purchase/page.tsx"
Cohesion: 0.17
Nodes (9): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+1 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.17
Nodes (7): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient, RCTestRequest, RCTestResponse, test_rc_connection()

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
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 83 - "normalize_financial_year"
Cohesion: 0.20
Nodes (10): fy_date_bounds(), normalize_financial_year(), DriverSettlementResponse, Config, _driver_settlement_load_options(), get_driver_settlement(), list_driver_settlements(), _serialize_driver_settlement() (+2 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.18
Nodes (5): FastagCooldownUpdate, FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), test_fastag_wallet_strictly_isolates_by_office()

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
Cohesion: 0.25
Nodes (4): fetch_all_wheelseye_vehicles(), get_trip_details_from_db(), reverse_geocode_point(), track_gps_single_vehicle()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "pytest"
Cohesion: 0.08
Nodes (34): confirm_and_post_line(), CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note() (+26 more)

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
Cohesion: 0.11
Nodes (13): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+5 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.20
Nodes (12): get_gsp_provider(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn() (+4 more)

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

### Community 181 - "Any"
Cohesion: 0.06
Nodes (6): BaseDraftBackend, compute_canonical_hash(), InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 182 - "AsyncSession"
Cohesion: 0.17
Nodes (29): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+21 more)

### Community 186 - "ApiCenterSettingResponse"
Cohesion: 0.33
Nodes (9): sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection(), update_api_center_setting() (+1 more)

### Community 187 - "update_company"
Cohesion: 0.33
Nodes (4): update_api_center(), update_company(), update_email(), update_fastag_cooldown()

### Community 190 - "TestFASTagTracking"
Cohesion: 0.08
Nodes (12): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTripCreate, auto_sync_all_in_transit_fastag() (+4 more)

### Community 191 - "trial-balance/page.tsx"
Cohesion: 0.25
Nodes (5): TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 192 - "update_consigner"
Cohesion: 0.67
Nodes (4): update_consigner(), create_consigner(), get_consigner(), update_consigner()

### Community 200 - "update_consignee"
Cohesion: 1.00
Nodes (3): update_consignee(), get_consignee(), update_consignee()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.14
Nodes (26): AppException, _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag() (+18 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.10
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "tools.py"
Cohesion: 0.05
Nodes (63): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), build_how_to_lr_response(), chat_with_copilot(), _check_restricted_module_before_rag(), clear_chat_session(), detect_delete_record_request(), _filter_history_for_office() (+55 more)

### Community 206 - "test_loading_slip.py"
Cohesion: 0.38
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 207 - "get_gst_input"
Cohesion: 0.47
Nodes (7): get_gst_input(), get_gst_output(), get_opening_balance_details(), get_os_creditor(), get_os_debtor(), get_tds_payable(), get_tds_return()

### Community 211 - "create_series_category"
Cohesion: 1.00
Nodes (3): create_series_category(), SeriesCategoryCreate, create_series_category()

### Community 223 - "create_series_master"
Cohesion: 1.00
Nodes (3): create_series_master(), SeriesMasterCreate, create_series_master()

### Community 225 - "create_user"
Cohesion: 1.00
Nodes (3): create_user(), UserCreate, create_new_user()

### Community 226 - "cancel_irn"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 231 - "User"
Cohesion: 0.15
Nodes (39): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+31 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1883 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **127 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `fleet/router.py` to `typing`, `AsyncSession`, `ForbiddenException`, `resolve_office_scope`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `Account`, `auth/router.py`, `tenant_db/models.py`, `test_ai_phase3_lr_creation.py`, `settings/service.py`, `AsyncSession`, `test_issuing_office_system.py`, `Voucher`, `test_voucher_edit_e2e.py`, `ai/router.py`, `Tenant`, `settings/router.py`, `log_user_activity`, `reports/router.py`, `cache.py`, `AsyncSession`, `test_ai_real_postgres_redis.py`, `statements/service.py`, `ensure_record_office_access`, `update_company`, `put`, `test_lr_excel_import.py`, `Branch`, `update_consigner`, `StaffEmailRecipient`, `update_consignee`, `transport_reports/service.py`, `tools.py`, `get_gst_input`, `create_series_category`, `update_vendor`, `pytest`, `create_series_master`, `create_user`, `cancel_irn`, `User`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 327 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 327 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.031135531135531136 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `typing`, `AsyncSession`, `fleet/router.py`, `ForbiddenException`, `transport/service.py`, `resolve_office_scope`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `Account`, `auth/router.py`, `tenant_db/models.py`, `general/schemas.py`, `test_ai_phase3_lr_creation.py`, `settings/service.py`, `AsyncSession`, `test_issuing_office_system.py`, `excel_import.py`, `Voucher`, `profile/schemas.py`, `test_voucher_edit_e2e.py`, `reports/service.py`, `ai/router.py`, `Tenant`, `settings/router.py`, `log_user_activity`, `reports/router.py`, `cache.py`, `AsyncSession`, `test_ai_real_postgres_redis.py`, `ensure_record_office_access`, `test_lr_excel_import.py`, `misc/service.py`, `StaffEmailRecipient`, `transport_reports/service.py`, `tools.py`, `test_loading_slip.py`, `get_gst_input`, `test_profile_and_notifications_resilience.py`, `pytest`, `create_series_master`, `create_user`, `cancel_irn`, `User`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 311 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 311 INFERRED edges - model-reasoned connections that need verification._
- **Should `trip-advance/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.044897959183673466 - nodes in this community are weakly interconnected._
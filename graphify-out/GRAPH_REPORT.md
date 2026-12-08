# Graph Report - panther-tms-v2  (2026-12-08)

## Corpus Check
- 470 files · ~803,062 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5365 nodes · 22932 edges · 220 communities (110 shown, 110 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 3071 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e173c7b8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Badge
- Tenant
- sqlalchemy
- Branch
- trip_service.py
- AsyncSession
- Button
- fleet/router.py
- field_validator
- payment-voucher/page.tsx
- cn
- transport/service.py
- Branch
- main.py
- profile/service.py
- log_activity
- General Consignor & Consignee Masters
- FreightTigerClient
- TestFASTagTracking
- dependencies.py
- general/router.py
- bank_statement_service.py
- branches/page.tsx
- PageHeader
- general/schemas.py
- formatCurrency
- test_ai_job_creation_removal.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- chat_with_copilot
- Voucher
- misc/service.py
- einvoicing/service.py
- fleet/service.py
- settings/router.py
- ai/router.py
- SeriesMaster
- hire-challan/page.tsx
- profile/schemas.py
- settings/service.py
- general-purchase/page.tsx
- control/service.py
- reports/service.py
- tenancy.py
- einvoicing/router.py
- Tenant
- Account
- post
- package.json
- create_branch
- Client Component Flow
- _load_user
- _propagate_child_issuing_office_id
- Any
- toast-provider.tsx
- statements/service.py
- transport/schemas.py
- accounts/schemas.py
- create_branch
- session
- dependencies
- signup/page.tsx
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_voucher_edit_e2e.py
- session
- Client Component Flow (2)
- allocate_or_validate_voucher_number
- Client Component Flow (3)
- process_async_job
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- tenant_db/models.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- PantherKnowledgeEngine
- Location
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- lr_draft_service.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- create_purchase_bill
- Docker Compose.Yml Component Flow (8)
- Multi-Tenant Auth & Permissions (9)
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- daybook/page.tsx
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
- audit_db
- test_profile_and_notifications_resilience.py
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
- get_company_setting
- AsyncSession
- Job
- clsx
- framer-motion
- test_issuing_office_system.py
- test_sim_tracking_wallet.py
- email_service.py
- fastag_expense_service.py
- transport_reports/service.py
- ArrivalReport
- test_live_api.py
- auth/router.py
- httpx
- reports/router.py
- track_gps_single_vehicle
- register_error_handlers
- update_email_settings

## God Nodes (most connected - your core abstractions)
1. `User` - 653 edges
2. `Branch` - 622 edges
3. `Tenant` - 260 edges
4. `apiClient()` - 216 edges
5. `PageHeader()` - 207 edges
6. `react` - 190 edges
7. `Button` - 175 edges
8. `lucide-react` - 161 edges
9. `ensure_record_office_access()` - 156 edges
10. `cn()` - 153 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `get_current_user()` --uses--> `Role`  [INFERRED]
  backend/app/auth/dependencies.py → backend/app/tenant_db/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (220 total, 110 thin omitted)

### Community 0 - "Badge"
Cohesion: 0.04
Nodes (50): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, AccountItem (+42 more)

### Community 1 - "Tenant"
Cohesion: 0.04
Nodes (68): get_user_assigned_office_ids(), Tenant, list_driver_ledgers(), _check_restricted_module_before_rag(), clear_chat_session(), discard_active_lr_draft(), get_active_lr_draft(), get_ai_tenant_db() (+60 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.09
Nodes (26): PlatformAdmin, seed_plans_and_entitlements(), resolve_freight_tiger_token(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), lifespan() (+18 more)

### Community 3 - "Branch"
Cohesion: 0.04
Nodes (33): QuotaExceededException, AIDraft, AIDraftStore, confirm_lr_draft(), ConfirmLRDraftRequest, anyio_backend(), test_atomic_database_idempotency_record_created(), test_concurrent_confirmation_distributed_lock() (+25 more)

### Community 4 - "trip_service.py"
Cohesion: 0.13
Nodes (42): AppException, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip (+34 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (100): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html(), close_sim_trip() (+92 more)

### Community 6 - "Button"
Cohesion: 0.05
Nodes (58): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+50 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.10
Nodes (37): resolve_office_scope(), delete_document(), delete_fastag_expense(), delete_trip_expense(), delete_tyre(), get_fastag_expense(), get_fastag_hc_context(), get_trip_advance() (+29 more)

### Community 8 - "field_validator"
Cohesion: 0.09
Nodes (13): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, _calculate_loading_slip_total(), create_loading_slip() (+5 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.04
Nodes (39): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+31 more)

### Community 10 - "cn"
Cohesion: 0.04
Nodes (75): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+67 more)

### Community 11 - "transport/service.py"
Cohesion: 0.06
Nodes (57): add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), check_and_deduct_sim_credit(), close_sim_trip(), create_driver(), create_eway_bill(), create_manual_fastag_trip() (+49 more)

### Community 12 - "Branch"
Cohesion: 0.04
Nodes (80): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+72 more)

### Community 13 - "main.py"
Cohesion: 0.04
Nodes (21): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud() (+13 more)

### Community 14 - "profile/service.py"
Cohesion: 0.23
Nodes (18): get_gst_pan_client(), test_gst(), test_pan(), DLLookupResponse, GSTLookupResponse, GSTTestRequest, GSTTestResponse, PANLookupResponse (+10 more)

### Community 15 - "log_activity"
Cohesion: 0.16
Nodes (13): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserOfficeAssignment, test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+5 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.07
Nodes (65): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+57 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.10
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (11): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+3 more)

### Community 19 - "dependencies.py"
Cohesion: 0.07
Nodes (21): get_current_company_admin(), get_current_office(), get_current_user(), require_permission(), login(), DuplicateResourceException, EntitlementLockedException, InternalServerException (+13 more)

### Community 20 - "general/router.py"
Cohesion: 0.11
Nodes (52): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+44 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (30): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+22 more)

### Community 22 - "branches/page.tsx"
Cohesion: 0.18
Nodes (12): BranchItem, IssuingOfficesPage(), ProfileBranchRedirect(), CountrySelect(), GstinInput(), StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT (+4 more)

### Community 23 - "PageHeader"
Cohesion: 0.05
Nodes (115): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage() (+107 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (47): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+39 more)

### Community 25 - "formatCurrency"
Cohesion: 0.02
Nodes (177): loadPurchaseRegister(), FastagTrackingPage(), FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary (+169 more)

### Community 26 - "test_ai_job_creation_removal.py"
Cohesion: 0.28
Nodes (6): get_job_guide_response(), test_get_job_guide_response(), test_is_user_permitted_with_detached_or_mock_objects(), test_job_creation_routed_to_how_to_guide(), test_lr_creation_routed_to_how_to_guide(), test_typed_tools_get_how_to_job()

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.05
Nodes (38): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+30 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (39): FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase, RepairServiceResponse, Config, TripAdvanceBase (+31 more)

### Community 29 - "home/service.py"
Cohesion: 0.13
Nodes (30): get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), ActiveTransitMovement, BusinessOverviewData, CorridorVolume (+22 more)

### Community 30 - "chat_with_copilot"
Cohesion: 0.03
Nodes (71): classify_intent_and_entities(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, chat_with_copilot(), handle_record_prefill_intent() (+63 more)

### Community 31 - "Voucher"
Cohesion: 0.06
Nodes (70): CompanyBankAccountCreate, CompanyBankAccountResponse, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill() (+62 more)

### Community 32 - "misc/service.py"
Cohesion: 0.05
Nodes (110): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+102 more)

### Community 33 - "einvoicing/service.py"
Cohesion: 0.09
Nodes (14): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+6 more)

### Community 34 - "fleet/service.py"
Cohesion: 0.09
Nodes (41): create_document(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), update_document(), update_service() (+33 more)

### Community 35 - "settings/router.py"
Cohesion: 0.08
Nodes (57): get_permissions_schema(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category() (+49 more)

### Community 36 - "ai/router.py"
Cohesion: 0.03
Nodes (69): is_hire_challan_intent(), is_instructional_hc_inquiry(), clean_search_term(), build_job_preview_card(), handle_conversational_job_booking(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent() (+61 more)

### Community 37 - "SeriesMaster"
Cohesion: 0.13
Nodes (19): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), ensure_series_table_schema(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc() (+11 more)

### Community 38 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.15
Nodes (22): test_dl(), test_wheelseye(), ApiCenterSettingResponse, ApiCenterSettingUpdate, BranchBase, BranchResponse, CompanySettingResponse, DLTestRequest (+14 more)

### Community 40 - "settings/service.py"
Cohesion: 0.09
Nodes (34): delete_staff_recipient(), update_staff_recipient(), RoleUpdate, SeriesCategoryUpdate, SeriesMasterUpdate, StaffRecipientUpdate, UserCreate, create_new_role() (+26 more)

### Community 41 - "general-purchase/page.tsx"
Cohesion: 0.03
Nodes (78): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+70 more)

### Community 42 - "control/service.py"
Cohesion: 0.10
Nodes (31): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+23 more)

### Community 43 - "reports/service.py"
Cohesion: 0.10
Nodes (37): BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse, ExportJobCreate (+29 more)

### Community 44 - "tenancy.py"
Cohesion: 0.23
Nodes (6): generate_tenant_id(), invalidate_tenant_cache(), sanitize_company_code(), test_generate_tenant_id(), test_sanitize_company_code(), test_tenant_engine_isolation()

### Community 45 - "einvoicing/router.py"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 47 - "Tenant"
Cohesion: 0.05
Nodes (55): Plan, detect_language(), get_authorized_navigation_catalog(), resolve_navigation_suggestions(), call_llm(), detect_language_with_history(), sanitize_ai_output(), classify_operational_intent() (+47 more)

### Community 48 - "Account"
Cohesion: 0.05
Nodes (60): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_fastag_ledger_schema(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+52 more)

### Community 49 - "post"
Cohesion: 0.21
Nodes (11): change_user_password(), test_ewb(), test_rc(), ApiCenterTestRequest, ApiCenterTestResponse, ChangePasswordRequest, RCTestRequest, RCTestResponse (+3 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "create_branch"
Cohesion: 0.38
Nodes (7): create_new_branch(), update_branch_details(), BranchCreate, BranchUpdate, create_branch(), get_branches(), update_branch()

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "_load_user"
Cohesion: 0.29
Nodes (3): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user()

### Community 55 - "Any"
Cohesion: 0.06
Nodes (6): BaseDraftBackend, compute_canonical_hash(), InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 56 - "toast-provider.tsx"
Cohesion: 0.22
Nodes (10): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+2 more)

### Community 57 - "statements/service.py"
Cohesion: 0.16
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "transport/schemas.py"
Cohesion: 0.06
Nodes (59): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+51 more)

### Community 59 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (43): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+35 more)

### Community 60 - "create_branch"
Cohesion: 0.22
Nodes (5): update_company(), CompanySettingUpdate, EmailSettingResponse, EmailSettingUpdate, update_company_setting()

### Community 61 - "session"
Cohesion: 0.10
Nodes (17): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), journal_session(), create_sample_lr_excel(), test_db(), test_lr_import_chronological_ordering_and_job_autocreation() (+9 more)

### Community 62 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3, react@^18.3.1 (+9 more)

### Community 63 - "signup/page.tsx"
Cohesion: 0.18
Nodes (15): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+7 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "test_voucher_edit_e2e.py"
Cohesion: 0.08
Nodes (34): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_contra_voucher(), create_journal_voucher(), get_account_by_code(), get_journal_adjustment_types_list(), e2e_session() (+26 more)

### Community 68 - "session"
Cohesion: 0.17
Nodes (10): import_jobs_from_excel(), _normalize_header(), _parse_date(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates(), test_job_import_date_and_numeric_exceptions() (+2 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "allocate_or_validate_voucher_number"
Cohesion: 0.14
Nodes (20): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense() (+12 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 73 - "react"
Cohesion: 0.03
Nodes (164): ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, EInvoiceRecord (+156 more)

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

### Community 80 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (88): Entitlement, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft(), confirm_hire_challan_draft() (+80 more)

### Community 83 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 84 - "Location"
Cohesion: 0.08
Nodes (16): _resolve_or_create_location(), BillingClient, Location, SeriesCategory, test_session(), test_session(), db_session(), e2e_session() (+8 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "lr_draft_service.py"
Cohesion: 0.06
Nodes (29): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+21 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "create_purchase_bill"
Cohesion: 0.10
Nodes (29): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), test_commercial_note_without_gst_adjustment() (+21 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.17
Nodes (7): FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), ensure_company_isolation_schema(), test_company_isolation_schema_covers_all_office_tables(), test_fastag_wallet_rolls_back_before_company_setting(), test_notifications_isolates_missing_column_without_500()

### Community 181 - "get_company_setting"
Cohesion: 0.27
Nodes (17): sanitize_ft_base_url(), TaxApiCounterResponse, TaxApiTransactionItem, delete_branch(), get_api_center_setting(), get_company_setting(), get_dl_counter_info(), _get_dl_credentials() (+9 more)

### Community 182 - "AsyncSession"
Cohesion: 0.15
Nodes (26): delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet(), get_gst_counter() (+18 more)

### Community 183 - "Job"
Cohesion: 0.13
Nodes (22): _build_job_response(), JobUpdate, LRCreate, LRUpdate, create_job(), create_lr(), get_all_jobs(), update_job() (+14 more)

### Community 187 - "test_issuing_office_system.py"
Cohesion: 0.24
Nodes (13): async_db(), test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+5 more)

### Community 190 - "test_sim_tracking_wallet.py"
Cohesion: 0.14
Nodes (3): check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 200 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.20
Nodes (19): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses(), _resolve_trip_expense_for_hc() (+11 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 204 - "ArrivalReport"
Cohesion: 0.13
Nodes (19): ArrivalReportCreate, _build_search_variants(), create_arrival_report(), delete_arrival_report(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+11 more)

### Community 211 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 212 - "auth/router.py"
Cohesion: 0.10
Nodes (29): build_user_navigation(), get_me(), get_user_navigation(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+21 more)

### Community 229 - "httpx"
Cohesion: 0.12
Nodes (11): _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm(), _stream_nvidia() (+3 more)

### Community 231 - "reports/router.py"
Cohesion: 0.15
Nodes (29): get_effective_role(), is_admin_user(), _matches_permission(), _check_permission(), ForbiddenException, create_voucher(), list_vouchers(), require_accounts_permission() (+21 more)

### Community 234 - "track_gps_single_vehicle"
Cohesion: 0.18
Nodes (6): fetch_all_wheelseye_vehicles(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db(), reverse_geocode_point(), track_gps_single_vehicle()

### Community 241 - "register_error_handlers"
Cohesion: 0.36
Nodes (6): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler()

### Community 243 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1823 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **110 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `Tenant`, `Branch`, `AsyncSession`, `fleet/router.py`, `field_validator`, `transport/service.py`, `profile/service.py`, `log_activity`, `audit_db`, `test_profile_and_notifications_resilience.py`, `General Consignor & Consignee Masters`, `dependencies.py`, `general/router.py`, `bank_statement_service.py`, `general/schemas.py`, `fleet/schemas.py`, `home/service.py`, `chat_with_copilot`, `Voucher`, `misc/service.py`, `fleet/service.py`, `settings/router.py`, `ai/router.py`, `SeriesMaster`, `profile/schemas.py`, `settings/service.py`, `control/service.py`, `einvoicing/router.py`, `Tenant`, `Account`, `create_branch`, `get_company_setting`, `AsyncSession`, `Job`, `test_issuing_office_system.py`, `create_branch`, `session`, `test_voucher_edit_e2e.py`, `session`, `allocate_or_validate_voucher_number`, `transport_reports/service.py`, `ArrivalReport`, `tenant_db/models.py`, `auth/router.py`, `Location`, `lr_draft_service.py`, `create_purchase_bill`, `reports/router.py`, `update_email_settings`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Are the 590 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 590 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Badge` be split into smaller, more focused modules?**
  _Cohesion score 0.03836317135549872 - nodes in this community are weakly interconnected._
- **Why does `User` connect `AsyncSession` to `Tenant`, `Branch`, `fleet/router.py`, `Branch`, `profile/service.py`, `log_activity`, `audit_db`, `dependencies.py`, `general/router.py`, `bank_statement_service.py`, `home/service.py`, `chat_with_copilot`, `Voucher`, `misc/service.py`, `fleet/service.py`, `settings/router.py`, `ai/router.py`, `profile/schemas.py`, `settings/service.py`, `control/service.py`, `einvoicing/router.py`, `Tenant`, `Account`, `post`, `create_branch`, `_load_user`, `AsyncSession`, `Job`, `test_issuing_office_system.py`, `create_branch`, `session`, `test_voucher_edit_e2e.py`, `session`, `email_service.py`, `transport_reports/service.py`, `tenant_db/models.py`, `auth/router.py`, `lr_draft_service.py`, `reports/router.py`, `update_email_settings`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 533 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `get_current_office()`) actually correct?**
  _`Branch` has 533 INFERRED edges - model-reasoned connections that need verification._
- **Should `Tenant` be split into smaller, more focused modules?**
  _Cohesion score 0.042287185144328 - nodes in this community are weakly interconnected._
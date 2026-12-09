# Graph Report - panther-tms-v2  (2026-12-09)

## Corpus Check
- 472 files · ~808,140 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5408 nodes · 23131 edges · 228 communities (114 shown, 114 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 2964 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `93e5e835`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Badge
- Tenant
- sqlalchemy
- test_ai_phase4_job_and_challan.py
- trip_service.py
- AsyncSession
- Button
- fleet/router.py
- field_validator
- payment-voucher/page.tsx
- cn
- transport/service.py
- Branch
- uuid
- profile/service.py
- log_activity
- General Consignor & Consignee Masters
- FreightTigerClient
- TestFASTagTracking
- typing
- general/router.py
- bank_statement_service.py
- utils.ts
- PageHeader
- general/schemas.py
- formatCurrency
- normal-purchase/page.tsx
- fleet/schemas.py
- home/service.py
- chat_with_copilot
- Voucher
- misc/router.py
- GSPProviderInterface
- fleet/service.py
- settings/router.py
- ai/router.py
- typed_tools.py
- test_journal_voucher_e2e.py
- profile/schemas.py
- httpx
- general-purchase/page.tsx
- control/service.py
- reports/service.py
- classify_intent_and_entities
- AIDraftStore
- Tenant
- Account
- AsyncSession
- package.json
- CompanySettingUpdate
- Client Component Flow
- lr-register/page.tsx
- _propagate_child_issuing_office_id
- Any
- toast-provider.tsx
- statements/service.py
- test_gps_tracking.py
- create_purchase_bill
- einvoicing/service.py
- session
- dependencies
- ArrivalReport
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- misc/schemas.py
- get
- Client Component Flow (2)
- _load_user
- Client Component Flow (3)
- is_admin_user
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
- transport/schemas.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_ai_phase3_lr_creation.py
- create_branch
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- create_purchase_bill
- Docker Compose.Yml Component Flow (8)
- Multi-Tenant Auth & Permissions (9)
- test_issuing_office_system.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- test_phase6_exit_criteria.py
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
- RedisDraftBackend
- AsyncSession
- AIDraft
- sanitize_chat_history_for_external_llm
- Job
- SIMTripRecord
- GroupCompany
- cancel_irn
- email_service.py
- fastag_expense_service.py
- transport_reports/service.py
- get_consignee
- update_subgroup
- update_vendor
- pydantic
- test_live_api.py
- auth/router.py
- get_account_by_id
- update_group_in_primary
- update_primary_group
- dependencies.py
- update_email_settings

## God Nodes (most connected - your core abstractions)
1. `User` - 651 edges
2. `Branch` - 547 edges
3. `Tenant` - 261 edges
4. `apiClient()` - 219 edges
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
- `test_invariants_preserved()` --uses--> `StructuredCard`  [INFERRED]
  backend/tests/test_ai_router_gate_acceptance.py → backend/app/modules/ai/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (228 total, 114 thin omitted)

### Community 0 - "Badge"
Cohesion: 0.03
Nodes (61): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, BillAllocationItem (+53 more)

### Community 1 - "Tenant"
Cohesion: 0.08
Nodes (34): get_user_assigned_office_ids(), stream_chat_with_copilot(), StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool(), execute_consigner_consignee_tool(), execute_document_tool() (+26 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.07
Nodes (31): seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), lifespan(), normalize_tenant_locations_background(), seed_demo() (+23 more)

### Community 3 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.04
Nodes (43): handle_conversational_hc_booking(), validate_and_update_hc_draft(), build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft() (+35 more)

### Community 4 - "trip_service.py"
Cohesion: 0.12
Nodes (43): LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+35 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (112): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html() (+104 more)

### Community 6 - "Button"
Cohesion: 0.06
Nodes (58): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+50 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.09
Nodes (50): create_document(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_fastag_expense() (+42 more)

### Community 8 - "field_validator"
Cohesion: 0.09
Nodes (14): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate, create_loading_slip() (+6 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 10 - "cn"
Cohesion: 0.04
Nodes (77): LoginPage(), PlanOption, PLANS, SignupPage(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+69 more)

### Community 11 - "transport/service.py"
Cohesion: 0.07
Nodes (54): AppException, CompanyVehicleCreate, CompanyVehicleUpdate, DriverCreate, DriverUpdate, EWayBillCreate, FastagTripUpdate, HireChallanUpdate (+46 more)

### Community 12 - "Branch"
Cohesion: 0.05
Nodes (81): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+73 more)

### Community 13 - "uuid"
Cohesion: 0.06
Nodes (12): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+4 more)

### Community 14 - "profile/service.py"
Cohesion: 0.19
Nodes (31): sanitize_ft_base_url(), get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), delete_branch(), get_api_center_setting(), get_company_setting() (+23 more)

### Community 15 - "log_activity"
Cohesion: 0.14
Nodes (14): get_activity_logs(), build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+6 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.10
Nodes (48): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), delete_billing_client() (+40 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.10
Nodes (9): detect_telecom_operator(), FreightTigerClient, SIMConsentSimulate, SIMTripClose, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData (+1 more)

### Community 18 - "TestFASTagTracking"
Cohesion: 0.06
Nodes (21): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+13 more)

### Community 19 - "typing"
Cohesion: 0.04
Nodes (50): get_current_office(), get_current_user(), require_permission(), get_user_navigation(), login(), logout(), bump_tenant_cache_version(), cache_delete() (+42 more)

### Community 20 - "general/router.py"
Cohesion: 0.11
Nodes (51): ensure_record_office_access(), resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+43 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (28): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+20 more)

### Community 22 - "utils.ts"
Cohesion: 0.05
Nodes (53): BranchItem, IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, EInvoiceResponse, GenerateIRNPage(), VoucherRecord (+45 more)

### Community 23 - "PageHeader"
Cohesion: 0.04
Nodes (117): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraVoucherPage(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage() (+109 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (40): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+32 more)

### Community 25 - "formatCurrency"
Cohesion: 0.02
Nodes (175): loadPurchaseRegister(), SeriesCategoryItem, SeriesMasterItem, SeriesMasterPage(), STANDARD_VOUCHERS, FastagTrackingPage(), FastagTripSummary, LRSummary (+167 more)

### Community 27 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (44): ContraAccountOption, ContraType, LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption, EligibleInvoice (+36 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.10
Nodes (35): FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase, TripAdvanceBase, TripAdvanceCreate, TripAdvanceLineInput (+27 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "chat_with_copilot"
Cohesion: 0.04
Nodes (57): chat_with_copilot(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), handle_record_prefill_intent(), ChatMessage, ChatRequest, test_active_draft_destination_slot_filling() (+49 more)

### Community 31 - "Voucher"
Cohesion: 0.05
Nodes (84): CompanyBankAccountResponse, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, TransportInvoiceCreate, VoidVoucherRequest, VoucherCreate, calculate_bank_account_balance() (+76 more)

### Community 32 - "misc/router.py"
Cohesion: 0.14
Nodes (32): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+24 more)

### Community 34 - "fleet/service.py"
Cohesion: 0.13
Nodes (24): RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentUpdate, VehicleHealthUpdate, create_service(), create_tyre() (+16 more)

### Community 35 - "settings/router.py"
Cohesion: 0.12
Nodes (34): create_role(), list_roles(), list_users(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse (+26 more)

### Community 36 - "ai/router.py"
Cohesion: 0.03
Nodes (56): build_hc_preview_card(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), is_instructional_job_inquiry(), is_job_booking_intent() (+48 more)

### Community 37 - "typed_tools.py"
Cohesion: 0.09
Nodes (24): build_add_vehicle_driver_response(), build_how_to_lr_response(), filter_nav_suggestions(), get_lr_explanation_markdown(), get_lr_guide_response(), get_safe_general_or_refusal_response(), NavigationSuggestion, addConsigneePrompt() (+16 more)

### Community 38 - "test_journal_voucher_e2e.py"
Cohesion: 0.08
Nodes (29): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), get_account_by_code(), get_journal_adjustment_types_list(), preview_journal_voucher() (+21 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.10
Nodes (34): ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestResponse, BranchBase, BranchResponse, CompanySettingResponse, DLLookupResponse, DLTestRequest (+26 more)

### Community 40 - "httpx"
Cohesion: 0.07
Nodes (20): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+12 more)

### Community 41 - "general-purchase/page.tsx"
Cohesion: 0.03
Nodes (75): DashboardLayout(), WorkspaceCanvas(), ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId() (+67 more)

### Community 42 - "control/service.py"
Cohesion: 0.08
Nodes (37): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+29 more)

### Community 43 - "reports/service.py"
Cohesion: 0.10
Nodes (37): BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse, ExportJobCreate (+29 more)

### Community 44 - "classify_intent_and_entities"
Cohesion: 0.07
Nodes (18): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+10 more)

### Community 45 - "AIDraftStore"
Cohesion: 0.08
Nodes (9): AIDraftStore, test_real_postgres_hire_challan_financial_precision(), test_real_postgres_job_creation(), test_real_postgres_migration_idempotent_and_archival_rollback(), test_real_postgres_rbac_permission_rejection(), test_real_postgres_unique_constraint_enforcement(), test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock() (+1 more)

### Community 47 - "Tenant"
Cohesion: 0.04
Nodes (72): Entitlement, Plan, PlatformAdmin, Tenant, build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog() (+64 more)

### Community 48 - "Account"
Cohesion: 0.04
Nodes (84): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_fastag_ledger_schema(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+76 more)

### Community 49 - "AsyncSession"
Cohesion: 0.09
Nodes (44): create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient() (+36 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "lr-register/page.tsx"
Cohesion: 0.23
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+2 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.14
Nodes (18): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+10 more)

### Community 58 - "test_gps_tracking.py"
Cohesion: 0.10
Nodes (19): GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles() (+11 more)

### Community 59 - "create_purchase_bill"
Cohesion: 0.11
Nodes (24): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_payment_voucher(), create_purchase_bill(), test_part_payment_vendor_bill() (+16 more)

### Community 60 - "einvoicing/service.py"
Cohesion: 0.33
Nodes (8): get_gsp_provider(), cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn(), get_irn_list(), get_taxpayer_details(), EInvoiceRecord, EInvoiceStatus

### Community 61 - "session"
Cohesion: 0.04
Nodes (55): list_consignees(), list_consigners(), allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), ensure_series_table_schema(), extract_sequence_number() (+47 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "ArrivalReport"
Cohesion: 0.13
Nodes (18): ArrivalReportCreate, _build_search_variants(), create_arrival_report(), delete_arrival_report(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+10 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.15
Nodes (27): update_charge_head(), ChargeHeadUpdate, EmployeeMasterCreate, EmployeeMasterUpdate, activate_employee_imprest(), create_charge_head(), create_employee(), create_subgroup() (+19 more)

### Community 67 - "misc/schemas.py"
Cohesion: 0.16
Nodes (22): AccountBase, AccountCreate, AccountResponse, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, EmployeeImprestActivationRequest, EmployeeMasterBase (+14 more)

### Community 68 - "get"
Cohesion: 0.12
Nodes (12): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_permissions_schema_endpoint(), list_activity_logs(), list_series_categories(), list_series_masters() (+4 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "_load_user"
Cohesion: 0.29
Nodes (3): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.18
Nodes (7): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient, test_rc(), RCTestRequest, test_rc_connection()

### Community 72 - "is_admin_user"
Cohesion: 0.22
Nodes (16): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), _check_permission(), build_user_navigation(), ForbiddenException, list_vouchers() (+8 more)

### Community 73 - "react"
Cohesion: 0.04
Nodes (143): BillingClientItem, LedgerEntry, VoucherRecord, EInvoiceRecord, TaxpayerDetails, EmployeeRecord, defaultInitialValues, EmployeeRecord (+135 more)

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
Cohesion: 0.04
Nodes (73): seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), create_hire_challan(), get_all_hire_challans(), backfill_historical_company_isolation(), ensure_office_settings_and_coa(), run_migration(), AdminSetting (+65 more)

### Community 83 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 84 - "transport/schemas.py"
Cohesion: 0.10
Nodes (35): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse, EWayBillBase (+27 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.05
Nodes (41): clean_party_name(), handle_conversational_lr_booking(), resolve_or_create_consignee(), resolve_or_create_consigner(), resolve_or_create_location(), _build_lr_idempotent_response(), confirm_lr_draft(), ConfirmLRDraftRequest (+33 more)

### Community 88 - "create_branch"
Cohesion: 0.47
Nodes (5): BranchCreate, BranchUpdate, create_branch(), get_branches(), update_branch()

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
Cohesion: 0.08
Nodes (29): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, create_credit_debit_note(), create_general_invoice(), OSDebtorItem, OSDebtorResponse, get_os_debtor() (+21 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_issuing_office_system.py"
Cohesion: 0.24
Nodes (15): get_all_lrs(), UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping() (+7 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "test_phase6_exit_criteria.py"
Cohesion: 0.14
Nodes (7): compute_canonical_hash(), normalize_val(), test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 182 - "AsyncSession"
Cohesion: 0.12
Nodes (34): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+26 more)

### Community 184 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.14
Nodes (7): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 187 - "Job"
Cohesion: 0.32
Nodes (14): JobCreate, JobUpdate, create_job(), get_all_jobs(), get_job_by_id(), transition_job_status(), update_job(), update_lr() (+6 more)

### Community 190 - "SIMTripRecord"
Cohesion: 0.11
Nodes (6): resolve_freight_tiger_token(), SIMTripResponse, _calculate_loading_slip_total(), check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 192 - "GroupCompany"
Cohesion: 0.22
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), list_group_companies(), update_group_company(), GroupCompany

### Community 196 - "cancel_irn"
Cohesion: 0.31
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 200 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.20
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.17
Nodes (21): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+13 more)

### Community 204 - "get_consignee"
Cohesion: 0.27
Nodes (8): ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync(), test_consigner_location_sync()

### Community 207 - "update_subgroup"
Cohesion: 0.31
Nodes (8): update_subgroup(), update_tax_category(), SubgroupInGroupUpdate, TaxCategoryUpdate, delete_tax_category(), get_tax_category_by_id(), update_subgroup(), update_tax_category()

### Community 208 - "update_vendor"
Cohesion: 0.32
Nodes (7): create_vendor(), delete_vendor(), _ensure_vendor_columns(), get_vendor(), update_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 210 - "pydantic"
Cohesion: 0.43
Nodes (4): CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse

### Community 211 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 212 - "auth/router.py"
Cohesion: 0.13
Nodes (27): get_me(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse, TokenResponse, UserAuthSummary (+19 more)

### Community 213 - "get_account_by_id"
Cohesion: 0.47
Nodes (6): update_account(), AccountUpdate, create_account(), delete_account(), get_account_by_id(), update_account()

### Community 214 - "update_group_in_primary"
Cohesion: 0.47
Nodes (6): update_group_in_primary(), GroupInPrimaryUpdate, create_group_in_primary(), delete_group_in_primary(), get_group_in_primary_by_id(), update_group_in_primary()

### Community 215 - "update_primary_group"
Cohesion: 0.60
Nodes (5): update_primary_group(), PrimaryGroupUpdate, delete_primary_group(), get_primary_group_by_id(), update_primary_group()

### Community 231 - "dependencies.py"
Cohesion: 0.12
Nodes (30): resolve_office_scope(), download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss() (+22 more)

### Community 243 - "update_email_settings"
Cohesion: 0.22
Nodes (5): get_email_settings(), update_email_settings(), EmailSettingUpdate, get_email_setting(), update_email_setting()

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1838 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **114 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `Branch` to `Tenant`, `test_ai_phase4_job_and_challan.py`, `AsyncSession`, `fleet/router.py`, `profile/service.py`, `log_activity`, `typing`, `general/router.py`, `bank_statement_service.py`, `chat_with_copilot`, `Voucher`, `misc/router.py`, `settings/router.py`, `ai/router.py`, `typed_tools.py`, `test_journal_voucher_e2e.py`, `httpx`, `control/service.py`, `AIDraftStore`, `Tenant`, `AsyncSession`, `AsyncSession`, `Job`, `create_purchase_bill`, `session`, `misc/service.py`, `cancel_irn`, `get`, `_load_user`, `Client Component Flow (3)`, `is_admin_user`, `email_service.py`, `update_subgroup`, `tenant_db/models.py`, `auth/router.py`, `get_account_by_id`, `update_group_in_primary`, `test_ai_phase3_lr_creation.py`, `update_primary_group`, `test_issuing_office_system.py`, `dependencies.py`, `update_email_settings`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 511 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 511 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Badge` be split into smaller, more focused modules?**
  _Cohesion score 0.030864197530864196 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `AsyncSession` to `Tenant`, `sqlalchemy`, `test_ai_phase4_job_and_challan.py`, `fleet/router.py`, `field_validator`, `transport/service.py`, `Branch`, `profile/service.py`, `log_activity`, `typing`, `general/router.py`, `bank_statement_service.py`, `chat_with_copilot`, `Voucher`, `misc/router.py`, `settings/router.py`, `ai/router.py`, `typed_tools.py`, `test_journal_voucher_e2e.py`, `httpx`, `control/service.py`, `AIDraftStore`, `Tenant`, `Account`, `AsyncSession`, `AsyncSession`, `create_purchase_bill`, `Job`, `session`, `ArrivalReport`, `misc/service.py`, `cancel_irn`, `get`, `is_admin_user`, `update_subgroup`, `tenant_db/models.py`, `auth/router.py`, `get_account_by_id`, `update_group_in_primary`, `test_ai_phase3_lr_creation.py`, `update_primary_group`, `create_branch`, `create_purchase_bill`, `test_issuing_office_system.py`, `dependencies.py`, `update_email_settings`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 453 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 453 INFERRED edges - model-reasoned connections that need verification._
- **Should `Tenant` be split into smaller, more focused modules?**
  _Cohesion score 0.07655502392344497 - nodes in this community are weakly interconnected._
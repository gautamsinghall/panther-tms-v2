# Graph Report - panther-tms-v2  (2026-12-09)

## Corpus Check
- 472 files · ~808,555 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5408 nodes · 23131 edges · 228 communities (104 shown, 124 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 2964 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `47795e4d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Badge
- Tenant
- sqlalchemy
- ai/router.py
- trip_service.py
- AsyncSession
- Button
- fleet/router.py
- field_validator
- payment-voucher/page.tsx
- cn
- transport/service.py
- Branch
- httpx
- profile/service.py
- log_activity
- General Consignor & Consignee Masters
- FreightTigerClient
- TestFASTagTracking
- typing
- _get_by_id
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
- re
- GSPProviderInterface
- fleet/service.py
- ensure_record_office_access
- lr_draft_service.py
- typed_tools.py
- test_journal_voucher_e2e.py
- profile/schemas.py
- accounts/schemas.py
- general-purchase/page.tsx
- reports/service.py
- classify_intent_and_entities
- AIDraftStore
- Tenant
- Account
- settings/router.py
- package.json
- CompanySetting
- Client Component Flow
- lr-register/page.tsx
- _propagate_child_issuing_office_id
- BaseDraftBackend
- toast-provider.tsx
- statements/service.py
- resolve_write_office_id
- test_transport_invoice_voucher_e2e.py
- build_system_prompt
- session
- dependencies
- ArrivalReport
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- AsyncSession
- Client Component Flow (2)
- _load_user
- Client Component Flow (3)
- test_profile_and_notifications_resilience.py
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
- Job
- InMemoryDraftBackend
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- pytest
- Docker Compose.Yml Component Flow (8)
- Multi-Tenant Auth & Permissions (9)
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
- Any
- sanitize_chat_history_for_external_llm
- output_guards.py
- SIMTripRecord
- GroupCompany
- NavigationSuggestion
- email_service.py
- fastag_expense_service.py
- transport_reports/service.py
- get_consignee
- register_error_handlers
- update_vendor
- LoadType
- CacheControlMiddleware
- home/router.py
- ApiCenterSettingUpdate
- test_phase3_exit_criteria.py
- test_phase4_exit_criteria.py
- normalize_val
- User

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
- `test_trip_context_lite_and_driver_account_provisioning()` --uses--> `AccountResponse`  [INFERRED]
  backend/tests/test_performance_optimizations.py → backend/app/modules/misc/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (228 total, 124 thin omitted)

### Community 0 - "Badge"
Cohesion: 0.03
Nodes (61): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, BillAllocationItem (+53 more)

### Community 1 - "Tenant"
Cohesion: 0.09
Nodes (31): get_user_assigned_office_ids(), stream_chat_with_copilot(), event_generator(), StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool(), execute_consigner_consignee_tool() (+23 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.05
Nodes (57): PlatformAdmin, WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete() (+49 more)

### Community 3 - "ai/router.py"
Cohesion: 0.02
Nodes (101): QuotaExceededException, AIDraft, build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft(), build_job_preview_card() (+93 more)

### Community 4 - "trip_service.py"
Cohesion: 0.13
Nodes (40): LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements(), _build_and_validate_advance_lines() (+32 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (96): add_sim_trip_comment(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html(), close_sim_trip(), create_arrival_report() (+88 more)

### Community 6 - "Button"
Cohesion: 0.06
Nodes (58): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+50 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.10
Nodes (45): create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_fastag_expense(), delete_trip_expense() (+37 more)

### Community 8 - "field_validator"
Cohesion: 0.08
Nodes (18): ArrivalReportBase, ArrivalReportResponse, LoadingSlipBase, LoadingSlipCreate, LoadingSlipResponse, LoadingSlipUpdate, LRBase, LRInvoiceItem (+10 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 10 - "cn"
Cohesion: 0.04
Nodes (77): LoginPage(), PlanOption, PLANS, SignupPage(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+69 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (75): AppException, ResourceNotFoundException, add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), check_and_deduct_sim_credit(), close_sim_trip(), create_company_vehicle() (+67 more)

### Community 12 - "Branch"
Cohesion: 0.07
Nodes (27): get_billing_client_ledger_detail(), get_billing_clients_with_due_bills_endpoint(), get_client_open_invoices(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_contra_eligible_accounts_endpoint(), get_driver_ledger_detail(), get_eligible_invoices_for_note_endpoint() (+19 more)

### Community 13 - "httpx"
Cohesion: 0.10
Nodes (8): test_free_plan_limits_and_feature_locks(), test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root(), test_phase1_exit_criteria_e2e(), test_phase2_end_to_end_exit_criteria(), test_job_and_lr_state_machine_transitions()

### Community 14 - "profile/service.py"
Cohesion: 0.14
Nodes (32): resolve_freight_tiger_token(), sanitize_ft_base_url(), delete_branch_record(), ApiCenterSettingResponse, DLLookupResponse, RCLookupResponse, TaxApiCounterResponse, TaxApiTransactionItem (+24 more)

### Community 15 - "log_activity"
Cohesion: 0.17
Nodes (13): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserActivity, test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+5 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.12
Nodes (34): update_consigner(), create_billing_client(), create_consigner(), create_industry(), create_location(), create_packing_method(), create_unit(), delete_billing_client() (+26 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.10
Nodes (6): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), TestFASTagTracking

### Community 19 - "typing"
Cohesion: 0.05
Nodes (50): get_current_user(), build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+42 more)

### Community 20 - "_get_by_id"
Cohesion: 0.14
Nodes (18): update_billing_client(), update_industry(), update_location(), update_packing_method(), update_unit(), BillingClientUpdate, LocationUpdate, MethodOfPackingUpdate (+10 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (29): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+21 more)

### Community 22 - "utils.ts"
Cohesion: 0.05
Nodes (53): BranchItem, IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, EInvoiceResponse, GenerateIRNPage(), VoucherRecord (+45 more)

### Community 23 - "PageHeader"
Cohesion: 0.04
Nodes (117): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraVoucherPage(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage() (+109 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (39): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate (+31 more)

### Community 25 - "formatCurrency"
Cohesion: 0.02
Nodes (175): loadPurchaseRegister(), SeriesCategoryItem, SeriesMasterItem, SeriesMasterPage(), STANDARD_VOUCHERS, FastagTrackingPage(), FastagTripSummary, LRSummary (+167 more)

### Community 27 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (44): ContraAccountOption, ContraType, LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption, EligibleInvoice (+36 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (40): FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase, TripAdvanceBase, TripAdvanceCreate, TripAdvanceLineInput (+32 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "chat_with_copilot"
Cohesion: 0.07
Nodes (42): chat_with_copilot(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling() (+34 more)

### Community 31 - "Voucher"
Cohesion: 0.05
Nodes (77): CompanyBankAccountResponse, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoucherCreate, calculate_account_balance() (+69 more)

### Community 32 - "re"
Cohesion: 0.07
Nodes (31): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), classify_copilot_message_intent(), detect_delete_record_request(), get_tms_guidance_response() (+23 more)

### Community 34 - "fleet/service.py"
Cohesion: 0.12
Nodes (28): create_document(), update_document(), RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate (+20 more)

### Community 35 - "ensure_record_office_access"
Cohesion: 0.08
Nodes (26): ensure_record_office_access(), bulk_confirm_ready_lines_endpoint(), delete_company_bank_account(), get_bank_statement_import(), get_company_bank_account(), get_default_bank_account_for_office_endpoint(), get_journal_adjustment_types_endpoint(), get_skipped_entries_report_endpoint() (+18 more)

### Community 36 - "lr_draft_service.py"
Cohesion: 0.05
Nodes (34): clean_party_name(), extract_booking_entities_via_llm(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle(), is_valid_location_name(), is_valid_party_name() (+26 more)

### Community 37 - "typed_tools.py"
Cohesion: 0.13
Nodes (18): NavigationSuggestion, addConsigneePrompt(), driverBalance(), format_currency(), getHowTo(), getKnowledge(), getLedgerSummary(), getLRFreight() (+10 more)

### Community 38 - "test_journal_voucher_e2e.py"
Cohesion: 0.13
Nodes (19): JournalEntryLineCreate, JournalVoucherCreate, create_journal_voucher(), get_account_by_code(), get_journal_adjustment_types_list(), e2e_session(), journal_session(), test_accrued_income_accounting() (+11 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.10
Nodes (36): change_user_password(), test_dl(), test_ewb(), test_gst(), test_pan(), test_rc(), ApiCenterTestRequest, ApiCenterTestResponse (+28 more)

### Community 40 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (44): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+36 more)

### Community 41 - "general-purchase/page.tsx"
Cohesion: 0.03
Nodes (75): DashboardLayout(), WorkspaceCanvas(), ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId() (+67 more)

### Community 43 - "reports/service.py"
Cohesion: 0.10
Nodes (37): BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse, ExportJobCreate (+29 more)

### Community 44 - "classify_intent_and_entities"
Cohesion: 0.06
Nodes (23): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+15 more)

### Community 47 - "Tenant"
Cohesion: 0.04
Nodes (71): Entitlement, Plan, Tenant, get_authorized_navigation_catalog(), handle_conversational_lr_booking(), is_cancel_intent(), get_active_lr_draft(), get_ai_tenant_db() (+63 more)

### Community 48 - "Account"
Cohesion: 0.05
Nodes (60): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_fastag_ledger_schema(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+52 more)

### Community 49 - "settings/router.py"
Cohesion: 0.04
Nodes (100): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+92 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "CompanySetting"
Cohesion: 0.17
Nodes (7): update_company(), BranchUpdate, CompanySettingUpdate, EmailSettingResponse, EmailSettingUpdate, update_company_setting(), CompanySetting

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "lr-register/page.tsx"
Cohesion: 0.23
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+2 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.14
Nodes (22): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+14 more)

### Community 58 - "resolve_write_office_id"
Cohesion: 0.14
Nodes (21): check_entitlement_limit(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+13 more)

### Community 59 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.10
Nodes (14): TransportInvoiceCreate, create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), TaxCategory, e2e_session(), hier_session(), e2e_session(), e2e_session() (+6 more)

### Community 60 - "build_system_prompt"
Cohesion: 0.11
Nodes (13): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+5 more)

### Community 61 - "session"
Cohesion: 0.05
Nodes (47): list_consignees(), list_consigners(), allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), ensure_series_table_schema(), extract_sequence_number() (+39 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "ArrivalReport"
Cohesion: 0.13
Nodes (19): _build_arrival_report_response(), ArrivalReportCreate, ArrivalReportUpdate, _build_search_variants(), create_arrival_report(), delete_arrival_report(), _fmt_city(), _fmt_date() (+11 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (83): delete_account(), delete_charge_head(), delete_employee(), delete_group_in_primary(), delete_primary_group(), delete_subgroup(), delete_tax_category(), update_account() (+75 more)

### Community 68 - "AsyncSession"
Cohesion: 0.16
Nodes (9): confirm_and_post_statement_line_endpoint(), _ensure_bank_statement_line_access(), ignore_statement_line_endpoint(), map_line_response(), map_party_statement_line_endpoint(), preview_journal_voucher_endpoint(), resolve_line_question_endpoint(), sync_tally_schema_endpoint() (+1 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.15
Nodes (8): FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), ensure_company_isolation_schema(), test_company_isolation_schema_covers_all_office_tables(), test_fastag_wallet_rolls_back_before_company_setting(), test_fastag_wallet_shows_office_and_legacy_unassigned_history(), test_notifications_isolates_missing_column_without_500()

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
Cohesion: 0.05
Nodes (40): sync_arrival_report_accounting_vouchers(), backfill_historical_company_isolation(), ensure_office_settings_and_coa(), run_migration(), AdminSetting, BillingClient, ChargeHead, CompanyVehicle (+32 more)

### Community 83 - "PantherKnowledgeEngine"
Cohesion: 0.07
Nodes (14): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_bilingual_glossary_enrichment(), test_frontend_pages_knowledge_chunks() (+6 more)

### Community 84 - "transport/schemas.py"
Cohesion: 0.05
Nodes (69): CompanyVehicleBase, CompanyVehicleCreate, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+61 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "Job"
Cohesion: 0.09
Nodes (27): HireChallanCreate, JobCreate, JobUpdate, LRCreate, create_hire_challan(), create_job(), create_lr(), get_all_jobs() (+19 more)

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

### Community 95 - "pytest"
Cohesion: 0.06
Nodes (48): ContraVoucherCreate, CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest (+40 more)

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

### Community 104 - "einvoicing/service.py"
Cohesion: 0.08
Nodes (22): compute_canonical_hash(), get_gsp_provider(), cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), map_einvoice_response(), CancelIRNRequest (+14 more)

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
Cohesion: 0.17
Nodes (25): create_new_branch(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet(), get_gst_counter() (+17 more)

### Community 184 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.14
Nodes (7): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 187 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 190 - "SIMTripRecord"
Cohesion: 0.15
Nodes (3): check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 192 - "GroupCompany"
Cohesion: 0.24
Nodes (8): update_group_company(), GroupCompanyUpdate, _assign_billing_clients(), create_group_company(), get_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 196 - "NavigationSuggestion"
Cohesion: 0.22
Nodes (5): build_add_vehicle_driver_response(), build_how_to_lr_response(), get_lr_explanation_markdown(), get_lr_guide_response(), get_safe_general_or_refusal_response()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.20
Nodes (19): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+11 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.11
Nodes (33): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+25 more)

### Community 204 - "get_consignee"
Cohesion: 0.38
Nodes (5): update_consignee(), create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync()

### Community 207 - "register_error_handlers"
Cohesion: 0.36
Nodes (6): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler()

### Community 208 - "update_vendor"
Cohesion: 0.27
Nodes (10): update_vendor(), VendorUpdate, create_vendor(), delete_vendor(), _ensure_vendor_columns(), get_vendor(), list_vendors(), update_vendor() (+2 more)

### Community 210 - "LoadType"
Cohesion: 0.33
Nodes (6): update_load_type(), LoadTypeUpdate, create_load_type(), get_load_type(), update_load_type(), LoadType

### Community 212 - "home/router.py"
Cohesion: 0.18
Nodes (18): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+10 more)

### Community 213 - "ApiCenterSettingUpdate"
Cohesion: 0.47
Nodes (6): test_wheelseye(), ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, test_wheelseye_connection(), test_api_center_wheelseye_schema()

### Community 231 - "User"
Cohesion: 0.05
Nodes (122): get_current_company_admin(), get_current_office(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), resolve_office_scope() (+114 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1839 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **124 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `Tenant`, `sqlalchemy`, `ai/router.py`, `AsyncSession`, `fleet/router.py`, `Branch`, `profile/service.py`, `log_activity`, `General Consignor & Consignee Masters`, `typing`, `_get_by_id`, `bank_statement_service.py`, `chat_with_copilot`, `Voucher`, `fleet/service.py`, `ensure_record_office_access`, `lr_draft_service.py`, `typed_tools.py`, `test_journal_voucher_e2e.py`, `profile/schemas.py`, `Tenant`, `Account`, `settings/router.py`, `CompanySetting`, `AsyncSession`, `resolve_write_office_id`, `session`, `GroupCompany`, `misc/service.py`, `AsyncSession`, `transport_reports/service.py`, `get_consignee`, `update_vendor`, `tenant_db/models.py`, `LoadType`, `PantherKnowledgeEngine`, `home/router.py`, `ApiCenterSettingUpdate`, `Job`, `pytest`, `einvoicing/service.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 511 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 511 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Badge` be split into smaller, more focused modules?**
  _Cohesion score 0.030864197530864196 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `User` to `Tenant`, `sqlalchemy`, `ai/router.py`, `AsyncSession`, `fleet/router.py`, `field_validator`, `transport/service.py`, `profile/service.py`, `log_activity`, `General Consignor & Consignee Masters`, `typing`, `_get_by_id`, `bank_statement_service.py`, `general/schemas.py`, `chat_with_copilot`, `Voucher`, `fleet/service.py`, `ensure_record_office_access`, `lr_draft_service.py`, `typed_tools.py`, `test_journal_voucher_e2e.py`, `Tenant`, `Account`, `settings/router.py`, `CompanySetting`, `AsyncSession`, `resolve_write_office_id`, `test_transport_invoice_voucher_e2e.py`, `session`, `ArrivalReport`, `GroupCompany`, `misc/service.py`, `test_profile_and_notifications_resilience.py`, `transport_reports/service.py`, `get_consignee`, `update_vendor`, `tenant_db/models.py`, `LoadType`, `PantherKnowledgeEngine`, `home/router.py`, `Job`, `pytest`, `einvoicing/service.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 453 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 453 INFERRED edges - model-reasoned connections that need verification._
- **Should `Tenant` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
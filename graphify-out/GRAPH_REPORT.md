# Graph Report - panther-tms-v2  (2026-12-09)

## Corpus Check
- 472 files · ~807,963 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5408 nodes · 23141 edges · 218 communities (103 shown, 115 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 3124 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c130d983`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Badge
- Tenant
- sqlalchemy
- test_ai_real_postgres_redis.py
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
- errors.py
- general/router.py
- bank_statement_service.py
- utils.ts
- PageHeader
- general/schemas.py
- formatCurrency
- log_activity
- normal-purchase/page.tsx
- fleet/schemas.py
- home/service.py
- chat_with_copilot
- Voucher
- misc/service.py
- GSPProviderInterface
- fleet/service.py
- settings/router.py
- ai/router.py
- typed_tools.py
- test_journal_voucher_e2e.py
- profile/schemas.py
- settings/service.py
- general-purchase/page.tsx
- control/service.py
- reports/service.py
- test_tenancy.py
- test_performance_optimizations.py
- Tenant
- Account
- AsyncSession
- package.json
- CompanySetting
- Client Component Flow
- lr-register/page.tsx
- _propagate_child_issuing_office_id
- Any
- toast-provider.tsx
- statements/service.py
- test_gps_tracking.py
- accounts/schemas.py
- einvoicing/service.py
- session
- dependencies
- get_consignment_360
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_loading_slip.py
- list_activity_logs
- Client Component Flow (2)
- _load_user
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
- ApiCenterSettingUpdate
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- get_all_tenant_db_names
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
- AsyncSession
- json_serial
- test_arrival_lr_options_and_auto_series
- SIMTripRecord
- email_service.py
- fastag_expense_service.py
- LR
- main.py
- auth/router.py
- dependencies.py
- update_email_settings

## God Nodes (most connected - your core abstractions)
1. `User` - 652 edges
2. `Branch` - 621 edges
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

## Communities (218 total, 115 thin omitted)

### Community 0 - "Badge"
Cohesion: 0.03
Nodes (61): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, BillAllocationItem (+53 more)

### Community 1 - "Tenant"
Cohesion: 0.04
Nodes (50): get_user_assigned_office_ids(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), _check_restricted_module_before_rag(), clear_chat_session(), _filter_history_for_office(), get_active_lr_draft(), get_blocked_delete_message() (+42 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.10
Nodes (21): seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), lifespan(), seed_demo(), run_migration() (+13 more)

### Community 3 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (61): Entitlement, QuotaExceededException, AIDraft, AIDraftStore, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number() (+53 more)

### Community 4 - "trip_service.py"
Cohesion: 0.14
Nodes (41): AppException, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements() (+33 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (98): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html() (+90 more)

### Community 6 - "Button"
Cohesion: 0.06
Nodes (58): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+50 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.10
Nodes (49): create_document(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_fastag_expense() (+41 more)

### Community 8 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 10 - "cn"
Cohesion: 0.04
Nodes (77): LoginPage(), PlanOption, PLANS, SignupPage(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+69 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (58): CompanyVehicleUpdate, DriverUpdate, HireChallanUpdate, JobUpdate, MarketVehicleUpdate, VehicleOwnerUpdate, add_sim_trip_comment(), check_and_deduct_fastag_credit() (+50 more)

### Community 12 - "Branch"
Cohesion: 0.04
Nodes (81): get_effective_role(), is_admin_user(), _matches_permission(), _check_permission(), resolve_office_scope(), ForbiddenException, confirm_and_post_statement_line_endpoint(), create_journal_voucher_endpoint() (+73 more)

### Community 13 - "main.py"
Cohesion: 0.03
Nodes (32): compute_canonical_hash(), normalize_val(), _call_groq(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response() (+24 more)

### Community 14 - "profile/service.py"
Cohesion: 0.16
Nodes (36): sanitize_ft_base_url(), get_gst_pan_client(), test_gst(), test_pan(), ApiCenterSettingResponse, GSTLookupResponse, GSTTestRequest, GSTTestResponse (+28 more)

### Community 15 - "log_activity"
Cohesion: 0.16
Nodes (13): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserOfficeAssignment, test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+5 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.05
Nodes (81): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+73 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.10
Nodes (8): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, update_sim_trip(), TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (19): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+11 more)

### Community 19 - "errors.py"
Cohesion: 0.11
Nodes (12): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+4 more)

### Community 20 - "general/router.py"
Cohesion: 0.11
Nodes (51): ensure_record_office_access(), bulk_confirm_ready_lines_endpoint(), delete_billing_client(), delete_consignee(), delete_consigner(), delete_group_company(), delete_industry(), delete_load_type() (+43 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (30): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+22 more)

### Community 22 - "utils.ts"
Cohesion: 0.05
Nodes (53): BranchItem, IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, EInvoiceResponse, GenerateIRNPage(), VoucherRecord (+45 more)

### Community 23 - "PageHeader"
Cohesion: 0.04
Nodes (117): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraVoucherPage(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage() (+109 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (47): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+39 more)

### Community 25 - "formatCurrency"
Cohesion: 0.02
Nodes (175): loadPurchaseRegister(), SeriesCategoryItem, SeriesMasterItem, SeriesMasterPage(), STANDARD_VOUCHERS, FastagTrackingPage(), FastagTripSummary, LRSummary (+167 more)

### Community 26 - "log_activity"
Cohesion: 0.08
Nodes (44): check_entitlement_limit(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+36 more)

### Community 27 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (44): ContraAccountOption, ContraType, LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption, EligibleInvoice (+36 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.10
Nodes (37): FastagExpenseBase, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase, TripAdvanceBase, TripAdvanceCreate, TripAdvanceLineInput, TripAdvanceLineResponse (+29 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "chat_with_copilot"
Cohesion: 0.05
Nodes (51): anonymize_system_context(), chat_with_copilot(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup() (+43 more)

### Community 31 - "Voucher"
Cohesion: 0.04
Nodes (84): CompanyBankAccountResponse, ContraVoucherCreate, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill() (+76 more)

### Community 32 - "misc/service.py"
Cohesion: 0.05
Nodes (107): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+99 more)

### Community 34 - "fleet/service.py"
Cohesion: 0.12
Nodes (26): RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate, create_document() (+18 more)

### Community 35 - "settings/router.py"
Cohesion: 0.10
Nodes (40): get_permissions_schema(), create_role(), create_user(), list_roles(), map_user_to_list_item(), update_role(), update_user(), ActivityFiltersResponse (+32 more)

### Community 36 - "ai/router.py"
Cohesion: 0.02
Nodes (76): is_hire_challan_intent(), is_instructional_hc_inquiry(), classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix() (+68 more)

### Community 37 - "typed_tools.py"
Cohesion: 0.10
Nodes (24): get_job_guide_response(), NavigationSuggestion, addConsigneePrompt(), driverBalance(), format_currency(), getHowTo(), getKnowledge(), getLedgerSummary() (+16 more)

### Community 38 - "test_journal_voucher_e2e.py"
Cohesion: 0.12
Nodes (19): preview_journal_voucher_endpoint(), JournalEntryLineCreate, JournalVoucherCreate, create_journal_voucher(), get_journal_adjustment_types_list(), preview_journal_voucher(), update_journal_voucher(), test_accrued_income_accounting() (+11 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.11
Nodes (30): change_user_password(), test_dl(), test_ewb(), test_rc(), ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchResponse (+22 more)

### Community 40 - "settings/service.py"
Cohesion: 0.14
Nodes (17): create_staff_recipient(), delete_staff_recipient(), test_email_gateway(), update_staff_recipient(), EmailTestRequest, StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient() (+9 more)

### Community 41 - "general-purchase/page.tsx"
Cohesion: 0.03
Nodes (75): DashboardLayout(), WorkspaceCanvas(), ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId() (+67 more)

### Community 42 - "control/service.py"
Cohesion: 0.11
Nodes (31): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+23 more)

### Community 43 - "reports/service.py"
Cohesion: 0.10
Nodes (38): trigger_report_export(), BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse (+30 more)

### Community 44 - "test_tenancy.py"
Cohesion: 0.23
Nodes (7): generate_tenant_id(), get_tenant_id_from_request(), sanitize_company_code(), test_generate_tenant_id(), test_get_tenant_id_from_headers(), test_sanitize_company_code(), test_tenant_engine_isolation()

### Community 45 - "test_performance_optimizations.py"
Cohesion: 0.25
Nodes (11): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+3 more)

### Community 47 - "Tenant"
Cohesion: 0.04
Nodes (70): Plan, PlatformAdmin, Tenant, TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), invalidate_tenant_cache(), _verify_tenant_active() (+62 more)

### Community 48 - "Account"
Cohesion: 0.05
Nodes (57): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_fastag_ledger_schema(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+49 more)

### Community 49 - "AsyncSession"
Cohesion: 0.10
Nodes (33): create_series_category(), create_series_master(), delete_role(), delete_series_category(), delete_series_master(), get_activity_filters(), list_series_categories(), set_default_series() (+25 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "CompanySetting"
Cohesion: 0.17
Nodes (7): update_company(), BranchUpdate, CompanySettingUpdate, EmailSettingResponse, EmailSettingUpdate, update_company_setting(), CompanySetting

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "lr-register/page.tsx"
Cohesion: 0.23
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+2 more)

### Community 55 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.16
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (18): GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles() (+10 more)

### Community 59 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (66): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+58 more)

### Community 60 - "einvoicing/service.py"
Cohesion: 0.21
Nodes (12): get_gsp_provider(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn() (+4 more)

### Community 61 - "session"
Cohesion: 0.04
Nodes (53): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+45 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "get_consignment_360"
Cohesion: 0.33
Nodes (7): _build_search_variants(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name(), get_consignment_360(), search_consignment_360_suggestions()

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "test_loading_slip.py"
Cohesion: 0.44
Nodes (8): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), test_loading_slip_series_and_lifecycle()

### Community 68 - "list_activity_logs"
Cohesion: 0.25
Nodes (4): get_activity_stats(), list_activity_logs(), get_activity_logs(), get_activity_stats_service()

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "_load_user"
Cohesion: 0.29
Nodes (3): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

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
Cohesion: 0.07
Nodes (36): backfill_historical_company_isolation(), ensure_company_isolation_schema(), ensure_office_settings_and_coa(), run_migration(), AdminSetting, ArrivalReport, ChargeHead, CompanyVehicle (+28 more)

### Community 83 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 84 - "transport/schemas.py"
Cohesion: 0.10
Nodes (28): CompanyVehicleBase, CompanyVehicleResponse, DriverBase, DriverCreate, DriverResponse, EWayBillBase, EWayBillCreate, GPSHistoryResponse (+20 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.04
Nodes (50): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_valid_location_name(), is_valid_party_name(), parse_lr_entities_from_text() (+42 more)

### Community 88 - "create_branch"
Cohesion: 0.53
Nodes (5): create_new_branch(), BranchCreate, create_branch(), get_branches(), update_branch()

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
Nodes (30): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+22 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "ApiCenterSettingUpdate"
Cohesion: 0.47
Nodes (6): test_wheelseye(), ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, test_wheelseye_connection(), test_api_center_wheelseye_schema()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "get_all_tenant_db_names"
Cohesion: 0.33
Nodes (3): get_all_tenant_db_names(), rollback_migration(), run_migration()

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
Cohesion: 0.15
Nodes (25): delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet(), get_gst_counter() (+17 more)

### Community 190 - "SIMTripRecord"
Cohesion: 0.10
Nodes (8): resolve_freight_tiger_token(), SIMTripResponse, check_and_deduct_sim_credit(), check_sim_wallet_balance(), create_sim_trip(), SIMTripRecord, SimWalletTransaction, TestSIMTrackingWallet

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.19
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "LR"
Cohesion: 0.06
Nodes (61): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+53 more)

### Community 211 - "main.py"
Cohesion: 0.11
Nodes (8): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 212 - "auth/router.py"
Cohesion: 0.11
Nodes (28): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+20 more)

### Community 231 - "dependencies.py"
Cohesion: 0.06
Nodes (47): get_current_company_admin(), get_current_office(), get_current_user(), require_permission(), EntitlementLockedException, cancel_irn(), generate_irn(), get_einvoice() (+39 more)

### Community 243 - "update_email_settings"
Cohesion: 0.32
Nodes (4): update_email_settings(), EmailSettingResponse, EmailSettingUpdate, update_email_setting()

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1839 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **115 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `general/router.py` to `Tenant`, `test_ai_real_postgres_redis.py`, `AsyncSession`, `fleet/router.py`, `transport/service.py`, `Branch`, `main.py`, `profile/service.py`, `log_activity`, `General Consignor & Consignee Masters`, `bank_statement_service.py`, `general/schemas.py`, `log_activity`, `chat_with_copilot`, `Voucher`, `misc/service.py`, `settings/router.py`, `ai/router.py`, `typed_tools.py`, `test_journal_voucher_e2e.py`, `settings/service.py`, `control/service.py`, `reports/service.py`, `test_performance_optimizations.py`, `Tenant`, `Account`, `AsyncSession`, `CompanySetting`, `AsyncSession`, `accounts/schemas.py`, `session`, `test_loading_slip.py`, `LR`, `tenant_db/models.py`, `auth/router.py`, `test_ai_phase3_lr_creation.py`, `create_branch`, `create_purchase_bill`, `dependencies.py`, `update_email_settings`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 587 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 587 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Badge` be split into smaller, more focused modules?**
  _Cohesion score 0.030864197530864196 - nodes in this community are weakly interconnected._
- **Why does `User` connect `AsyncSession` to `Tenant`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `Branch`, `main.py`, `profile/service.py`, `log_activity`, `General Consignor & Consignee Masters`, `general/router.py`, `bank_statement_service.py`, `log_activity`, `chat_with_copilot`, `Voucher`, `misc/service.py`, `settings/router.py`, `ai/router.py`, `typed_tools.py`, `test_journal_voucher_e2e.py`, `profile/schemas.py`, `settings/service.py`, `control/service.py`, `reports/service.py`, `test_performance_optimizations.py`, `Tenant`, `Account`, `AsyncSession`, `CompanySetting`, `AsyncSession`, `accounts/schemas.py`, `session`, `list_activity_logs`, `_load_user`, `LR`, `tenant_db/models.py`, `auth/router.py`, `test_ai_phase3_lr_creation.py`, `create_branch`, `ApiCenterSettingUpdate`, `dependencies.py`, `update_email_settings`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Are the 527 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 527 INFERRED edges - model-reasoned connections that need verification._
- **Should `Tenant` be split into smaller, more focused modules?**
  _Cohesion score 0.04454614797864226 - nodes in this community are weakly interconnected._
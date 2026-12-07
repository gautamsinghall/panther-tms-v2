# Graph Report - panther-tms-v2  (2026-12-07)

## Corpus Check
- 461 files · ~771,740 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5193 nodes · 20986 edges · 212 communities (103 shown, 109 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 2478 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c73cebd6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Button
- Branch
- sqlalchemy
- test_ai_phase3_lr_creation.py
- trip_service.py
- AsyncSession
- cn
- fleet/router.py
- field_validator
- payment-voucher/page.tsx
- ai/provider.py
- transport/service.py
- Branch
- main.py
- test_session
- log_activity
- General Consignor & Consignee Masters
- FreightTigerClient
- TestFASTagTracking
- errors.py
- general/router.py
- bank_statement_service.py
- chat_with_copilot
- apiClient
- general/schemas.py
- formatCurrency
- StructuredCard
- normal-purchase/page.tsx
- fleet/schemas.py
- home/service.py
- test_ai_perfect_tms_enhancements.py
- accounts/service.py
- misc/service.py
- typing
- fleet/service.py
- settings/router.py
- ai/router.py
- sqlalchemy_orm
- auth/service.py
- profile/router.py
- settings/service.py
- normal-purchase/page.tsx
- control/service.py
- reports/service.py
- tenancy.py
- main.py
- master-ledger/page.tsx
- reports/router.py
- test_transport_invoice_voucher_e2e.py
- package.json
- json
- Client Component Flow
- e2e_session
- parse_job_entities_from_text
- Any
- toast-provider.tsx
- statements/service.py
- transport/schemas.py
- accounts/schemas.py
- create_branch
- session
- dependencies
- next
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- hire-challan/page.tsx
- session
- Client Component Flow (2)
- tasks.py
- Client Component Flow (3)
- theme-context.tsx
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- PantherKnowledgeEngine
- SeriesMaster
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- e2e_session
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
- profile/service.py
- AsyncSession
- pytest
- test_issuing_office_system.py
- Any
- TestSIMTrackingWallet
- resolve_freight_tiger_token
- lr-register/page.tsx
- hc-register/page.tsx
- email_service.py
- journal-voucher/page.tsx
- GroupCompany
- asyncio
- Account
- test_live_api.py

## God Nodes (most connected - your core abstractions)
1. `User` - 584 edges
2. `Branch` - 316 edges
3. `Tenant` - 255 edges
4. `apiClient()` - 212 edges
5. `PageHeader()` - 203 edges
6. `react` - 187 edges
7. `Button` - 171 edges
8. `lucide-react` - 159 edges
9. `cn()` - 149 edges
10. `chat_with_copilot()` - 143 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `create_receipt_voucher()` --calls--> `get_account_by_id()`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/misc/service.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (212 total, 109 thin omitted)

### Community 0 - "Button"
Cohesion: 0.04
Nodes (82): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+74 more)

### Community 1 - "Branch"
Cohesion: 0.04
Nodes (87): Plan, Tenant, build_job_preview_card(), handle_conversational_job_booking(), get_active_lr_draft(), stream_chat_with_copilot(), classify_operational_intent(), execute_accounting_tool() (+79 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.11
Nodes (18): close_all_connections(), get_control_db(), get_tenant_engine(), seed_demo(), get_all_tenant_db_names(), rollback_migration(), run_migration(), run_migration() (+10 more)

### Community 3 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.04
Nodes (55): QuotaExceededException, clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+47 more)

### Community 4 - "trip_service.py"
Cohesion: 0.12
Nodes (39): TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements() (+31 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (107): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html() (+99 more)

### Community 6 - "cn"
Cohesion: 0.04
Nodes (96): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+88 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.11
Nodes (40): create_document(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_trip_expense(), delete_tyre() (+32 more)

### Community 8 - "field_validator"
Cohesion: 0.08
Nodes (18): ArrivalReportBase, ArrivalReportResponse, LoadingSlipBase, LoadingSlipCreate, LoadingSlipResponse, LoadingSlipUpdate, LRBase, LRInvoiceItem (+10 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 10 - "ai/provider.py"
Cohesion: 0.10
Nodes (14): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm() (+6 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (94): AppException, ArrivalReportCreate, CompanyVehicleUpdate, DriverUpdate, HireChallanUpdate, JobUpdate, MarketVehicleUpdate, VehicleOwnerUpdate (+86 more)

### Community 12 - "Branch"
Cohesion: 0.04
Nodes (75): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+67 more)

### Community 13 - "main.py"
Cohesion: 0.06
Nodes (12): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+4 more)

### Community 15 - "log_activity"
Cohesion: 0.08
Nodes (26): get_current_company_admin(), require_permission(), _check_permission(), EntitlementLockedException, ForbiddenException, require_accounts_permission(), _check(), require_reports_permission() (+18 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.09
Nodes (57): create_billing_client(), create_consignee(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+49 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.08
Nodes (14): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+6 more)

### Community 19 - "errors.py"
Cohesion: 0.11
Nodes (12): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+4 more)

### Community 20 - "general/router.py"
Cohesion: 0.12
Nodes (39): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+31 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.08
Nodes (25): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), map_party_and_reprocess(), normalize_text() (+17 more)

### Community 22 - "chat_with_copilot"
Cohesion: 0.05
Nodes (46): ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved(), test_find_vehicle_dl01_searches_both_masters_and_lrs() (+38 more)

### Community 23 - "apiClient"
Cohesion: 0.05
Nodes (113): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), GeneralInvoicePage(), JournalVouchersPage(), MasterLedgerPage(), AccountsOverviewPage() (+105 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (53): update_consignee(), update_consigner(), update_group_company(), update_industry(), update_load_type(), update_location(), update_packing_method(), update_unit() (+45 more)

### Community 25 - "formatCurrency"
Cohesion: 0.03
Nodes (154): MonthlyPnLPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem, ButtonOnDeny() (+146 more)

### Community 26 - "StructuredCard"
Cohesion: 0.11
Nodes (25): _build_hc_idempotent_response(), _build_job_idempotent_response(), _build_lr_idempotent_response(), HireChallanConfirmationResponse, JobConfirmationResponse, LRConfirmationResponse, NavigationSuggestion, StructuredCard (+17 more)

### Community 27 - "normal-purchase/page.tsx"
Cohesion: 0.03
Nodes (61): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+53 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.10
Nodes (39): LinkedAdvanceSummaryItem, RepairServiceBase, RepairServiceCreate, TripAdvanceBase, TripAdvanceCreate, TripAdvanceLineInput, TripAdvanceSettle, TripAdvanceUpdate (+31 more)

### Community 29 - "home/service.py"
Cohesion: 0.13
Nodes (30): get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), ActiveTransitMovement, BusinessOverviewData, CorridorVolume (+22 more)

### Community 30 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.07
Nodes (18): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+10 more)

### Community 31 - "accounts/service.py"
Cohesion: 0.04
Nodes (82): CompanyBankAccountResponse, ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill() (+74 more)

### Community 32 - "misc/service.py"
Cohesion: 0.05
Nodes (110): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+102 more)

### Community 33 - "typing"
Cohesion: 0.05
Nodes (50): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns() (+42 more)

### Community 34 - "fleet/service.py"
Cohesion: 0.11
Nodes (26): RepairServiceUpdate, create_document(), create_service(), create_tyre(), delete_document(), delete_tyre(), _generate_advance_number(), _generate_expense_number() (+18 more)

### Community 35 - "settings/router.py"
Cohesion: 0.07
Nodes (71): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+63 more)

### Community 36 - "ai/router.py"
Cohesion: 0.03
Nodes (72): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), build_system_prompt(), detect_language() (+64 more)

### Community 37 - "sqlalchemy_orm"
Cohesion: 0.13
Nodes (21): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), ensure_series_table_schema(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc() (+13 more)

### Community 38 - "auth/service.py"
Cohesion: 0.10
Nodes (30): build_user_navigation(), get_me(), get_user_navigation(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+22 more)

### Community 39 - "profile/router.py"
Cohesion: 0.09
Nodes (36): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, CompanySettingResponse, DLLookupResponse (+28 more)

### Community 40 - "settings/service.py"
Cohesion: 0.09
Nodes (29): create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_series_master(), delete_staff_recipient() (+21 more)

### Community 41 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (59): DashboardLayout(), WorkspaceCanvas(), ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId() (+51 more)

### Community 42 - "control/service.py"
Cohesion: 0.10
Nodes (31): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+23 more)

### Community 43 - "reports/service.py"
Cohesion: 0.17
Nodes (32): BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse, ExportJobCreate (+24 more)

### Community 44 - "tenancy.py"
Cohesion: 0.13
Nodes (12): TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code(), _verify_tenant_active(), get_current_tenant() (+4 more)

### Community 45 - "main.py"
Cohesion: 0.10
Nodes (10): seed_plans_and_entitlements(), get_tenant_session_maker(), CacheControlMiddleware, health_check(), lifespan(), normalize_tenant_locations_background(), preflight_handler(), root() (+2 more)

### Community 47 - "master-ledger/page.tsx"
Cohesion: 0.13
Nodes (14): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+6 more)

### Community 48 - "reports/router.py"
Cohesion: 0.26
Nodes (14): download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+6 more)

### Community 49 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.24
Nodes (10): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_unbilled_and_invoice_register_reports() (+2 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "json"
Cohesion: 0.19
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 54 - "parse_job_entities_from_text"
Cohesion: 0.25
Nodes (3): parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party()

### Community 55 - "Any"
Cohesion: 0.05
Nodes (5): BaseDraftBackend, InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.17
Nodes (28): get_gst_input(), get_gst_output(), get_opening_balance_details(), get_os_creditor(), get_os_debtor(), get_tds_payable(), get_tds_return(), GSTInputItem (+20 more)

### Community 58 - "transport/schemas.py"
Cohesion: 0.05
Nodes (51): CompanyVehicleBase, CompanyVehicleCreate, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate, DriverResponse (+43 more)

### Community 59 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (43): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+35 more)

### Community 61 - "session"
Cohesion: 0.14
Nodes (14): import_lrs_from_excel(), _normalize_lr_header(), journal_session(), create_sample_lr_excel(), test_db(), test_lr_import_chronological_ordering_and_job_autocreation(), test_lr_import_continues_from_last_series_count(), test_lr_import_date_and_numeric_exceptions() (+6 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "next"
Cohesion: 0.06
Nodes (33): LoginPage(), PlanOption, PLANS, SignupPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, ShipmentStatusPage() (+25 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "hire-challan/page.tsx"
Cohesion: 0.14
Nodes (13): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+5 more)

### Community 68 - "session"
Cohesion: 0.10
Nodes (17): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), _normalize_header(), _parse_date(), _resolve_or_create_location() (+9 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "tasks.py"
Cohesion: 0.16
Nodes (7): get_daybook(), get_purchase_register(), generate_report_export_job(), json_serial(), process_async_job(), WorkerSettings, test_np_2026_0001_tds_reconciliation()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 73 - "react"
Cohesion: 0.04
Nodes (128): Branch, CompanyBankAccount, INDIAN_BANKS, ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, BillAllocationRecord (+120 more)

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

### Community 83 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 84 - "SeriesMaster"
Cohesion: 0.05
Nodes (43): get_current_user(), _matches_permission(), CompanyVehicle, Consignee, Consigner, Driver, Location, LR (+35 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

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
Cohesion: 0.06
Nodes (56): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, ReceiptAllocationItem (+48 more)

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

### Community 181 - "profile/service.py"
Cohesion: 0.14
Nodes (35): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), get_branches(), get_company_setting() (+27 more)

### Community 182 - "AsyncSession"
Cohesion: 0.12
Nodes (33): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+25 more)

### Community 183 - "pytest"
Cohesion: 0.03
Nodes (64): Entitlement, PlatformAdmin, AIDraft, AIDraftStore, compute_canonical_hash(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number() (+56 more)

### Community 187 - "test_issuing_office_system.py"
Cohesion: 0.22
Nodes (13): get_current_office(), UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+5 more)

### Community 188 - "Any"
Cohesion: 0.22
Nodes (4): update_billing_client(), update_vendor(), BillingClientUpdate, VendorUpdate

### Community 190 - "TestSIMTrackingWallet"
Cohesion: 0.14
Nodes (3): check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 195 - "resolve_freight_tiger_token"
Cohesion: 0.36
Nodes (5): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, get_api_center_setting(), update_api_center_setting()

### Community 196 - "lr-register/page.tsx"
Cohesion: 0.23
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+2 more)

### Community 199 - "hc-register/page.tsx"
Cohesion: 0.24
Nodes (9): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, MONTH_NAMES (+1 more)

### Community 204 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 205 - "GroupCompany"
Cohesion: 0.32
Nodes (5): _assign_billing_clients(), create_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 210 - "Account"
Cohesion: 0.05
Nodes (60): import_and_queue_bank_statement(), parse_date_cell(), parse_decimal_cell(), parse_statement_file(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+52 more)

### Community 211 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1758 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **109 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `Branch`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `transport/service.py`, `Branch`, `log_activity`, `general/router.py`, `bank_statement_service.py`, `chat_with_copilot`, `general/schemas.py`, `StructuredCard`, `home/service.py`, `accounts/service.py`, `misc/service.py`, `typing`, `settings/router.py`, `ai/router.py`, `sqlalchemy_orm`, `auth/service.py`, `settings/service.py`, `control/service.py`, `reports/router.py`, `profile/service.py`, `AsyncSession`, `pytest`, `statements/service.py`, `test_issuing_office_system.py`, `Any`, `session`, `session`, `Account`, `SeriesMaster`, `create_purchase_bill`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 431 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `get_current_company_admin()`) actually correct?**
  _`User` has 431 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Button` be split into smaller, more focused modules?**
  _Cohesion score 0.03563202818046335 - nodes in this community are weakly interconnected._
- **Why does `Tenant` connect `Branch` to `sqlalchemy`, `test_ai_phase3_lr_creation.py`, `AsyncSession`, `transport/service.py`, `Branch`, `log_activity`, `TestFASTagTracking`, `general/router.py`, `chat_with_copilot`, `StructuredCard`, `misc/service.py`, `typing`, `settings/router.py`, `ai/router.py`, `auth/service.py`, `control/service.py`, `tenancy.py`, `main.py`, `reports/router.py`, `profile/service.py`, `AsyncSession`, `pytest`, `transport/schemas.py`, `TestSIMTrackingWallet`, `Account`, `SeriesMaster`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 236 inferred relationships involving `Branch` (e.g. with `get_current_office()` and `get_user_office_context()`) actually correct?**
  _`Branch` has 236 INFERRED edges - model-reasoned connections that need verification._
- **Should `Branch` be split into smaller, more focused modules?**
  _Cohesion score 0.042356336473983534 - nodes in this community are weakly interconnected._
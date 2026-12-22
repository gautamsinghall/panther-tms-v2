# Graph Report - panther-tms-v2  (2026-12-22)

## Corpus Check
- 466 files · ~825,142 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5476 nodes · 23510 edges · 200 communities (109 shown, 91 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 3068 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `aad5eafa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- master-ledger/page.tsx
- transport-invoice/page.tsx
- field_validator
- trip_service.py
- AsyncSession
- fleet/service.py
- fleet/router.py
- cn
- formatCurrency
- ForbiddenException
- transport/service.py
- resolve_office_scope
- tenant_db/models.py
- profile/service.py
- Account
- GstPanClient
- FreightTigerClient
- transport/schemas.py
- auth/router.py
- test_ai_perfect_tms_enhancements.py
- Vendor
- PageHeader
- hire-challan/page.tsx
- general/schemas.py
- ai-entity-print-modal.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- test_ai_real_postgres_redis.py
- test_sim_tracking_wallet.py
- typing
- email_service.py
- AsyncSession
- test_purchase_register_voucher_e2e.py
- AIDraftStore
- excel_import.py
- accounts/service.py
- profile/schemas.py
- accounts/schemas.py
- auth.ts
- balance-sheet/page.tsx
- reports/service.py
- GSPProviderInterface
- test_consignee_consigner_location.py
- intent_router.py
- get_voucher_by_id
- PantherKnowledgeEngine
- settings/router.py
- package.json
- classify_intent_and_entities
- reports/router.py
- settings/roles/page.tsx
- get_group_company_ledger
- ai/router.py
- toast-provider.tsx
- BaseDraftBackend
- normalize_financial_year
- LedgerEntry
- LR
- dependencies
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_live_api.py
- settings/service.py
- Client Component Flow (2)
- test_auth.py
- Client Component Flow (3)
- Any
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- InMemoryDraftBackend
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- einvoicing/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_profile_and_notifications_resilience.py
- test_loading_slip.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- clean_vehicle_number
- Docker Compose.Yml Component Flow (7)
- Any
- Docker Compose.Yml Component Flow (8)
- register_error_handlers
- Multi-Tenant Auth & Permissions (9)
- .__init__
- KnowledgeChunk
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
- apiClient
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
- profile/router.py
- update_email_settings
- json_serial
- test_english_50_cases_intent_and_slots
- seed_tally_chart_of_accounts_for_office
- calculate_monthly_pnl
- create_series_category
- FASTagProviderClient
- trial-balance/page.tsx
- ArrivalReport
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- Tenant
- test_transport_invoice_voucher_e2e.py
- list_vendors
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 674 edges
2. `Branch` - 661 edges
3. `Tenant` - 255 edges
4. `apiClient()` - 234 edges
5. `PageHeader()` - 219 edges
6. `react` - 198 edges
7. `resolve_office_scope()` - 196 edges
8. `Button` - 185 edges
9. `AppException` - 173 edges
10. `lucide-react` - 168 edges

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

## Communities (200 total, 91 thin omitted)

### Community 0 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 1 - "transport-invoice/page.tsx"
Cohesion: 0.20
Nodes (8): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord

### Community 3 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (55): derive_financial_year(), DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip (+47 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (111): ResourceNotFoundException, generate_job_import_template(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response() (+103 more)

### Community 6 - "fleet/service.py"
Cohesion: 0.11
Nodes (32): create_tyre(), update_service(), update_tyre(), RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate (+24 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.08
Nodes (59): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), _csv_response(), delete_document() (+51 more)

### Community 8 - "cn"
Cohesion: 0.05
Nodes (68): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+60 more)

### Community 9 - "formatCurrency"
Cohesion: 0.03
Nodes (118): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+110 more)

### Community 10 - "ForbiddenException"
Cohesion: 0.11
Nodes (30): get_current_company_admin(), get_current_office(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), EntitlementLockedException (+22 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (65): AppException, add_sim_trip_comment(), _allocate_otc_number(), cancel_own_truck_challan(), check_and_deduct_sim_credit(), close_lr_workflow(), close_own_truck_challan(), close_sim_trip() (+57 more)

### Community 12 - "resolve_office_scope"
Cohesion: 0.04
Nodes (75): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+67 more)

### Community 13 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (56): initialize_tenant_schema_and_admin(), seed_indian_accounting_chart_of_accounts(), Account, AdminSetting, CompanySetting, CompanyVehicle, Driver, EmailSetting (+48 more)

### Community 14 - "profile/service.py"
Cohesion: 0.13
Nodes (36): sanitize_ft_base_url(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+28 more)

### Community 15 - "Account"
Cohesion: 0.06
Nodes (42): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+34 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "FreightTigerClient"
Cohesion: 0.10
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "transport/schemas.py"
Cohesion: 0.06
Nodes (61): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+53 more)

### Community 19 - "auth/router.py"
Cohesion: 0.14
Nodes (22): get_current_user(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+14 more)

### Community 20 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.10
Nodes (9): rewrite_followup_query(), test_bilingual_glossary_enrichment(), test_frontend_pages_knowledge_chunks(), test_lr_nine_statuses_in_knowledge(), test_missing_enums_knowledge_chunks(), test_output_guards_expanded_document_ids(), test_page_registry_all_modules_and_dynamic_fallback(), test_synonym_map_multilingual_expansion() (+1 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (31): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+23 more)

### Community 22 - "PageHeader"
Cohesion: 0.04
Nodes (79): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, MasterLedgerPage() (+71 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (37): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsignerUpdate, GroupCompanyCreate, GroupCompanyLedgerResponse (+29 more)

### Community 25 - "ai-entity-print-modal.tsx"
Cohesion: 0.03
Nodes (116): FastagTrackingPage(), FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage (+108 more)

### Community 26 - "general/service.py"
Cohesion: 0.09
Nodes (54): create_billing_client(), create_consignee(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+46 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (48): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate (+40 more)

### Community 29 - "home/service.py"
Cohesion: 0.06
Nodes (48): build_user_navigation(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version() (+40 more)

### Community 30 - "test_ai_real_postgres_redis.py"
Cohesion: 0.04
Nodes (46): AIDraft, compute_canonical_hash(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft(), build_job_preview_card() (+38 more)

### Community 31 - "test_sim_tracking_wallet.py"
Cohesion: 0.11
Nodes (5): resolve_freight_tiger_token(), check_sim_wallet_balance(), SIMTripRecord, SimWalletTransaction, TestSIMTrackingWallet

### Community 32 - "typing"
Cohesion: 0.02
Nodes (92): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+84 more)

### Community 34 - "AsyncSession"
Cohesion: 0.11
Nodes (28): check_series(), create_role(), create_series_master(), create_user(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient() (+20 more)

### Community 35 - "test_purchase_register_voucher_e2e.py"
Cohesion: 0.14
Nodes (19): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor() (+11 more)

### Community 36 - "AIDraftStore"
Cohesion: 0.15
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 37 - "excel_import.py"
Cohesion: 0.13
Nodes (18): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+10 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (50): CompanyBankAccountCreate, CompanyBankAccountResponse, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment() (+42 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.15
Nodes (35): ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate (+27 more)

### Community 40 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (41): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest, CompanyBankAccountBase (+33 more)

### Community 41 - "auth.ts"
Cohesion: 0.02
Nodes (150): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchData, CompanySettingData, HireChallanOption (+142 more)

### Community 42 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 43 - "reports/service.py"
Cohesion: 0.06
Nodes (67): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+59 more)

### Community 45 - "test_consignee_consigner_location.py"
Cohesion: 0.24
Nodes (10): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate, ConsignerBase, ConsignerCreate, ConsignerResponse, db_session() (+2 more)

### Community 46 - "intent_router.py"
Cohesion: 0.13
Nodes (6): clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult

### Community 47 - "get_voucher_by_id"
Cohesion: 0.08
Nodes (37): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+29 more)

### Community 49 - "settings/router.py"
Cohesion: 0.13
Nodes (36): get_permissions_schema(), get_permissions_schema_endpoint(), map_user_to_list_item(), test_email_gateway(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse (+28 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "classify_intent_and_entities"
Cohesion: 0.17
Nodes (9): classify_intent_and_entities(), get_job_guide_response(), test_get_job_guide_response(), test_is_user_permitted_with_detached_or_mock_objects(), test_job_creation_routed_to_how_to_guide(), test_lr_creation_routed_to_how_to_guide(), test_typed_tools_get_how_to_job(), test_intent_router_new_intents_english_hindi() (+1 more)

### Community 52 - "reports/router.py"
Cohesion: 0.25
Nodes (15): download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss() (+7 more)

### Community 53 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 54 - "get_group_company_ledger"
Cohesion: 0.32
Nodes (5): _assign_billing_clients(), create_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 55 - "ai/router.py"
Cohesion: 0.02
Nodes (121): get_user_assigned_office_ids(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), build_system_prompt() (+113 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 58 - "normalize_financial_year"
Cohesion: 0.21
Nodes (5): fy_date_bounds(), normalize_financial_year(), get_company_vehicle_accounting_summary(), get_trip_profitability_report(), post_company_vehicle_accounting_entry()

### Community 59 - "LedgerEntry"
Cohesion: 0.07
Nodes (38): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_contra_voucher(), create_journal_voucher(), generate_voucher_number(), get_account_by_code(), post_draft_journal_voucher() (+30 more)

### Community 61 - "LR"
Cohesion: 0.03
Nodes (78): generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location(), _build_job_response() (+70 more)

### Community 62 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 63 - "ChatMessage"
Cohesion: 0.06
Nodes (42): validate_indian_gstin(), validate_indian_pincode(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup() (+34 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.05
Nodes (108): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+100 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.09
Nodes (30): create_staff_recipient(), update_staff_recipient(), create_new_role(), create_new_user(), create_series_master(), create_staff_recipient(), delete_existing_role(), delete_series_category() (+22 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "test_auth.py"
Cohesion: 0.38
Nodes (9): get_password_hash(), verify_password(), update_user(), UserUpdate, update_existing_user(), test_demo_admin_auto_reactivation_on_login(), test_non_demo_user_inactive_raises_error(), test_password_hashing() (+1 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.20
Nodes (5): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient, test_rc_connection()

### Community 72 - "Any"
Cohesion: 0.14
Nodes (12): auto_sync_all_in_transit_fastag(), _build_search_variants(), check_and_deduct_fastag_credit(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name(), get_consignment_360() (+4 more)

### Community 73 - "react"
Cohesion: 0.03
Nodes (180): VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, EInvoiceRecord, TaxpayerDetails, EmployeeRecord (+172 more)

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

### Community 78 - "query_activity_logs"
Cohesion: 0.14
Nodes (12): build_readable_details(), get_activity_stats(), query_activity_logs(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility(), test_log_activity_sanitizes_zero_and_invalid_offices() (+4 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 83 - "einvoicing/router.py"
Cohesion: 0.25
Nodes (7): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), get_tenant_db()

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.20
Nodes (5): FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 88 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "clean_vehicle_number"
Cohesion: 0.10
Nodes (13): clean_vehicle_number(), extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db(), list_fastag_trips() (+5 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "register_error_handlers"
Cohesion: 0.36
Nodes (6): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler()

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - ".__init__"
Cohesion: 0.18
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 100 - "KnowledgeChunk"
Cohesion: 0.29
Nodes (4): _dynamic_navigation_chunks(), KnowledgeChunk, sanitize_chunk_text(), _tms_knowledge_chunks()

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

### Community 143 - "apiClient"
Cohesion: 0.07
Nodes (82): GeneralInvoicePage(), ProformaInvoicePage(), IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, EInvoiceResponse, GenerateIRNPage() (+74 more)

### Community 182 - "profile/router.py"
Cohesion: 0.10
Nodes (40): resolve_office_scope(), change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup() (+32 more)

### Community 183 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 188 - "create_series_category"
Cohesion: 1.00
Nodes (3): create_series_category(), SeriesCategoryCreate, create_series_category()

### Community 190 - "FASTagProviderClient"
Cohesion: 0.10
Nodes (11): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+3 more)

### Community 191 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 201 - "ArrivalReport"
Cohesion: 0.18
Nodes (11): ArrivalReportCreate, create_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report(), ArrivalReport (+3 more)

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.12
Nodes (24): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+16 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.12
Nodes (31): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+23 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "Tenant"
Cohesion: 0.02
Nodes (122): Entitlement, Plan, PlatformAdmin, Tenant, QuotaExceededException, CategoryOverviewStat, MasterLedgerOverviewResponse, handle_conversational_job_booking() (+114 more)

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.18
Nodes (13): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_receipt_against_invoice(), create_transport_invoice_from_lr(), get_invoice_register(), VoucherType, test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts() (+5 more)

### Community 230 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 231 - "User"
Cohesion: 0.12
Nodes (54): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+46 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1819 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **91 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `User` to `AsyncSession`, `fleet/service.py`, `fleet/router.py`, `ForbiddenException`, `transport/service.py`, `resolve_office_scope`, `tenant_db/models.py`, `profile/service.py`, `Account`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `home/service.py`, `test_ai_real_postgres_redis.py`, `typing`, `AsyncSession`, `test_purchase_register_voucher_e2e.py`, `excel_import.py`, `accounts/service.py`, `profile/schemas.py`, `reports/service.py`, `test_consignee_consigner_location.py`, `get_voucher_by_id`, `settings/router.py`, `reports/router.py`, `profile/router.py`, `ai/router.py`, `update_email_settings`, `calculate_monthly_pnl`, `LedgerEntry`, `LR`, `ChatMessage`, `misc/service.py`, `settings/service.py`, `test_auth.py`, `transport_reports/service.py`, `Tenant`, `query_activity_logs`, `einvoicing/router.py`, `test_profile_and_notifications_resilience.py`, `test_loading_slip.py`, `test_transport_invoice_voucher_e2e.py`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 607 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 607 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `master-ledger/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `User` connect `AsyncSession` to `fleet/service.py`, `fleet/router.py`, `ForbiddenException`, `resolve_office_scope`, `tenant_db/models.py`, `profile/service.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `home/service.py`, `test_ai_real_postgres_redis.py`, `typing`, `AsyncSession`, `accounts/service.py`, `profile/schemas.py`, `get_voucher_by_id`, `settings/router.py`, `reports/router.py`, `profile/router.py`, `ai/router.py`, `update_email_settings`, `LedgerEntry`, `create_series_category`, `LR`, `ChatMessage`, `misc/service.py`, `settings/service.py`, `test_auth.py`, `transport_reports/service.py`, `Tenant`, `query_activity_logs`, `einvoicing/router.py`, `User`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 570 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 570 INFERRED edges - model-reasoned connections that need verification._
- **Should `field_validator` be split into smaller, more focused modules?**
  _Cohesion score 0.10574712643678161 - nodes in this community are weakly interconnected._
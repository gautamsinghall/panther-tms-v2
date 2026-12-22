# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 466 files · ~828,286 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5517 nodes · 23512 edges · 194 communities (107 shown, 87 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2068 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b9bd69f5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- master-ledger/page.tsx
- transport-invoice/page.tsx
- LR
- field_validator
- trip_service.py
- AsyncSession
- tools.py
- fleet/router.py
- cn
- formatCurrency
- ForbiddenException
- transport/service.py
- accounts/router.py
- tenant_db/models.py
- profile/service.py
- accounts/schemas.py
- GstPanClient
- FreightTigerClient
- transport/schemas.py
- auth/router.py
- test_ai_copilot.py
- Vendor
- PageHeader
- hire-challan/page.tsx
- general/schemas.py
- formatCurrency
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- session
- Job
- control/service.py
- email_service.py
- AsyncSession
- job_draft_service.py
- AIDraftStore
- excel_import.py
- accounts/service.py
- profile/schemas.py
- uuid
- auth.ts
- statements/service.py
- reports/service.py
- test_performance_optimizations.py
- lr-register/page.tsx
- classify_intent_and_entities
- get_voucher_by_id
- PantherKnowledgeEngine
- settings/router.py
- package.json
- test_issuing_office_system.py
- reports/router.py
- ai/schemas.py
- generate_report_export_job
- ai/router.py
- StaffEmailRecipient
- BaseDraftBackend
- normalize_financial_year
- LedgerEntry
- test_phase6_exit_criteria.py
- excel_import.py
- normal-purchase/page.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_live_api.py
- settings/service.py
- Client Component Flow (2)
- log_user_activity
- Client Component Flow (3)
- general-purchase/page.tsx
- react
- hc-register/page.tsx
- parse_statement_file
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- InMemoryDraftBackend
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- typing
- get_os_creditor
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_profile_and_notifications_resilience.py
- get_api_center_setting
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- CacheControlMiddleware
- Docker Compose.Yml Component Flow (7)
- discard_active_lr_draft
- Docker Compose.Yml Component Flow (8)
- test_np_2026_0001_tds_reconciliation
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
- AIDraft
- post
- TenantBase
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- Tenant
- test_transport_invoice_voucher_e2e.py
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 669 edges
2. `Branch` - 334 edges
3. `Tenant` - 253 edges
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
- `test_generate_tenant_id()` --calls--> `generate_tenant_id()`  [EXTRACTED]
  backend/tests/test_tenancy.py → backend/app/core/tenancy.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (194 total, 87 thin omitted)

### Community 0 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 1 - "transport-invoice/page.tsx"
Cohesion: 0.20
Nodes (8): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord

### Community 2 - "LR"
Cohesion: 0.04
Nodes (53): _deserialize_auth_user(), _deser_role(), CompanyVehicle, Consignee, Consigner, Driver, Location, LR (+45 more)

### Community 3 - "field_validator"
Cohesion: 0.10
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 4 - "trip_service.py"
Cohesion: 0.08
Nodes (58): derive_financial_year(), DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip (+50 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (113): resolve_office_scope(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+105 more)

### Community 6 - "tools.py"
Cohesion: 0.06
Nodes (50): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+42 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.11
Nodes (54): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+46 more)

### Community 8 - "cn"
Cohesion: 0.04
Nodes (76): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+68 more)

### Community 9 - "formatCurrency"
Cohesion: 0.02
Nodes (118): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+110 more)

### Community 10 - "ForbiddenException"
Cohesion: 0.08
Nodes (34): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), _check_permission(), ForbiddenException, get_bank_statement_import(), get_billing_client_ledger_detail() (+26 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (80): AppException, add_sim_trip_comment(), _allocate_otc_number(), _build_search_variants(), _calculate_loading_slip_total(), cancel_own_truck_challan(), check_and_deduct_sim_credit(), close_lr_workflow() (+72 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.06
Nodes (58): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+50 more)

### Community 13 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (52): import_and_queue_bank_statement(), ParsedStatementRow, resolve_line_matching(), ensure_fastag_ledger_hierarchy(), verify_and_heal_chart_of_accounts(), seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), Account (+44 more)

### Community 14 - "profile/service.py"
Cohesion: 0.13
Nodes (33): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+25 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.04
Nodes (79): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail() (+71 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "FreightTigerClient"
Cohesion: 0.06
Nodes (12): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_sim_wallet_balance(), SIMTripRecord (+4 more)

### Community 18 - "transport/schemas.py"
Cohesion: 0.05
Nodes (72): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse (+64 more)

### Community 19 - "auth/router.py"
Cohesion: 0.11
Nodes (29): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+21 more)

### Community 20 - "test_ai_copilot.py"
Cohesion: 0.04
Nodes (42): build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), get_greeting_response() (+34 more)

### Community 21 - "Vendor"
Cohesion: 0.05
Nodes (43): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), map_party_and_reprocess(), normalize_text() (+35 more)

### Community 22 - "PageHeader"
Cohesion: 0.04
Nodes (127): FastagLedgerPage(), MasterLedgerPage(), AccountsOverviewPage(), VoucherRecord, ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem (+119 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (47): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+39 more)

### Community 25 - "formatCurrency"
Cohesion: 0.03
Nodes (69): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend() (+61 more)

### Community 26 - "general/service.py"
Cohesion: 0.07
Nodes (61): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+53 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.05
Nodes (78): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+70 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (32): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+24 more)

### Community 30 - "session"
Cohesion: 0.09
Nodes (14): validate_and_update_hc_draft(), test_concurrent_confirmation_lock_and_replay(), test_cross_tenant_and_cross_user_isolation(), test_fail_closed_when_idempotency_table_missing(), test_hire_challan_formula_equivalence(), test_migration_idempotent_and_rollback(), test_safe_archival_rollback_preserves_records(), test_real_postgres_cross_tenant_isolation() (+6 more)

### Community 31 - "Job"
Cohesion: 0.07
Nodes (41): compute_canonical_hash(), _build_job_response(), DriverCreate, HireChallanCreate, JobCreate, JobUpdate, LRCreate, OwnTruckChallanCreate (+33 more)

### Community 32 - "control/service.py"
Cohesion: 0.09
Nodes (32): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+24 more)

### Community 33 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 34 - "AsyncSession"
Cohesion: 0.16
Nodes (16): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), get_permissions_schema_endpoint(), import_default_series_template() (+8 more)

### Community 35 - "job_draft_service.py"
Cohesion: 0.08
Nodes (17): build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), _call_groq(), call_llm() (+9 more)

### Community 36 - "AIDraftStore"
Cohesion: 0.15
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 37 - "excel_import.py"
Cohesion: 0.11
Nodes (23): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+15 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (47): get_journal_adjustment_types_endpoint(), CompanyBankAccountResponse, VoucherCreate, calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+39 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.08
Nodes (36): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, CompanySettingResponse, CompanySettingUpdate (+28 more)

### Community 40 - "uuid"
Cohesion: 0.06
Nodes (14): test_accounts_double_entry_reconciliation_and_void(), test_real_postgres_migration_idempotent_and_archival_rollback(), test_real_postgres_unique_constraint_enforcement(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters() (+6 more)

### Community 41 - "auth.ts"
Cohesion: 0.02
Nodes (151): LoginPage(), PlanOption, PLANS, SignupPage(), EInvoiceRecord, IRNListPage(), DashboardLayout(), WorkspaceCanvas() (+143 more)

### Community 42 - "statements/service.py"
Cohesion: 0.16
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 43 - "reports/service.py"
Cohesion: 0.10
Nodes (41): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+33 more)

### Community 44 - "test_performance_optimizations.py"
Cohesion: 0.12
Nodes (14): get_current_office(), get_current_user(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set() (+6 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 46 - "classify_intent_and_entities"
Cohesion: 0.07
Nodes (19): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+11 more)

### Community 47 - "get_voucher_by_id"
Cohesion: 0.09
Nodes (34): update_credit_debit_note_endpoint(), CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice() (+26 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.15
Nodes (32): create_role(), create_user(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption (+24 more)

### Community 50 - "package.json"
Cohesion: 0.06
Nodes (42): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, framer-motion@^13.4.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10 (+34 more)

### Community 51 - "test_issuing_office_system.py"
Cohesion: 0.27
Nodes (13): UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+5 more)

### Community 52 - "reports/router.py"
Cohesion: 0.35
Nodes (14): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+6 more)

### Community 53 - "ai/schemas.py"
Cohesion: 0.17
Nodes (11): _build_hc_idempotent_response(), _build_job_idempotent_response(), _build_lr_idempotent_response(), get_active_lr_draft(), get_context_suggestions(), AIStatusResponse, ChatResponse, ContextSuggestionResponse (+3 more)

### Community 54 - "generate_report_export_job"
Cohesion: 0.16
Nodes (8): trigger_report_export(), ExportJobCreate, ExportJobResponse, generate_report_export_job(), get_redis_client(), json_serial(), process_async_job(), WorkerSettings

### Community 55 - "ai/router.py"
Cohesion: 0.02
Nodes (75): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), is_instructional_job_inquiry() (+67 more)

### Community 56 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 58 - "normalize_financial_year"
Cohesion: 0.13
Nodes (8): fy_date_bounds(), normalize_financial_year(), get_company_vehicle_accounting_summary(), get_driver_ledger_report(), get_trip_profitability_report(), post_company_vehicle_accounting_entry(), _sum_expense_buckets(), _sum_expense_buckets_6()

### Community 59 - "LedgerEntry"
Cohesion: 0.06
Nodes (40): preview_journal_voucher_endpoint(), reverse_journal_voucher_endpoint(), ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, JournalVoucherReverseRequest, VoidVoucherRequest, calculate_account_balance() (+32 more)

### Community 60 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 61 - "excel_import.py"
Cohesion: 0.07
Nodes (29): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+21 more)

### Community 62 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 63 - "ChatMessage"
Cohesion: 0.07
Nodes (44): build_how_to_lr_response(), chat_with_copilot(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), get_lr_explanation_markdown(), ChatMessage, ChatRequest, test_active_draft_destination_slot_filling() (+36 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.05
Nodes (111): ensure_record_office_access(), resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+103 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.16
Nodes (17): create_new_user(), delete_existing_role(), delete_series_category(), delete_series_master(), get_activity_filters_service(), get_activity_logs(), get_activity_stats_service(), get_admin_settings() (+9 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "log_user_activity"
Cohesion: 0.19
Nodes (14): delete_role(), delete_series_category(), delete_series_master(), update_admin_settings(), update_series_category(), update_series_master(), update_user(), SeriesCategoryUpdate (+6 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "general-purchase/page.tsx"
Cohesion: 0.17
Nodes (9): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+1 more)

### Community 73 - "react"
Cohesion: 0.03
Nodes (120): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, BillingClientItem (+112 more)

### Community 74 - "hc-register/page.tsx"
Cohesion: 0.21
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, MONTH_NAMES (+2 more)

### Community 75 - "parse_statement_file"
Cohesion: 0.24
Nodes (3): parse_date_cell(), parse_decimal_cell(), parse_statement_file()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.17
Nodes (12): build_readable_details(), get_activity_filters(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility() (+4 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.09
Nodes (27): metadata, RootLayout(), viewport, buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute() (+19 more)

### Community 83 - "typing"
Cohesion: 0.07
Nodes (20): require_permission(), seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), get_tenant_id_from_request() (+12 more)

### Community 84 - "get_os_creditor"
Cohesion: 0.47
Nodes (7): get_gst_input(), get_gst_output(), get_opening_balance_details(), get_os_creditor(), get_os_debtor(), get_tds_payable(), get_tds_return()

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "get_api_center_setting"
Cohesion: 0.33
Nodes (9): sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection(), update_api_center_setting() (+1 more)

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

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.07
Nodes (19): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+11 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.08
Nodes (20): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns() (+12 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "apiClient"
Cohesion: 0.06
Nodes (112): GeneralInvoicePage(), ProformaInvoicePage(), BranchItem, IssuingOfficesPage(), EmployeeImprestPage(), defaultInitialValues, EmployeeMasterPage(), EmployeeRecord (+104 more)

### Community 182 - "profile/router.py"
Cohesion: 0.13
Nodes (32): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+24 more)

### Community 183 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 188 - "post"
Cohesion: 0.32
Nodes (7): create_series_category(), create_series_master(), set_default_series(), SeriesCategoryCreate, SeriesMasterCreate, create_series_category(), create_series_master()

### Community 190 - "TenantBase"
Cohesion: 0.05
Nodes (22): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), get_fastag_trip_details() (+14 more)

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.15
Nodes (23): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+15 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "Tenant"
Cohesion: 0.04
Nodes (82): Entitlement, Plan, PlatformAdmin, Tenant, QuotaExceededException, handle_conversational_lr_booking(), clear_chat_session(), confirm_hire_challan_draft() (+74 more)

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.17
Nodes (13): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_receipt_against_invoice(), create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), update_transport_invoice(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts() (+5 more)

### Community 231 - "User"
Cohesion: 0.12
Nodes (51): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+43 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1837 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **87 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `LR`, `tools.py`, `fleet/router.py`, `ForbiddenException`, `accounts/router.py`, `tenant_db/models.py`, `profile/service.py`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `home/service.py`, `session`, `Job`, `control/service.py`, `email_service.py`, `AsyncSession`, `job_draft_service.py`, `accounts/service.py`, `test_performance_optimizations.py`, `get_voucher_by_id`, `settings/router.py`, `test_issuing_office_system.py`, `reports/router.py`, `ai/schemas.py`, `profile/router.py`, `ai/router.py`, `generate_report_export_job`, `StaffEmailRecipient`, `update_email_settings`, `LedgerEntry`, `post`, `excel_import.py`, `TenantBase`, `ChatMessage`, `misc/service.py`, `settings/service.py`, `log_user_activity`, `transport_reports/service.py`, `Tenant`, `query_activity_logs`, `typing`, `get_os_creditor`, `discard_active_lr_draft`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Are the 256 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 256 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `master-ledger/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Tenant` to `LR`, `AsyncSession`, `tools.py`, `fleet/router.py`, `transport/service.py`, `accounts/router.py`, `tenant_db/models.py`, `profile/service.py`, `accounts/schemas.py`, `auth/router.py`, `test_ai_copilot.py`, `general/schemas.py`, `home/service.py`, `session`, `Job`, `control/service.py`, `email_service.py`, `AsyncSession`, `job_draft_service.py`, `excel_import.py`, `accounts/service.py`, `profile/schemas.py`, `reports/service.py`, `test_performance_optimizations.py`, `get_voucher_by_id`, `settings/router.py`, `test_issuing_office_system.py`, `reports/router.py`, `ai/schemas.py`, `profile/router.py`, `ai/router.py`, `StaffEmailRecipient`, `update_email_settings`, `LedgerEntry`, `post`, `excel_import.py`, `TenantBase`, `ChatMessage`, `misc/service.py`, `settings/service.py`, `log_user_activity`, `transport_reports/service.py`, `query_activity_logs`, `typing`, `test_profile_and_notifications_resilience.py`, `test_transport_invoice_voucher_e2e.py`, `discard_active_lr_draft`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 241 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 241 INFERRED edges - model-reasoned connections that need verification._
- **Should `LR` be split into smaller, more focused modules?**
  _Cohesion score 0.03809937708242793 - nodes in this community are weakly interconnected._
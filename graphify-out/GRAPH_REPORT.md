# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 468 files · ~838,894 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5593 nodes · 24036 edges · 228 communities (116 shown, 112 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2200 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `810821f3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Branch
- Voucher
- tenant_db/models.py
- reports/service.py
- trip_service.py
- AsyncSession
- tools.py
- fleet/router.py
- cn
- payment-voucher/page.tsx
- uuid
- transport/service.py
- accounts/router.py
- resolve_office_scope
- profile/service.py
- accounts/schemas.py
- GstPanClient
- AIDraftStore
- transport/schemas.py
- auth/router.py
- test_ai_copilot.py
- Vendor
- PageHeader
- hire-challan/page.tsx
- general/schemas.py
- daybook/page.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- RedisDraftBackend
- control/service.py
- email_service.py
- AsyncSession
- config.py
- test_ai_copilot.py
- series_service.py
- accounts/service.py
- profile/schemas.py
- lr_draft_service.py
- apiClient
- Any
- TestFASTagTracking
- typing
- lr-register/page.tsx
- create_general_invoice
- test_purchase_register_voucher_e2e.py
- PantherKnowledgeEngine
- settings/router.py
- package.json
- LedgerEntry
- FreightTigerClient
- test_ai_real_postgres_redis.py
- ai/router.py
- TestSIMTrackingWallet
- misc/schemas.py
- fleet/service.py
- signup/page.tsx
- BillingClient
- normal-purchase/page.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- ensure_record_office_access
- test_live_api.py
- settings/service.py
- Client Component Flow (2)
- log_user_activity
- Client Component Flow (3)
- general-purchase/page.tsx
- react
- hc-register/page.tsx
- statements/schemas.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- opening_balance_service.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- typing
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- update_consignee
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- Docker Compose.Yml Component Flow (8)
- dependencies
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
- BaseDraftBackend
- test_contra_voucher_e2e.py
- reports/router.py
- misc/service.py
- GroupCompany
- post
- test_credit_debit_note_e2e.py
- test_clean_hq_provisioning_and_no_null_rows
- theme-context.tsx
- clean_vehicle_number
- trial-balance/page.tsx
- credit-debit-notes/page.tsx
- lr-status-drawer.tsx
- toast-provider.tsx
- InMemoryDraftBackend
- discard_active_lr_draft
- scripts
- tailwindcss
- sanitize_chat_history_for_external_llm
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- handle_conversational_hc_booking
- json_serial
- test_transport_invoice_voucher_e2e.py
- test_vendor_full_lifecycle
- seed_tally_chart_of_accounts_for_office
- calculate_monthly_pnl
- process_async_job
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 683 edges
2. `Branch` - 345 edges
3. `Tenant` - 253 edges
4. `apiClient()` - 234 edges
5. `PageHeader()` - 219 edges
6. `resolve_office_scope()` - 203 edges
7. `react` - 198 edges
8. `Button` - 187 edges
9. `AppException` - 172 edges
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
- `loadData()` --calls--> `apiClient()`  [EXTRACTED]
  frontend/app/(dashboard)/company/details/page.tsx → frontend/lib/api-client.ts

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (228 total, 112 thin omitted)

### Community 0 - "Branch"
Cohesion: 0.05
Nodes (76): Plan, PlatformAdmin, Tenant, QuotaExceededException, handle_conversational_lr_booking(), confirm_lr_draft(), ConfirmLRDraftRequest, execute_lr_tool() (+68 more)

### Community 1 - "Voucher"
Cohesion: 0.06
Nodes (65): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+57 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (64): _deserialize_auth_user(), _deser_role(), Entitlement, get_all_company_vehicles(), get_all_lrs(), get_all_market_vehicles(), BillingClient, CompanyVehicle (+56 more)

### Community 3 - "reports/service.py"
Cohesion: 0.10
Nodes (42): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+34 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (57): AppException, derive_financial_year(), DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse (+49 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (112): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+104 more)

### Community 6 - "tools.py"
Cohesion: 0.05
Nodes (43): build_add_vehicle_driver_response(), clear_chat_session(), get_active_lr_draft(), stream_chat_with_copilot(), upload_and_extract_document(), NavigationSuggestion, StructuredCard, execute_accounting_tool() (+35 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.11
Nodes (54): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+46 more)

### Community 8 - "cn"
Cohesion: 0.04
Nodes (85): BranchOption, CompanyDetailsPage(), loadData(), CompanySettingData, ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+77 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.06
Nodes (27): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+19 more)

### Community 10 - "uuid"
Cohesion: 0.05
Nodes (15): health_check(), root(), test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters() (+7 more)

### Community 11 - "transport/service.py"
Cohesion: 0.02
Nodes (118): ArrivalReportCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total(), cancel_own_truck_challan(), check_and_deduct_fastag_credit() (+110 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (81): check_entitlement_limit(), is_admin_user(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+73 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.08
Nodes (47): resolve_office_scope(), cached_tenant_call(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+39 more)

### Community 14 - "profile/service.py"
Cohesion: 0.12
Nodes (37): sanitize_ft_base_url(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_api_center_setting() (+29 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (40): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest, CategoryOverviewStat (+32 more)

### Community 16 - "GstPanClient"
Cohesion: 0.18
Nodes (6): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "AIDraftStore"
Cohesion: 0.15
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 18 - "transport/schemas.py"
Cohesion: 0.03
Nodes (86): ArrivalReportBase, ArrivalReportResponse, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult (+78 more)

### Community 19 - "auth/router.py"
Cohesion: 0.11
Nodes (27): build_user_navigation(), get_me(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+19 more)

### Community 20 - "test_ai_copilot.py"
Cohesion: 0.06
Nodes (21): classify_intent_and_entities(), rewrite_followup_query(), get_job_guide_response(), getHowTo(), test_english_50_cases_intent_and_slots(), test_hindi_hinglish_16_cases(), test_unseen_20_paraphrases(), test_get_job_guide_response() (+13 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (29): answer_line_question(), bulk_confirm_ready_lines(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess(), normalize_text() (+21 more)

### Community 22 - "PageHeader"
Cohesion: 0.03
Nodes (147): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), MasterLedgerPage() (+139 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (41): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+33 more)

### Community 25 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 26 - "general/service.py"
Cohesion: 0.10
Nodes (47): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), delete_billing_client() (+39 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (50): CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+42 more)

### Community 29 - "home/service.py"
Cohesion: 0.13
Nodes (32): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+24 more)

### Community 32 - "control/service.py"
Cohesion: 0.08
Nodes (38): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+30 more)

### Community 34 - "AsyncSession"
Cohesion: 0.16
Nodes (16): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), get_permissions_schema_endpoint(), import_default_series_template() (+8 more)

### Community 35 - "config.py"
Cohesion: 0.12
Nodes (7): json_serial(), WorkerSettings, test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 36 - "test_ai_copilot.py"
Cohesion: 0.05
Nodes (37): build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response() (+29 more)

### Community 37 - "series_service.py"
Cohesion: 0.13
Nodes (21): SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc() (+13 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (53): CompanyBankAccountCreate, CompanyBankAccountResponse, ContraAccountItem, EligibleInvoiceItem, OpenBillItem, OpenInvoiceItem, VoucherCreate, calculate_bank_account_balance() (+45 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.11
Nodes (45): change_user_password(), create_new_branch(), test_dl(), test_ewb(), test_gst(), test_pan(), test_rc(), test_wheelseye() (+37 more)

### Community 40 - "lr_draft_service.py"
Cohesion: 0.04
Nodes (40): build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), clean_party_name(), extract_booking_entities_via_llm() (+32 more)

### Community 41 - "apiClient"
Cohesion: 0.02
Nodes (179): UserAccountPage(), UserProfileData, loadPurchaseRegister(), loadSettings(), SeriesMasterPage(), UsersPage(), Consignment360Content(), Consignment360Data (+171 more)

### Community 43 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (6): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagWalletTransactionItem, TestFASTagTracking

### Community 44 - "typing"
Cohesion: 0.15
Nodes (13): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+5 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 46 - "create_general_invoice"
Cohesion: 0.17
Nodes (18): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), create_receipt_voucher(), test_exempt_general_invoice(), test_general_invoice_reporting_and_gst_statements() (+10 more)

### Community 47 - "test_purchase_register_voucher_e2e.py"
Cohesion: 0.13
Nodes (20): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_two_bills_exact_and_split(), test_driver_advance_is_current_asset_not_immediate_expense() (+12 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.12
Nodes (37): create_role(), create_user(), map_user_to_list_item(), test_email_gateway(), update_email_settings(), update_role(), ActivityFiltersResponse, ActivityOfficeOption (+29 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "LedgerEntry"
Cohesion: 0.12
Nodes (27): JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), get_account_by_code(), post_draft_journal_voucher(), preview_journal_voucher(), update_journal_voucher() (+19 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.12
Nodes (3): detect_telecom_operator(), FreightTigerClient, TestSIMTrackingFreightTiger

### Community 53 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (62): BTHPaymentCreate, AIDraft, compute_canonical_hash(), normalize_vehicle_number(), validate_and_update_hc_draft(), confirm_hire_challan_draft(), confirm_job_draft(), ConfirmHireChallanDraftRequest (+54 more)

### Community 55 - "ai/router.py"
Cohesion: 0.03
Nodes (54): get_user_assigned_office_ids(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots() (+46 more)

### Community 56 - "TestSIMTrackingWallet"
Cohesion: 0.14
Nodes (5): resolve_freight_tiger_token(), SimWalletResponse, get_sim_wallet_info(), SimWalletTransaction, TestSIMTrackingWallet

### Community 57 - "misc/schemas.py"
Cohesion: 0.12
Nodes (29): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+21 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.07
Nodes (37): fy_date_bounds(), normalize_financial_year(), CompanyVehicleAccountingCreate, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate (+29 more)

### Community 60 - "signup/page.tsx"
Cohesion: 0.18
Nodes (15): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+7 more)

### Community 61 - "BillingClient"
Cohesion: 0.05
Nodes (40): list_consignees(), list_consigners(), _load_accs(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header() (+32 more)

### Community 62 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 63 - "ChatMessage"
Cohesion: 0.06
Nodes (47): anonymize_system_context(), build_human_handoff_response(), chat_with_copilot(), filter_nav_suggestions(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), get_lr_guide_response() (+39 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "ensure_record_office_access"
Cohesion: 0.13
Nodes (48): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+40 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.09
Nodes (27): create_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_series_master() (+19 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "log_user_activity"
Cohesion: 0.20
Nodes (13): delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient(), update_admin_settings(), update_series_category(), update_series_master(), update_user() (+5 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "general-purchase/page.tsx"
Cohesion: 0.04
Nodes (74): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+66 more)

### Community 73 - "react"
Cohesion: 0.03
Nodes (123): Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption (+115 more)

### Community 74 - "hc-register/page.tsx"
Cohesion: 0.21
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, MONTH_NAMES (+2 more)

### Community 75 - "statements/schemas.py"
Cohesion: 0.11
Nodes (33): import_opening_balances(), CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem (+25 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.07
Nodes (32): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), _matches_permission(), require_permission(), _check_permission(), _serialize_auth_user() (+24 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "opening_balance_service.py"
Cohesion: 0.18
Nodes (18): bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_fy_opening_snapshot(), get_opening_balance_details(), get_or_create_fy_config() (+10 more)

### Community 83 - "typing"
Cohesion: 0.09
Nodes (16): login(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code() (+8 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "update_consignee"
Cohesion: 0.27
Nodes (8): ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync(), test_consigner_location_sync()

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

### Community 97 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.11
Nodes (12): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+4 more)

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
Cohesion: 0.05
Nodes (142): ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationItem (+134 more)

### Community 182 - "test_contra_voucher_e2e.py"
Cohesion: 0.14
Nodes (12): confirm_and_post_line(), ContraVoucherCreate, create_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer() (+4 more)

### Community 183 - "reports/router.py"
Cohesion: 0.25
Nodes (17): download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss() (+9 more)

### Community 186 - "misc/service.py"
Cohesion: 0.08
Nodes (40): activate_employee_imprest(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+32 more)

### Community 187 - "GroupCompany"
Cohesion: 0.28
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 188 - "post"
Cohesion: 0.32
Nodes (7): create_series_category(), create_series_master(), set_default_series(), SeriesCategoryCreate, SeriesMasterCreate, create_series_category(), create_series_master()

### Community 189 - "test_credit_debit_note_e2e.py"
Cohesion: 0.21
Nodes (10): CreditDebitNoteCreate, create_credit_debit_note(), test_commercial_note_without_gst_adjustment(), test_credit_note_over_adjustment_prevention(), test_get_eligible_invoices_for_note(), test_purchase_credit_note_records_additional_supplier_charge(), test_purchase_debit_note_reverses_itc_and_reduces_vendor_payable(), test_sales_credit_note_reduces_customer_invoice_balance() (+2 more)

### Community 190 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.19
Nodes (7): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db(), test_parth_ai_security_company_rbac_and_injection()

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 192 - "clean_vehicle_number"
Cohesion: 0.20
Nodes (6): clean_vehicle_number(), fetch_all_wheelseye_vehicles(), get_company_vehicles_set(), get_trip_details_from_db(), reverse_geocode_point(), track_gps_single_vehicle()

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 194 - "credit-debit-notes/page.tsx"
Cohesion: 0.22
Nodes (7): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord

### Community 195 - "lr-status-drawer.tsx"
Cohesion: 0.25
Nodes (6): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 196 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 201 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.24
Nodes (4): sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.17
Nodes (22): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+14 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "handle_conversational_hc_booking"
Cohesion: 0.25
Nodes (3): build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text()

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.15
Nodes (17): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoidVoucherRequest, create_receipt_against_invoice(), create_transport_invoice_from_lr(), get_voucher_by_id(), _prepare_transport_invoice_payload(), reverse_journal_voucher() (+9 more)

### Community 217 - "test_vendor_full_lifecycle"
Cohesion: 0.33
Nodes (5): create_vendor(), delete_vendor(), update_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 231 - "User"
Cohesion: 0.12
Nodes (51): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+43 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1867 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **112 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `Branch`, `Voucher`, `tenant_db/models.py`, `tools.py`, `fleet/router.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `profile/service.py`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `home/service.py`, `control/service.py`, `AsyncSession`, `test_ai_copilot.py`, `accounts/service.py`, `profile/schemas.py`, `lr_draft_service.py`, `typing`, `settings/router.py`, `LedgerEntry`, `test_ai_real_postgres_redis.py`, `test_contra_voucher_e2e.py`, `ai/router.py`, `reports/router.py`, `post`, `BillingClient`, `test_clean_hq_provisioning_and_no_null_rows`, `ChatMessage`, `ensure_record_office_access`, `settings/service.py`, `discard_active_lr_draft`, `log_user_activity`, `statements/schemas.py`, `transport_reports/service.py`, `handle_conversational_hc_booking`, `query_activity_logs`, `opening_balance_service.py`, `test_transport_invoice_voucher_e2e.py`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Are the 270 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 270 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Branch` be split into smaller, more focused modules?**
  _Cohesion score 0.04589562024652505 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `Voucher`, `tenant_db/models.py`, `reports/service.py`, `AsyncSession`, `tools.py`, `fleet/router.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `profile/service.py`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `home/service.py`, `control/service.py`, `AsyncSession`, `test_ai_copilot.py`, `series_service.py`, `accounts/service.py`, `profile/schemas.py`, `lr_draft_service.py`, `typing`, `create_general_invoice`, `test_purchase_register_voucher_e2e.py`, `settings/router.py`, `LedgerEntry`, `test_ai_real_postgres_redis.py`, `test_contra_voucher_e2e.py`, `ai/router.py`, `reports/router.py`, `misc/service.py`, `post`, `BillingClient`, `test_credit_debit_note_e2e.py`, `ChatMessage`, `test_clean_hq_provisioning_and_no_null_rows`, `ensure_record_office_access`, `settings/service.py`, `discard_active_lr_draft`, `log_user_activity`, `transport_reports/service.py`, `handle_conversational_hc_booking`, `query_activity_logs`, `test_transport_invoice_voucher_e2e.py`, `calculate_monthly_pnl`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Are the 249 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 249 INFERRED edges - model-reasoned connections that need verification._
- **Should `Voucher` be split into smaller, more focused modules?**
  _Cohesion score 0.05758027367565371 - nodes in this community are weakly interconnected._
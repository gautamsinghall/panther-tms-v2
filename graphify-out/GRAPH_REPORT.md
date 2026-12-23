# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 469 files · ~840,155 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5606 nodes · 24058 edges · 238 communities (116 shown, 122 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2068 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9f32d304`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_phase3_lr_creation.py
- ensure_record_office_access
- Branch
- reports/service.py
- trip_service.py
- AsyncSession
- tools.py
- fleet/router.py
- cn
- .name
- typing
- transport/service.py
- accounts/router.py
- resolve_office_scope
- get_company_setting
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/schemas.py
- auth/router.py
- test_ai_perfect_tms_enhancements.py
- Vendor
- PageHeader
- hire-challan/page.tsx
- general/schemas.py
- daybook/page.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- BaseDraftBackend
- control/service.py
- email_service.py
- AsyncSession
- Tenant
- knowledge.py
- series_service.py
- accounts/service.py
- profile/schemas.py
- payment-voucher/page.tsx
- apiClient
- ForbiddenException
- TestFASTagTracking
- signup/page.tsx
- lr-register/page.tsx
- Job
- test_payment_voucher_e2e.py
- PantherKnowledgeEngine
- settings/router.py
- package.json
- GSPProviderInterface
- FreightTigerClient
- normal-purchase/page.tsx
- create_staff_recipient
- ai/router.py
- resolve_freight_tiger_token
- test_ai_real_postgres_redis.py
- fleet/service.py
- credit-debit-notes/page.tsx
- lr-status-drawer.tsx
- register_error_handlers
- LedgerEntry
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_live_api.py
- settings/service.py
- Client Component Flow (2)
- Client Component Flow (3)
- general-purchase/page.tsx
- react
- hc-register/page.tsx
- Account
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- normalize_financial_year
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- create_user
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
- create_role
- TripExpense
- RedisDraftBackend
- theme-context.tsx
- list_activity_logs
- trial-balance/page.tsx
- session
- update_series_category
- toast-provider.tsx
- resolve_office_scope
- scripts
- tailwindcss
- ArrivalReport
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- get_permissions_schema
- get_voucher_by_id
- get_consignee
- track_gps_single_vehicle
- list_unassigned_billing_clients
- GroupCompany
- test_purchase_register_voucher_e2e.py
- User
- _guard_ai_security_policy
- AIDraftStore
- InMemoryDraftBackend
- output_guards.py
- sanitize_chat_history_for_external_llm
- Any
- Any

## God Nodes (most connected - your core abstractions)
1. `User` - 677 edges
2. `Branch` - 322 edges
3. `Tenant` - 250 edges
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
- `initialize_tenant_schema_and_admin()` --indirect_call--> `session()`  [INFERRED]
  backend/app/control/service.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (238 total, 122 thin omitted)

### Community 0 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.03
Nodes (56): AIDraft, validate_and_update_job_draft(), clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry() (+48 more)

### Community 1 - "ensure_record_office_access"
Cohesion: 0.16
Nodes (39): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+31 more)

### Community 2 - "Branch"
Cohesion: 0.04
Nodes (89): _deserialize_auth_user(), _deser_role(), resolve_or_create_job_location(), seed_indian_accounting_chart_of_accounts(), get_all_hire_challans(), AdminSetting, BillingClient, Branch (+81 more)

### Community 3 - "reports/service.py"
Cohesion: 0.08
Nodes (47): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+39 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (50): DriverSettlementPreviewResponse, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripAdvanceSettle, TripAdvanceUpdate, TripContextByHCResponse, TripContextFastagTrip (+42 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (113): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response(), _build_otc_response_from_diag() (+105 more)

### Community 6 - "tools.py"
Cohesion: 0.06
Nodes (47): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), stream_chat_with_copilot(), event_generator(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+39 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.14
Nodes (55): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+47 more)

### Community 8 - "cn"
Cohesion: 0.04
Nodes (85): BranchOption, CompanyDetailsPage(), loadData(), CompanySettingData, ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+77 more)

### Community 10 - "typing"
Cohesion: 0.02
Nodes (71): get_current_office(), get_current_user(), _serialize_auth_user(), get_user_navigation(), login(), seed_plans_and_entitlements(), bump_tenant_cache_version(), cache_delete() (+63 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (75): add_sim_trip_comment(), _allocate_otc_number(), _build_search_variants(), _calculate_loading_slip_total(), cancel_own_truck_challan(), check_and_deduct_sim_credit(), close_lr_workflow(), close_own_truck_challan() (+67 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (79): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+71 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.15
Nodes (29): change_user_password(), create_new_branch(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+21 more)

### Community 14 - "get_company_setting"
Cohesion: 0.12
Nodes (35): get_gst_pan_client(), seed_tally_chart_of_accounts_for_office(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+27 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.05
Nodes (82): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+74 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.10
Nodes (7): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/schemas.py"
Cohesion: 0.06
Nodes (66): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+58 more)

### Community 19 - "auth/router.py"
Cohesion: 0.11
Nodes (26): build_user_navigation(), get_me(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+18 more)

### Community 20 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (27): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, rewrite_followup_query() (+19 more)

### Community 21 - "Vendor"
Cohesion: 0.08
Nodes (25): answer_line_question(), bulk_confirm_ready_lines(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess(), normalize_text() (+17 more)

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
Cohesion: 0.09
Nodes (53): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vendor() (+45 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (51): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate (+43 more)

### Community 29 - "home/service.py"
Cohesion: 0.11
Nodes (34): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+26 more)

### Community 32 - "control/service.py"
Cohesion: 0.09
Nodes (33): PlatformAdmin, WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete() (+25 more)

### Community 34 - "AsyncSession"
Cohesion: 0.19
Nodes (17): create_series_master(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient(), get_activity_filters(), get_activity_stats(), get_email_settings() (+9 more)

### Community 35 - "Tenant"
Cohesion: 0.04
Nodes (67): Plan, Tenant, build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_party(), get_authorized_navigation_catalog(), call_llm() (+59 more)

### Community 36 - "knowledge.py"
Cohesion: 0.09
Nodes (18): build_system_prompt(), detect_language(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), detect_language_with_history() (+10 more)

### Community 37 - "series_service.py"
Cohesion: 0.08
Nodes (31): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+23 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.04
Nodes (71): CompanyBankAccountResponse, ContraAccountItem, EligibleInvoiceItem, OpenBillItem, OpenInvoiceItem, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate (+63 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.10
Nodes (33): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, CompanySettingResponse (+25 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.06
Nodes (27): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+19 more)

### Community 41 - "apiClient"
Cohesion: 0.02
Nodes (179): UserAccountPage(), UserProfileData, loadPurchaseRegister(), loadSettings(), SeriesMasterPage(), UsersPage(), Consignment360Content(), Consignment360Data (+171 more)

### Community 42 - "ForbiddenException"
Cohesion: 0.23
Nodes (19): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), EntitlementLockedException, ForbiddenException (+11 more)

### Community 43 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (17): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+9 more)

### Community 44 - "signup/page.tsx"
Cohesion: 0.18
Nodes (15): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+7 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 46 - "Job"
Cohesion: 0.09
Nodes (31): _build_job_response(), LRCreate, create_lr(), get_all_jobs(), get_all_lrs(), update_lr(), Job, UserOfficeAssignment (+23 more)

### Community 47 - "test_payment_voucher_e2e.py"
Cohesion: 0.13
Nodes (16): confirm_and_post_line(), PaymentAllocationItem, PaymentVoucherCreate, create_payment_voucher(), test_icici_todays_import_and_rules(), test_overpayment_on_bill(), test_part_payment_vendor_bill(), test_skipped_entries_report() (+8 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.15
Nodes (32): list_roles(), test_email_gateway(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+24 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (12): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_sim_wallet_balance(), create_sim_trip(), SIMTripRecord (+4 more)

### Community 53 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 54 - "create_staff_recipient"
Cohesion: 0.24
Nodes (8): create_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), _format_recipient_response(), update_staff_recipient(), StaffEmailRecipient

### Community 55 - "ai/router.py"
Cohesion: 0.05
Nodes (45): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), parse_hc_entities_from_text(), is_instructional_job_inquiry(), is_job_booking_intent() (+37 more)

### Community 56 - "resolve_freight_tiger_token"
Cohesion: 0.23
Nodes (9): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection(), update_api_center_setting() (+1 more)

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.06
Nodes (33): Entitlement, QuotaExceededException, normalize_vehicle_number(), validate_and_update_hc_draft(), confirm_hire_challan_draft(), ConfirmHireChallanDraftRequest, HireChallanCreate, JobCreate (+25 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.12
Nodes (28): RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate, create_document(), create_service() (+20 more)

### Community 59 - "credit-debit-notes/page.tsx"
Cohesion: 0.22
Nodes (7): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord

### Community 60 - "lr-status-drawer.tsx"
Cohesion: 0.25
Nodes (6): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 61 - "register_error_handlers"
Cohesion: 0.36
Nodes (6): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler()

### Community 62 - "LedgerEntry"
Cohesion: 0.09
Nodes (33): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_contra_voucher(), create_journal_voucher(), get_account_by_code(), LedgerEntry, test_bank_to_bank_transfer_with_charges() (+25 more)

### Community 63 - "ChatMessage"
Cohesion: 0.07
Nodes (43): build_how_to_lr_response(), chat_with_copilot(), get_blocked_delete_message(), get_lr_explanation_markdown(), get_lr_guide_response(), ChatMessage, ChatRequest, anyio_backend() (+35 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (71): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+63 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.09
Nodes (24): create_series_category(), SeriesCategoryCreate, create_series_category(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), get_activity_filters_service(), get_activity_logs() (+16 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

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

### Community 75 - "Account"
Cohesion: 0.08
Nodes (61): derive_financial_year(), list_billing_client_ledgers(), list_company_bank_account_ledgers(), list_duties_and_taxes_ledgers(), get_bank_reconciliation(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category() (+53 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.21
Nodes (12): query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility(), test_log_activity_sanitizes_zero_and_invalid_offices(), test_log_activity_with_complex_json_and_model_preservation() (+4 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "normalize_financial_year"
Cohesion: 0.18
Nodes (12): fy_date_bounds(), normalize_financial_year(), CompanyVehicleAccountingSummary, DriverSettlementResponse, Config, get_company_vehicle_accounting_summary(), _driver_settlement_load_options(), get_driver_settlement() (+4 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "create_user"
Cohesion: 0.38
Nodes (7): create_user(), map_user_to_list_item(), update_user(), UserCreate, UserUpdate, create_new_user(), update_existing_user()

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
Cohesion: 0.17
Nodes (7): AppException, DuplicateResourceException, InternalServerException, RateLimitException, ResourceNotFoundException, ValidationException, resolve_office()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.13
Nodes (18): get_gsp_provider(), cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), CancelIRNRequest (+10 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "apiClient"
Cohesion: 0.05
Nodes (142): ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationItem (+134 more)

### Community 185 - "create_role"
Cohesion: 1.00
Nodes (3): create_role(), RoleCreate, create_new_role()

### Community 186 - "TripExpense"
Cohesion: 0.38
Nodes (3): _sum_expense_buckets(), _sum_expense_buckets_6(), TripExpense

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 194 - "session"
Cohesion: 0.06
Nodes (33): generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+25 more)

### Community 195 - "update_series_category"
Cohesion: 1.00
Nodes (3): update_series_category(), SeriesCategoryUpdate, update_series_category()

### Community 196 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 198 - "resolve_office_scope"
Cohesion: 0.11
Nodes (37): resolve_office_scope(), cached_tenant_call(), update_api_center(), update_branch_details(), update_company(), update_email(), update_fastag_cooldown(), download_export_file() (+29 more)

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 201 - "ArrivalReport"
Cohesion: 0.18
Nodes (12): ArrivalReportCreate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report() (+4 more)

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (30): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+22 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 216 - "get_voucher_by_id"
Cohesion: 0.16
Nodes (20): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), create_receipt_voucher(), test_exempt_general_invoice(), test_general_invoice_reporting_and_gst_statements() (+12 more)

### Community 221 - "get_consignee"
Cohesion: 0.27
Nodes (8): ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync(), test_consigner_location_sync()

### Community 222 - "track_gps_single_vehicle"
Cohesion: 0.18
Nodes (6): fetch_all_wheelseye_vehicles(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db(), reverse_geocode_point(), track_gps_single_vehicle()

### Community 226 - "GroupCompany"
Cohesion: 0.28
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 228 - "test_purchase_register_voucher_e2e.py"
Cohesion: 0.11
Nodes (24): CreditDebitNoteCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_credit_debit_note(), create_purchase_bill(), test_commercial_note_without_gst_adjustment() (+16 more)

### Community 231 - "User"
Cohesion: 0.10
Nodes (59): health_check(), root(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+51 more)

### Community 234 - "_guard_ai_security_policy"
Cohesion: 0.17
Nodes (6): _check_restricted_module_before_rag(), clear_chat_session(), get_ai_tenant_db(), _guard_ai_security_policy(), log_blocked_rbac_attempt(), upload_and_extract_document()

### Community 235 - "AIDraftStore"
Cohesion: 0.15
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 240 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 241 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.11
Nodes (9): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), anyio_backend() (+1 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1878 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **122 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `fleet/router.py` to `test_ai_phase3_lr_creation.py`, `ensure_record_office_access`, `Branch`, `reports/service.py`, `AsyncSession`, `tools.py`, `typing`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `home/service.py`, `control/service.py`, `AsyncSession`, `Tenant`, `knowledge.py`, `series_service.py`, `accounts/service.py`, `ForbiddenException`, `Job`, `test_payment_voucher_e2e.py`, `settings/router.py`, `create_staff_recipient`, `ai/router.py`, `test_ai_real_postgres_redis.py`, `create_role`, `LedgerEntry`, `ChatMessage`, `list_activity_logs`, `session`, `update_series_category`, `settings/service.py`, `resolve_office_scope`, `Account`, `transport_reports/service.py`, `query_activity_logs`, `create_user`, `test_purchase_register_voucher_e2e.py`, `User`, `einvoicing/service.py`, `_guard_ai_security_policy`, `sanitize_chat_history_for_external_llm`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Are the 225 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 225 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_phase3_lr_creation.py` be split into smaller, more focused modules?**
  _Cohesion score 0.030649970184853905 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `test_ai_phase3_lr_creation.py`, `ensure_record_office_access`, `reports/service.py`, `AsyncSession`, `tools.py`, `fleet/router.py`, `typing`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `accounts/schemas.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `home/service.py`, `control/service.py`, `Tenant`, `knowledge.py`, `series_service.py`, `accounts/service.py`, `profile/schemas.py`, `ForbiddenException`, `Job`, `test_payment_voucher_e2e.py`, `settings/router.py`, `ai/router.py`, `test_ai_real_postgres_redis.py`, `LedgerEntry`, `ChatMessage`, `session`, `settings/service.py`, `resolve_office_scope`, `transport_reports/service.py`, `query_activity_logs`, `get_voucher_by_id`, `test_purchase_register_voucher_e2e.py`, `User`, `einvoicing/service.py`, `_guard_ai_security_policy`, `sanitize_chat_history_for_external_llm`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 222 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 222 INFERRED edges - model-reasoned connections that need verification._
- **Should `Branch` be split into smaller, more focused modules?**
  _Cohesion score 0.03577353047241255 - nodes in this community are weakly interconnected._
# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 468 files · ~839,304 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5587 nodes · 24062 edges · 217 communities (121 shown, 96 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2267 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4a997d07`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Tenant
- master_ledger_service.py
- Consigner
- field_validator
- trip_service.py
- AsyncSession
- tools.py
- fleet/router.py
- cn
- payment-voucher/page.tsx
- test_purchase_register_voucher_e2e.py
- transport/service.py
- accounts/router.py
- Account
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
- daybook/page.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- test_ai_real_postgres_redis.py
- Job
- control/service.py
- email_service.py
- AsyncSession
- typing
- AIDraftStore
- pytest
- accounts/service.py
- profile/schemas.py
- uuid
- apiClient
- statements/service.py
- reports/service.py
- dependencies.py
- lr-register/page.tsx
- test_gps_tracking.py
- get_voucher_by_id
- PantherKnowledgeEngine
- settings/router.py
- package.json
- VoucherType
- resolve_office_scope
- test_ai_phase4_job_and_challan.py
- tenant_db/models.py
- ai/router.py
- StaffEmailRecipient
- BaseDraftBackend
- fleet/service.py
- test_journal_voucher_e2e.py
- signup/page.tsx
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
- opening_balance_service.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- InMemoryDraftBackend
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- tenancy.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- sanitize_chat_history_for_external_llm
- TestSIMTrackingWallet
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- TaxCategory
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
- RedisDraftBackend
- profile/router.py
- update_email_settings
- AIDraft
- CompanySetting
- test_concurrent_confirmation_lock_and_replay
- get_gst_counter_info
- create_series_master
- TestFASTagTracking
- theme-context.tsx
- _load_user
- trial-balance/page.tsx
- credit-debit-notes/page.tsx
- lr-status-drawer.tsx
- toast-provider.tsx
- get_active_lr_draft
- DriverSettlementResponse
- scripts
- tailwindcss
- get_permissions_schema
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- test_ai_phase3_lr_creation.py
- test_transport_invoice_voucher_e2e.py
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 683 edges
2. `Branch` - 350 edges
3. `Tenant` - 253 edges
4. `apiClient()` - 234 edges
5. `PageHeader()` - 219 edges
6. `resolve_office_scope()` - 203 edges
7. `react` - 198 edges
8. `Button` - 187 edges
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
- `normalize_tenant_locations_background()` --indirect_call--> `session()`  [INFERRED]
  backend/app/main.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (217 total, 96 thin omitted)

### Community 0 - "Tenant"
Cohesion: 0.05
Nodes (62): Entitlement, Plan, PlatformAdmin, Tenant, WebhookEvent, get_authorized_navigation_catalog(), call_llm(), classify_operational_intent() (+54 more)

### Community 1 - "master_ledger_service.py"
Cohesion: 0.09
Nodes (32): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail() (+24 more)

### Community 2 - "Consigner"
Cohesion: 0.07
Nodes (31): _deserialize_auth_user(), _deser_role(), validate_and_update_job_draft(), CompanyVehicle, Consignee, Consigner, Location, MarketVehicle (+23 more)

### Community 3 - "field_validator"
Cohesion: 0.09
Nodes (9): ArrivalReportBase, ArrivalReportResponse, LoadingSlipBase, LoadingSlipResponse, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRResponse (+1 more)

### Community 4 - "trip_service.py"
Cohesion: 0.13
Nodes (43): TripAdvanceResponse, Config, TripContextFastagTrip, TripContextLROption, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements() (+35 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (109): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response(), _build_otc_response_from_diag() (+101 more)

### Community 6 - "tools.py"
Cohesion: 0.06
Nodes (49): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), discard_active_lr_draft(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+41 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.14
Nodes (55): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+47 more)

### Community 8 - "cn"
Cohesion: 0.04
Nodes (85): BranchOption, CompanyDetailsPage(), loadData(), CompanySettingData, ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+77 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.06
Nodes (27): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+19 more)

### Community 10 - "test_purchase_register_voucher_e2e.py"
Cohesion: 0.12
Nodes (21): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), BillAllocation, VoucherItem (+13 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (92): AppException, ArrivalReportCreate, LoadingSlipCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total() (+84 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (80): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+72 more)

### Community 13 - "Account"
Cohesion: 0.07
Nodes (30): initialize_tenant_schema_and_admin(), seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), Account, Driver, GroupInPrimary, PrimaryGroup, SubgroupInGroup (+22 more)

### Community 14 - "profile/service.py"
Cohesion: 0.16
Nodes (31): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_gst_pan_client(), ApiCenterSettingResponse, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch() (+23 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (46): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+38 more)

### Community 16 - "GstPanClient"
Cohesion: 0.14
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "transport/schemas.py"
Cohesion: 0.07
Nodes (50): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse (+42 more)

### Community 19 - "auth/router.py"
Cohesion: 0.14
Nodes (24): get_me(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse, TokenResponse, UserAuthSummary (+16 more)

### Community 20 - "test_ai_copilot.py"
Cohesion: 0.04
Nodes (30): build_system_prompt(), detect_language(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), detect_language_with_history() (+22 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (30): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+22 more)

### Community 22 - "PageHeader"
Cohesion: 0.03
Nodes (148): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), MasterLedgerPage() (+140 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (46): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+38 more)

### Community 25 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 26 - "general/service.py"
Cohesion: 0.07
Nodes (64): ensure_unified_creditor_vendors(), _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+56 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (52): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput, LinkedAdvanceSummaryItem (+44 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "test_ai_real_postgres_redis.py"
Cohesion: 0.11
Nodes (11): anyio_backend(), assert_strict_isolation_guards(), get_pg_url(), test_real_postgres_cross_tenant_isolation(), test_real_postgres_hire_challan_financial_precision(), test_real_postgres_job_creation(), test_real_postgres_lr_creation_and_series_numbering(), test_real_postgres_migration_idempotent_and_archival_rollback() (+3 more)

### Community 31 - "Job"
Cohesion: 0.08
Nodes (37): _build_job_response(), CompanyVehicleCreate, DriverCreate, HireChallanCreate, JobCreate, LRCreate, OwnTruckChallanCreate, create_company_vehicle() (+29 more)

### Community 32 - "control/service.py"
Cohesion: 0.10
Nodes (30): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+22 more)

### Community 34 - "AsyncSession"
Cohesion: 0.18
Nodes (15): check_series(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), import_default_series_template(), initialize_standard_series(), list_activity_logs() (+7 more)

### Community 35 - "typing"
Cohesion: 0.06
Nodes (20): compute_canonical_hash(), normalize_val(), _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+12 more)

### Community 36 - "AIDraftStore"
Cohesion: 0.14
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 37 - "pytest"
Cohesion: 0.07
Nodes (29): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+21 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (52): get_or_create_party_account(), CompanyBankAccountResponse, VoucherCreate, calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+44 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.11
Nodes (34): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest (+26 more)

### Community 40 - "uuid"
Cohesion: 0.05
Nodes (17): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud() (+9 more)

### Community 41 - "apiClient"
Cohesion: 0.02
Nodes (178): UserAccountPage(), UserProfileData, loadPurchaseRegister(), loadSettings(), SeriesMasterPage(), UsersPage(), Consignment360Content(), Consignment360Data (+170 more)

### Community 42 - "statements/service.py"
Cohesion: 0.15
Nodes (31): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+23 more)

### Community 43 - "reports/service.py"
Cohesion: 0.09
Nodes (45): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+37 more)

### Community 44 - "dependencies.py"
Cohesion: 0.06
Nodes (49): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission() (+41 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 46 - "test_gps_tracking.py"
Cohesion: 0.06
Nodes (24): clean_vehicle_number(), haversine_distance_km(), resolve_location_coordinates(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSHistoryResponse, GPSTrackResponse (+16 more)

### Community 47 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (32): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice() (+24 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.15
Nodes (31): create_role(), create_user(), map_user_to_list_item(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+23 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "VoucherType"
Cohesion: 0.11
Nodes (21): ContraVoucherCreate, create_contra_voucher(), get_account_by_code(), update_contra_voucher(), VoucherType, e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal() (+13 more)

### Community 52 - "resolve_office_scope"
Cohesion: 0.11
Nodes (38): resolve_office_scope(), cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook() (+30 more)

### Community 53 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.05
Nodes (36): QuotaExceededException, build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), validate_and_update_hc_draft(), build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text() (+28 more)

### Community 54 - "tenant_db/models.py"
Cohesion: 0.09
Nodes (21): AdminSetting, EmailSetting, FastagCooldown, FastagExpense, FastagExpenseLine, FastagTripRecord, GroupNature, HireChallanStatus (+13 more)

### Community 55 - "ai/router.py"
Cohesion: 0.03
Nodes (53): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number() (+45 more)

### Community 56 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.09
Nodes (31): CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, create_document() (+23 more)

### Community 59 - "test_journal_voucher_e2e.py"
Cohesion: 0.12
Nodes (18): JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), get_journal_adjustment_types_list(), preview_journal_voucher(), journal_session(), test_accrued_income_accounting() (+10 more)

### Community 60 - "signup/page.tsx"
Cohesion: 0.18
Nodes (15): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+7 more)

### Community 61 - "excel_import.py"
Cohesion: 0.06
Nodes (33): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+25 more)

### Community 62 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 63 - "ChatMessage"
Cohesion: 0.05
Nodes (51): chat_with_copilot(), handle_record_prefill_intent(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup() (+43 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.05
Nodes (110): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+102 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.13
Nodes (22): create_series_category(), test_email_gateway(), EmailTestRequest, SeriesCategoryCreate, create_series_category(), delete_existing_role(), delete_series_category(), delete_series_master() (+14 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "log_user_activity"
Cohesion: 0.18
Nodes (15): delete_role(), delete_series_category(), delete_series_master(), update_admin_settings(), update_role(), update_series_category(), update_series_master(), update_user() (+7 more)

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

### Community 75 - "opening_balance_service.py"
Cohesion: 0.13
Nodes (27): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config() (+19 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.11
Nodes (15): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+7 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 83 - "tenancy.py"
Cohesion: 0.11
Nodes (15): seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), get_tenant_id_from_request(), invalidate_tenant_cache() (+7 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.12
Nodes (8): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 88 - "TestSIMTrackingWallet"
Cohesion: 0.14
Nodes (4): check_sim_wallet_balance(), SIMTripRecord, SimWalletTransaction, TestSIMTrackingWallet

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

### Community 95 - "TaxCategory"
Cohesion: 0.12
Nodes (7): TaxCategory, e2e_session(), e2e_session(), hier_session(), e2e_session(), e2e_session(), test_session()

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

### Community 182 - "profile/router.py"
Cohesion: 0.14
Nodes (30): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+22 more)

### Community 183 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 185 - "CompanySetting"
Cohesion: 0.21
Nodes (5): update_company(), CompanySettingUpdate, EmailSettingUpdate, update_company_setting(), CompanySetting

### Community 186 - "test_concurrent_confirmation_lock_and_replay"
Cohesion: 0.15
Nodes (6): test_concurrent_confirmation_lock_and_replay(), test_cross_tenant_and_cross_user_isolation(), test_fail_closed_when_idempotency_table_missing(), test_hire_challan_formula_equivalence(), test_migration_idempotent_and_rollback(), test_safe_archival_rollback_preserves_records()

### Community 187 - "get_gst_counter_info"
Cohesion: 0.26
Nodes (7): TaxApiCounterResponse, TaxApiTransactionItem, get_dl_counter_info(), get_gst_counter_info(), get_pan_counter_info(), get_rc_counter_info(), TaxApiTransaction

### Community 188 - "create_series_master"
Cohesion: 1.00
Nodes (3): create_series_master(), SeriesMasterCreate, create_series_master()

### Community 190 - "TestFASTagTracking"
Cohesion: 0.10
Nodes (14): FASTagProviderClient, parse_reader_read_time(), FastagCooldownUpdate, FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), FastagConfigResponse, FastagTrackingMetrics (+6 more)

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 192 - "_load_user"
Cohesion: 0.20
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), override_get_admin(), override_get_db(), test_parth_ai_security_company_rbac_and_injection()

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

### Community 197 - "get_active_lr_draft"
Cohesion: 0.29
Nodes (3): get_active_lr_draft(), get_ai_status(), get_context_suggestions()

### Community 198 - "DriverSettlementResponse"
Cohesion: 0.48
Nodes (7): DriverSettlementResponse, Config, _driver_settlement_load_options(), get_driver_settlement(), list_driver_settlements(), _serialize_driver_settlement(), void_driver_settlement()

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (21): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+13 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.11
Nodes (35): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+27 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.04
Nodes (48): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+40 more)

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.19
Nodes (12): TransportInvoiceCreate, VoidVoucherRequest, create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), void_voucher(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm() (+4 more)

### Community 231 - "User"
Cohesion: 0.13
Nodes (50): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+42 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1857 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **96 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `fleet/router.py` to `Tenant`, `Consigner`, `AsyncSession`, `tools.py`, `accounts/router.py`, `Account`, `profile/service.py`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `test_ai_real_postgres_redis.py`, `Job`, `control/service.py`, `AsyncSession`, `pytest`, `accounts/service.py`, `dependencies.py`, `settings/router.py`, `resolve_office_scope`, `test_ai_phase4_job_and_challan.py`, `tenant_db/models.py`, `ai/router.py`, `profile/router.py`, `CompanySetting`, `StaffEmailRecipient`, `test_journal_voucher_e2e.py`, `create_series_master`, `update_email_settings`, `test_concurrent_confirmation_lock_and_replay`, `ChatMessage`, `excel_import.py`, `_load_user`, `misc/service.py`, `settings/service.py`, `get_active_lr_draft`, `log_user_activity`, `get_permissions_schema`, `opening_balance_service.py`, `transport_reports/service.py`, `test_ai_phase3_lr_creation.py`, `query_activity_logs`, `sanitize_chat_history_for_external_llm`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 275 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 275 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Tenant` be split into smaller, more focused modules?**
  _Cohesion score 0.054464703132304816 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `tools.py` to `Tenant`, `master_ledger_service.py`, `Consigner`, `AsyncSession`, `fleet/router.py`, `test_purchase_register_voucher_e2e.py`, `transport/service.py`, `accounts/router.py`, `Account`, `profile/service.py`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `test_ai_real_postgres_redis.py`, `Job`, `control/service.py`, `AsyncSession`, `pytest`, `accounts/service.py`, `profile/schemas.py`, `reports/service.py`, `dependencies.py`, `get_voucher_by_id`, `settings/router.py`, `VoucherType`, `resolve_office_scope`, `test_ai_phase4_job_and_challan.py`, `tenant_db/models.py`, `ai/router.py`, `profile/router.py`, `CompanySetting`, `StaffEmailRecipient`, `update_email_settings`, `create_series_master`, `excel_import.py`, `test_journal_voucher_e2e.py`, `ChatMessage`, `_load_user`, `TestFASTagTracking`, `misc/service.py`, `settings/service.py`, `get_active_lr_draft`, `log_user_activity`, `opening_balance_service.py`, `transport_reports/service.py`, `test_ai_phase3_lr_creation.py`, `query_activity_logs`, `test_transport_invoice_voucher_e2e.py`, `TaxCategory`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 256 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 256 INFERRED edges - model-reasoned connections that need verification._
- **Should `master_ledger_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0853302162478083 - nodes in this community are weakly interconnected._
# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 468 files · ~839,698 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5598 nodes · 24044 edges · 231 communities (122 shown, 109 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2101 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d74726d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- handle_conversational_lr_booking
- TripExpense
- Branch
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
- get_company_setting
- accounts/schemas.py
- GstPanClient
- field_validator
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
- Any
- control/service.py
- email_service.py
- AsyncSession
- User
- test_ai_copilot.py
- series_service.py
- accounts/service.py
- profile/schemas.py
- get_balance_sheet
- apiClient
- ForbiddenException
- TestFASTagTracking
- typing
- lr-register/page.tsx
- Job
- test_payment_voucher_e2e.py
- PantherKnowledgeEngine
- settings/router.py
- package.json
- misc/service.py
- FreightTigerClient
- handle_conversational_job_booking
- main.py
- ai/router.py
- TestSIMTrackingWallet
- test_ai_real_postgres_redis.py
- fleet/service.py
- tenancy.py
- signup/page.tsx
- BillingClient
- normal-purchase/page.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_live_api.py
- settings/service.py
- Client Component Flow (2)
- update_existing_user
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
- httpx
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- sync_sim_trip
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
- AIDraft
- tenant_db/models.py
- RedisDraftBackend
- theme-context.tsx
- Any
- trial-balance/page.tsx
- credit-debit-notes/page.tsx
- lr-status-drawer.tsx
- toast-provider.tsx
- reports/router.py
- scripts
- tailwindcss
- ArrivalReport
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- test_phase6_exit_criteria.py
- test_loading_slip.py
- get_voucher_by_id
- get_consignee
- clean_vehicle_number
- process_async_job
- track_fastag_vehicle
- GroupCompany
- test_vendor_full_lifecycle
- test_vehicle_owner_and_hire_challan_auto_vendor_provisioning
- discard_active_lr_draft
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 675 edges
2. `Branch` - 323 edges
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
- `test_series_allocation_and_manual_enforcement()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_series_master_all_vouchers.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (231 total, 109 thin omitted)

### Community 0 - "handle_conversational_lr_booking"
Cohesion: 0.05
Nodes (33): handle_conversational_lr_booking(), validate_and_update_draft(), validate_eway_bill_number(), confirm_lr_draft(), ConfirmLRDraftRequest, AIOperationIdempotency, test_atomic_database_idempotency_record_created(), test_concurrent_confirmation_distributed_lock() (+25 more)

### Community 1 - "TripExpense"
Cohesion: 0.10
Nodes (23): _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary(), get_staff_imprest_ledger_detail() (+15 more)

### Community 2 - "Branch"
Cohesion: 0.03
Nodes (97): _deserialize_auth_user(), _deser_role(), Entitlement, PlatformAdmin, WebhookEvent, initialize_tenant_schema_and_admin(), compute_canonical_hash(), validate_and_update_job_draft() (+89 more)

### Community 3 - "reports/service.py"
Cohesion: 0.12
Nodes (34): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+26 more)

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (56): fy_date_bounds(), DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config (+48 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (106): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+98 more)

### Community 6 - "tools.py"
Cohesion: 0.05
Nodes (52): build_add_vehicle_driver_response(), get_active_lr_draft(), get_bulk_pii_refusal_message(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_branch_tool(), execute_client_tool() (+44 more)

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
Cohesion: 0.06
Nodes (12): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+4 more)

### Community 11 - "transport/service.py"
Cohesion: 0.09
Nodes (47): AppException, _allocate_otc_number(), cancel_own_truck_challan(), close_lr_workflow(), close_own_truck_challan(), create_company_vehicle(), create_driver(), create_eway_bill() (+39 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (86): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+78 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.09
Nodes (39): resolve_office_scope(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+31 more)

### Community 14 - "get_company_setting"
Cohesion: 0.14
Nodes (27): TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), get_branches(), get_company_setting(), get_dl_counter_info() (+19 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (46): verify_and_heal_chart_of_accounts(), ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest (+38 more)

### Community 16 - "GstPanClient"
Cohesion: 0.16
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.10
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/schemas.py"
Cohesion: 0.06
Nodes (65): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleCreate, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+57 more)

### Community 19 - "auth/router.py"
Cohesion: 0.13
Nodes (27): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+19 more)

### Community 20 - "test_ai_copilot.py"
Cohesion: 0.05
Nodes (26): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+18 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (31): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+23 more)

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
Cohesion: 0.06
Nodes (52): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+44 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "Any"
Cohesion: 0.08
Nodes (3): BaseDraftBackend, InMemoryDraftBackend, normalize_val()

### Community 32 - "control/service.py"
Cohesion: 0.10
Nodes (30): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+22 more)

### Community 34 - "AsyncSession"
Cohesion: 0.15
Nodes (25): health_check(), root(), check_series(), create_series_master(), create_staff_recipient(), delete_role(), delete_series_category(), delete_series_master() (+17 more)

### Community 35 - "User"
Cohesion: 0.08
Nodes (52): Plan, Tenant, clear_chat_session(), download_export_file(), get_export_job_status(), _verify_export_job_access(), delete_company_vehicle(), delete_driver() (+44 more)

### Community 36 - "test_ai_copilot.py"
Cohesion: 0.04
Nodes (40): build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), extract_booking_entities_via_llm() (+32 more)

### Community 37 - "series_service.py"
Cohesion: 0.11
Nodes (26): SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+18 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.03
Nodes (89): list_duties_and_taxes_ledgers(), list_staff_imprest_ledgers(), ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate (+81 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.12
Nodes (49): change_user_password(), create_new_branch(), test_dl(), test_ewb(), test_rc(), test_wheelseye(), ApiCenterSettingResponse, ApiCenterSettingUpdate (+41 more)

### Community 40 - "get_balance_sheet"
Cohesion: 0.16
Nodes (13): _account_opening_dr_cr(), _classify_primary_group(), get_account_dashboard(), get_balance_sheet(), _pack_bs_groups(), get_bank_reconciliation(), get_profit_and_loss(), _pack_groups() (+5 more)

### Community 41 - "apiClient"
Cohesion: 0.02
Nodes (179): UserAccountPage(), UserProfileData, loadPurchaseRegister(), loadSettings(), SeriesMasterPage(), UsersPage(), Consignment360Content(), Consignment360Data (+171 more)

### Community 42 - "ForbiddenException"
Cohesion: 0.14
Nodes (18): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), _check_permission(), build_user_navigation(), ForbiddenException, require_accounts_permission() (+10 more)

### Community 43 - "TestFASTagTracking"
Cohesion: 0.08
Nodes (13): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), FastagTrackingMetrics (+5 more)

### Community 44 - "typing"
Cohesion: 0.10
Nodes (24): get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get() (+16 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 46 - "Job"
Cohesion: 0.08
Nodes (36): BTHPaymentCreate, _expand_voucher_type_filter(), get_vouchers(), LRCreate, create_lr(), get_all_jobs(), get_all_lrs(), Job (+28 more)

### Community 47 - "test_payment_voucher_e2e.py"
Cohesion: 0.12
Nodes (20): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, create_payment_voucher(), create_purchase_bill(), e2e_session(), test_driver_advance_is_current_asset_not_immediate_expense() (+12 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.10
Nodes (41): get_permissions_schema(), create_role(), create_user(), get_permissions_schema_endpoint(), list_roles(), map_user_to_list_item(), update_role(), update_user() (+33 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "misc/service.py"
Cohesion: 0.11
Nodes (38): activate_employee_imprest(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_tax_category(), deactivate_employee_imprest() (+30 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.12
Nodes (3): detect_telecom_operator(), FreightTigerClient, TestSIMTrackingFreightTiger

### Community 53 - "handle_conversational_job_booking"
Cohesion: 0.05
Nodes (26): build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party() (+18 more)

### Community 54 - "main.py"
Cohesion: 0.08
Nodes (15): seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), CacheControlMiddleware, lifespan() (+7 more)

### Community 55 - "ai/router.py"
Cohesion: 0.04
Nodes (48): get_user_assigned_office_ids(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), is_cancel_intent() (+40 more)

### Community 56 - "TestSIMTrackingWallet"
Cohesion: 0.12
Nodes (6): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_api_center_setting(), update_api_center_setting(), SimWalletTransaction, TestSIMTrackingWallet

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.08
Nodes (11): AIDraftStore, anyio_backend(), assert_strict_isolation_guards(), get_pg_url(), test_real_postgres_hire_challan_financial_precision(), test_real_postgres_job_creation(), test_real_postgres_migration_idempotent_and_archival_rollback(), test_real_postgres_unique_constraint_enforcement() (+3 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.09
Nodes (33): CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate (+25 more)

### Community 59 - "tenancy.py"
Cohesion: 0.11
Nodes (11): TenantInactiveException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code(), _verify_tenant_active() (+3 more)

### Community 60 - "signup/page.tsx"
Cohesion: 0.18
Nodes (15): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+7 more)

### Community 61 - "BillingClient"
Cohesion: 0.06
Nodes (34): list_consignees(), list_consigners(), _load_accs(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header() (+26 more)

### Community 62 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 63 - "ChatMessage"
Cohesion: 0.07
Nodes (42): chat_with_copilot(), get_blocked_delete_message(), get_capabilities_list_markdown(), get_lr_guide_response(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling() (+34 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.07
Nodes (72): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+64 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.10
Nodes (28): create_series_category(), test_email_gateway(), update_staff_recipient(), EmailTestRequest, SeriesCategoryCreate, StaffRecipientUpdate, create_series_category(), create_staff_recipient() (+20 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "update_existing_user"
Cohesion: 0.32
Nodes (5): update_email_settings(), update_series_category(), SeriesCategoryUpdate, update_email_setting(), update_series_category()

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
Cohesion: 0.13
Nodes (27): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+19 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.21
Nodes (10): get_activity_filters(), query_activity_logs(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility(), test_log_activity_sanitizes_zero_and_invalid_offices(), test_log_activity_with_complex_json_and_model_preservation() (+2 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "opening_balance_service.py"
Cohesion: 0.15
Nodes (26): derive_financial_year(), normalize_financial_year(), list_company_bank_account_ledgers(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config() (+18 more)

### Community 83 - "httpx"
Cohesion: 0.12
Nodes (11): _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm(), _stream_nvidia() (+3 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "sync_sim_trip"
Cohesion: 0.09
Nodes (12): add_sim_trip_comment(), check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip(), create_sim_trip(), get_sim_trip_by_id(), get_sim_trip_by_uid(), parse_iso_or_utc() (+4 more)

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
Nodes (14): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, QuotaExceededException, RateLimitException, register_error_handlers(), app_exception_handler() (+6 more)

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

### Community 181 - "AIDraft"
Cohesion: 0.11
Nodes (4): AIDraft, normalize_vehicle_number(), validate_and_update_hc_draft(), test_hire_challan_formula_equivalence()

### Community 186 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (61): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_or_create_party_account(), list_vehicle_fastag_ledgers(), _serialize_fastag_ledger_item(), update_manual_fastag_ledger() (+53 more)

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 192 - "Any"
Cohesion: 0.18
Nodes (11): _build_search_variants(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+3 more)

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

### Community 198 - "reports/router.py"
Cohesion: 0.42
Nodes (11): cached_tenant_call(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_profit_and_loss(), get_purchase_register() (+3 more)

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 201 - "ArrivalReport"
Cohesion: 0.18
Nodes (10): create_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report(), ArrivalReport, test_arrival_lr_options_and_auto_series() (+2 more)

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.15
Nodes (22): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+14 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (31): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+23 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 215 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 216 - "get_voucher_by_id"
Cohesion: 0.09
Nodes (37): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+29 more)

### Community 221 - "get_consignee"
Cohesion: 0.27
Nodes (8): ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync(), test_consigner_location_sync()

### Community 222 - "clean_vehicle_number"
Cohesion: 0.08
Nodes (16): clean_vehicle_number(), GPSHistorySummary, GPSTimelineItem, auto_sync_all_in_transit_fastag(), extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set() (+8 more)

### Community 224 - "track_fastag_vehicle"
Cohesion: 0.20
Nodes (6): check_and_deduct_fastag_credit(), get_latest_tracking_pings(), record_tracking_ping(), track_fastag_vehicle(), FastagCooldown, TrackingPing

### Community 226 - "GroupCompany"
Cohesion: 0.28
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 227 - "test_vendor_full_lifecycle"
Cohesion: 0.33
Nodes (5): create_vendor(), delete_vendor(), update_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 228 - "test_vehicle_owner_and_hire_challan_auto_vendor_provisioning"
Cohesion: 0.50
Nodes (3): create_vehicle_owner(), test_preexisting_unlinked_creditor_auto_sync(), test_vehicle_owner_and_hire_challan_auto_vendor_provisioning()

### Community 231 - "User"
Cohesion: 0.12
Nodes (53): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+45 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1868 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **109 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `handle_conversational_lr_booking`, `TripExpense`, `Branch`, `reports/service.py`, `AsyncSession`, `tools.py`, `fleet/router.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `control/service.py`, `AsyncSession`, `test_ai_copilot.py`, `accounts/service.py`, `profile/schemas.py`, `ForbiddenException`, `typing`, `Job`, `settings/router.py`, `handle_conversational_job_booking`, `ai/router.py`, `test_ai_real_postgres_redis.py`, `tenant_db/models.py`, `BillingClient`, `ChatMessage`, `misc/service.py`, `settings/service.py`, `reports/router.py`, `update_existing_user`, `transport_reports/service.py`, `query_activity_logs`, `opening_balance_service.py`, `get_voucher_by_id`, `discard_active_lr_draft`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Are the 227 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 227 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `handle_conversational_lr_booking` be split into smaller, more focused modules?**
  _Cohesion score 0.05030181086519115 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `handle_conversational_lr_booking`, `TripExpense`, `AsyncSession`, `tools.py`, `fleet/router.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `control/service.py`, `User`, `test_ai_copilot.py`, `series_service.py`, `accounts/service.py`, `profile/schemas.py`, `get_balance_sheet`, `ForbiddenException`, `TestFASTagTracking`, `typing`, `Job`, `test_payment_voucher_e2e.py`, `settings/router.py`, `handle_conversational_job_booking`, `ai/router.py`, `test_ai_real_postgres_redis.py`, `tenant_db/models.py`, `BillingClient`, `ChatMessage`, `misc/service.py`, `settings/service.py`, `reports/router.py`, `transport_reports/service.py`, `opening_balance_service.py`, `test_loading_slip.py`, `get_voucher_by_id`, `discard_active_lr_draft`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 225 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 225 INFERRED edges - model-reasoned connections that need verification._
- **Should `TripExpense` be split into smaller, more focused modules?**
  _Cohesion score 0.10077519379844961 - nodes in this community are weakly interconnected._
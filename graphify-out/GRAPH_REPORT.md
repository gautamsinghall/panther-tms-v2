# Graph Report - panther-tms-v2  (2026-12-24)

## Corpus Check
- 474 files · ~851,795 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5611 nodes · 24888 edges · 187 communities (105 shown, 82 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3766 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8998de93`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- excel_import.py
- pytest
- tenant_db/models.py
- reports/service.py
- trip_service.py
- general/service.py
- tools.py
- fleet/router.py
- TestFASTagTracking
- job_draft_service.py
- bank_statement_service.py
- transport/service.py
- accounts/router.py
- resolve_office_scope
- get_company_setting
- test_clean_hq_provisioning_and_no_null_rows
- GstPanClient
- field_validator
- transport/schemas.py
- auth/router.py
- rag.py
- ensure_record_office_access
- apiClient
- hire-challan/page.tsx
- general/schemas.py
- import_lrs_from_excel
- resolve_write_office_id
- accounts/schemas.py
- fleet/schemas.py
- home/service.py
- create_purchase_bill
- transport-invoice/page.tsx
- control/service.py
- email_service.py
- get_arrival_lr_options
- test_ai_copilot.py
- job_draft_service.py
- test_ai_perfect_tms_enhancements.py
- accounts/service.py
- profile/schemas.py
- payment-voucher/page.tsx
- transport-invoice/page.tsx
- ForbiddenException
- master-ledger/page.tsx
- settings/roles/page.tsx
- formatCurrency
- journal-voucher/page.tsx
- Button
- dependencies.py
- settings/router.py
- package.json
- settings/service.py
- FreightTigerClient
- resolve_freight_tiger_token
- errors.py
- test_auth.py
- numberToWords
- test_ai_real_postgres_redis.py
- opening_balance_service.py
- AsyncSession
- Branch
- fastapi
- lr-status-drawer.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- typing
- test_issuing_office_system.py
- Client Component Flow (2)
- tds_session
- Client Component Flow (3)
- auth.ts
- Button
- statements/service.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- test_profile_and_notifications_resilience.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- ai/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- normal-purchase/page.tsx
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
- react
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
- Any
- theme-context.tsx
- LR
- toast-provider.tsx
- scripts
- tailwindcss
- fastag_expense_service.py
- transport_reports/service.py
- CompanySetting
- test_live_api.py
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `Branch` - 703 edges
2. `User` - 699 edges
3. `Tenant` - 259 edges
4. `apiClient()` - 236 edges
5. `PageHeader()` - 221 edges
6. `resolve_office_scope()` - 204 edges
7. `react` - 200 edges
8. `Button` - 187 edges
9. `AppException` - 183 edges
10. `ensure_record_office_access()` - 169 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `change_user_password()` --uses--> `ChangePasswordRequest`  [INFERRED]
  backend/app/modules/profile/router.py → backend/app/modules/profile/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (187 total, 82 thin omitted)

### Community 0 - "excel_import.py"
Cohesion: 0.10
Nodes (31): SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data() (+23 more)

### Community 1 - "pytest"
Cohesion: 0.07
Nodes (28): clean_party_name(), handle_conversational_lr_booking(), is_cancel_intent(), resolve_or_create_consignee(), resolve_or_create_consigner(), confirm_lr_draft(), ConfirmLRDraftRequest, anyio_backend() (+20 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (73): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+65 more)

### Community 3 - "reports/service.py"
Cohesion: 0.10
Nodes (49): list_duties_and_taxes_ledgers(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+41 more)

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (56): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+48 more)

### Community 5 - "general/service.py"
Cohesion: 0.04
Nodes (117): delete_billing_client(), delete_consignee(), delete_consigner(), delete_group_company(), delete_industry(), delete_load_type(), delete_location(), delete_packing_method() (+109 more)

### Community 6 - "tools.py"
Cohesion: 0.05
Nodes (60): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), build_how_to_lr_response(), chat_with_copilot(), clear_chat_session(), get_active_lr_draft(), get_blocked_delete_message(), get_bulk_pii_refusal_message() (+52 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.09
Nodes (65): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+57 more)

### Community 8 - "TestFASTagTracking"
Cohesion: 0.10
Nodes (11): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+3 more)

### Community 9 - "job_draft_service.py"
Cohesion: 0.13
Nodes (9): build_job_preview_card(), handle_conversational_job_booking(), is_job_cancel_intent(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), resolve_or_create_location() (+1 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.08
Nodes (26): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+18 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (89): AppException, ArrivalReportCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), check_and_deduct_fastag_credit() (+81 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (78): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+70 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.09
Nodes (45): resolve_office_scope(), cached_tenant_call(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+37 more)

### Community 14 - "get_company_setting"
Cohesion: 0.16
Nodes (30): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+22 more)

### Community 15 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 16 - "GstPanClient"
Cohesion: 0.19
Nodes (5): get_adaequare_client(), GstPanClient, test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (15): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate, _calculate_loading_slip_total() (+7 more)

### Community 18 - "transport/schemas.py"
Cohesion: 0.05
Nodes (65): CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse, DriverUpdate (+57 more)

### Community 19 - "auth/router.py"
Cohesion: 0.15
Nodes (18): build_user_navigation(), get_permissions_schema(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+10 more)

### Community 20 - "rag.py"
Cohesion: 0.12
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 21 - "ensure_record_office_access"
Cohesion: 0.13
Nodes (39): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+31 more)

### Community 22 - "apiClient"
Cohesion: 0.05
Nodes (148): CompanyBankAccountsPage(), ContraVoucherPage(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), AccountsOverviewPage(), PaymentVoucherPage() (+140 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (45): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeResponse, ConsignerBase (+37 more)

### Community 25 - "import_lrs_from_excel"
Cohesion: 0.07
Nodes (28): _load_accs(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date() (+20 more)

### Community 26 - "resolve_write_office_id"
Cohesion: 0.08
Nodes (27): resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+19 more)

### Community 27 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (43): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+35 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.06
Nodes (74): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate (+66 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (30): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+22 more)

### Community 30 - "create_purchase_bill"
Cohesion: 0.09
Nodes (26): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_payment_voucher(), create_purchase_bill(), test_icici_todays_import_and_rules() (+18 more)

### Community 31 - "transport-invoice/page.tsx"
Cohesion: 0.10
Nodes (22): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+14 more)

### Community 32 - "control/service.py"
Cohesion: 0.11
Nodes (32): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+24 more)

### Community 35 - "test_ai_copilot.py"
Cohesion: 0.04
Nodes (70): Plan, PlatformAdmin, Tenant, CategoryOverviewStat, MasterLedgerOverviewResponse, detect_language(), resolve_navigation_suggestions(), detect_language_with_history() (+62 more)

### Community 36 - "job_draft_service.py"
Cohesion: 0.05
Nodes (20): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+12 more)

### Community 37 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.05
Nodes (23): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+15 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.05
Nodes (71): list_billing_client_ledgers(), CompanyBankAccountResponse, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill() (+63 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.13
Nodes (36): get_sim_wallet(), ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse (+28 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.06
Nodes (27): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+19 more)

### Community 41 - "transport-invoice/page.tsx"
Cohesion: 0.02
Nodes (147): ActivityLog, ActivityStats, FilterOptions, UserActivityLogPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary (+139 more)

### Community 42 - "ForbiddenException"
Cohesion: 0.20
Nodes (20): get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), EntitlementLockedException, ForbiddenException, create_voucher() (+12 more)

### Community 43 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 44 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 45 - "formatCurrency"
Cohesion: 0.03
Nodes (50): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend() (+42 more)

### Community 46 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 47 - "Button"
Cohesion: 0.05
Nodes (72): MasterLedgerPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage() (+64 more)

### Community 48 - "dependencies.py"
Cohesion: 0.12
Nodes (23): get_current_company_admin(), get_current_office(), get_current_user(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get() (+15 more)

### Community 49 - "settings/router.py"
Cohesion: 0.09
Nodes (55): create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+47 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "settings/service.py"
Cohesion: 0.12
Nodes (23): create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), _format_recipient_response() (+15 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (13): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip() (+5 more)

### Community 53 - "resolve_freight_tiger_token"
Cohesion: 0.38
Nodes (4): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_api_center_setting(), update_api_center_setting()

### Community 54 - "errors.py"
Cohesion: 0.11
Nodes (11): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+3 more)

### Community 55 - "test_auth.py"
Cohesion: 0.22
Nodes (13): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), change_password(), update_existing_user(), test_demo_admin_auto_reactivation_on_login() (+5 more)

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.02
Nodes (59): QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number() (+51 more)

### Community 58 - "opening_balance_service.py"
Cohesion: 0.13
Nodes (25): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), post_company_vehicle_accounting_entry(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv() (+17 more)

### Community 59 - "AsyncSession"
Cohesion: 0.18
Nodes (15): change_user_password(), create_new_branch(), list_branches(), test_dl(), test_ewb(), test_gst(), test_pan(), test_rc() (+7 more)

### Community 60 - "Branch"
Cohesion: 0.04
Nodes (117): ResourceNotFoundException, delete_branch_record(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response() (+109 more)

### Community 61 - "fastapi"
Cohesion: 0.08
Nodes (34): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_contra_voucher(), create_journal_voucher(), get_account_by_code(), e2e_session(), test_bank_to_bank_transfer_with_charges() (+26 more)

### Community 62 - "lr-status-drawer.tsx"
Cohesion: 0.27
Nodes (7): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawer(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 63 - "ChatMessage"
Cohesion: 0.03
Nodes (80): _deserialize_auth_user(), _deser_role(), Entitlement, ChatMessage, ChatRequest, Consignee, Consigner, Location (+72 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (73): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+65 more)

### Community 67 - "typing"
Cohesion: 0.08
Nodes (11): seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), _pg_connect_args(), CacheControlMiddleware, health_check(), lifespan() (+3 more)

### Community 68 - "test_issuing_office_system.py"
Cohesion: 0.27
Nodes (13): UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+5 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.17
Nodes (7): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient, RCLookupResponse, test_verify_rc_parses_logitrack_success_data_envelope(), test_verify_rc_respects_explicit_failure_and_electric_norms()

### Community 72 - "auth.ts"
Cohesion: 0.03
Nodes (91): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), AICardTargetInput, AIPrintTarget (+83 more)

### Community 73 - "Button"
Cohesion: 0.04
Nodes (82): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, GPSConfig, GPSTrackingPage(), TimelineItem (+74 more)

### Community 75 - "statements/service.py"
Cohesion: 0.15
Nodes (32): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+24 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.10
Nodes (20): get_activity_filters(), get_activity_filters_service(), get_activity_logs(), build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs() (+12 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.27
Nodes (4): get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 83 - "ai/router.py"
Cohesion: 0.03
Nodes (76): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), build_system_prompt(), format_page_registry_entry(), get_page_registry_entry() (+68 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (52): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+44 more)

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
Nodes (14): TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code() (+6 more)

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

### Community 143 - "react"
Cohesion: 0.03
Nodes (150): Branch, CompanyBankAccount, INDIAN_BANKS, ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, CompanyVehicleOption (+142 more)

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 194 - "LR"
Cohesion: 0.08
Nodes (41): create_vehicle_type(), _build_job_response(), DriverCreate, JobCreate, JobResponse, JobUpdate, LRCreate, OwnTruckChallanCreate (+33 more)

### Community 196 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 205 - "CompanySetting"
Cohesion: 0.15
Nodes (9): update_company(), update_email(), CompanySettingUpdate, EmailSettingUpdate, get_email_setting(), update_company_setting(), update_email_setting(), CompanySetting (+1 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.08
Nodes (36): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+28 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1847 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **82 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `fleet/router.py` to `excel_import.py`, `pytest`, `tenant_db/models.py`, `reports/service.py`, `general/service.py`, `tools.py`, `job_draft_service.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `test_clean_hq_provisioning_and_no_null_rows`, `field_validator`, `auth/router.py`, `ensure_record_office_access`, `import_lrs_from_excel`, `resolve_write_office_id`, `fleet/schemas.py`, `home/service.py`, `create_purchase_bill`, `control/service.py`, `test_ai_copilot.py`, `test_ai_perfect_tms_enhancements.py`, `accounts/service.py`, `profile/schemas.py`, `ForbiddenException`, `dependencies.py`, `settings/router.py`, `settings/service.py`, `test_auth.py`, `test_ai_real_postgres_redis.py`, `AsyncSession`, `Branch`, `fastapi`, `ChatMessage`, `LR`, `misc/service.py`, `test_issuing_office_system.py`, `tds_session`, `transport_reports/service.py`, `CompanySetting`, `query_activity_logs`, `test_profile_and_notifications_resilience.py`, `ai/router.py`, `get_voucher_by_id`, `einvoicing/service.py`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 606 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 606 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `excel_import.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10482180293501048 - nodes in this community are weakly interconnected._
- **Why does `User` connect `Branch` to `pytest`, `tenant_db/models.py`, `general/service.py`, `tools.py`, `fleet/router.py`, `job_draft_service.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `test_clean_hq_provisioning_and_no_null_rows`, `auth/router.py`, `ensure_record_office_access`, `import_lrs_from_excel`, `resolve_write_office_id`, `control/service.py`, `test_ai_copilot.py`, `test_ai_perfect_tms_enhancements.py`, `accounts/service.py`, `profile/schemas.py`, `ForbiddenException`, `dependencies.py`, `settings/router.py`, `settings/service.py`, `test_auth.py`, `test_ai_real_postgres_redis.py`, `opening_balance_service.py`, `AsyncSession`, `fastapi`, `ChatMessage`, `LR`, `test_issuing_office_system.py`, `transport_reports/service.py`, `CompanySetting`, `query_activity_logs`, `ai/router.py`, `get_voucher_by_id`, `einvoicing/service.py`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 631 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 631 INFERRED edges - model-reasoned connections that need verification._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.07288135593220339 - nodes in this community are weakly interconnected._
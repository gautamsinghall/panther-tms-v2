# Graph Report - panther-tms-v2  (2026-12-26)

## Corpus Check
- 477 files · ~854,967 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5654 nodes · 24879 edges · 206 communities (111 shown, 95 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3503 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5860d0f2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- tenant_db/models.py
- Location
- trip_service.py
- Branch
- LR
- fleet/router.py
- TestFASTagTracking
- ai/router.py
- bank_statement_service.py
- transport/service.py
- accounts/router.py
- general/service.py
- get_company_setting
- AsyncSession
- GstPanClient
- field_validator
- transport/schemas.py
- test_issuing_office_system.py
- rag.py
- lr_draft_service.py
- trial-balance/page.tsx
- create_contra_voucher
- general/schemas.py
- excel_import.py
- reports/service.py
- get_or_create_party_account
- fleet/service.py
- home/service.py
- tenancy.py
- normalize_financial_year
- control/service.py
- settings/service.py
- Any
- test_branch_job_import.py
- dependencies
- Tenant
- Voucher
- profile/schemas.py
- payment-voucher/page.tsx
- transport-invoice/page.tsx
- dependencies.py
- api-client.ts
- lr-register/page.tsx
- misc/service.py
- PageHeader
- test_consignee_consigner_location.py
- settings/router.py
- package.json
- series_service.py
- FreightTigerClient
- master-ledger/page.tsx
- errors.py
- test_gps_tracking.py
- test_sim_tracking_wallet.py
- test_ai_real_postgres_redis.py
- fleet/schemas.py
- User
- transport/router.py
- balance-sheet/page.tsx
- test_loading_slip.py
- chat_with_copilot
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/router.py
- main.py
- daybook/page.tsx
- Client Component Flow (2)
- theme-context.tsx
- Client Component Flow (3)
- react
- Button
- BranchUpdate
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- test_activity_audit_log_system.py
- gps-tracking-map.tsx
- journal-voucher/page.tsx
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- tools.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- general-invoice/page.tsx
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- list_vendors
- Docker Compose.Yml Component Flow (7)
- Docker Compose.Yml Component Flow (8)
- get_group_company_ledger
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- einvoicing/router.py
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
- account-dashboard/page.tsx
- state-select.tsx
- email_service.py
- FastAPI
- toast-provider.tsx
- scripts
- tailwindcss
- config.py
- Any
- CompanySetting
- list_unassigned_billing_clients
- fastag_expense_service.py
- transport_reports/service.py
- test_live_api.py
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `Branch` - 702 edges
2. `User` - 700 edges
3. `Tenant` - 246 edges
4. `apiClient()` - 237 edges
5. `PageHeader()` - 223 edges
6. `resolve_office_scope()` - 205 edges
7. `react` - 201 edges
8. `Button` - 189 edges
9. `AppException` - 183 edges
10. `ensure_record_office_access()` - 170 edges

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

## Communities (206 total, 95 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (31): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+23 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.04
Nodes (92): ParsedStatementRow, ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest (+84 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (68): ensure_fastag_ledger_hierarchy(), list_driver_ledgers(), verify_and_heal_chart_of_accounts(), TripExpenseCreate, TripExpenseLineInput, seed_indian_accounting_chart_of_accounts(), create_vehicle_owner(), get_all_hire_challans() (+60 more)

### Community 3 - "Location"
Cohesion: 0.06
Nodes (36): _deser_role(), CompanyVehicle, Consignee, Consigner, Location, MarketVehicle, Role, RolePermission (+28 more)

### Community 4 - "trip_service.py"
Cohesion: 0.12
Nodes (43): LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseResponse, Config (+35 more)

### Community 5 - "Branch"
Cohesion: 0.11
Nodes (55): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+47 more)

### Community 6 - "LR"
Cohesion: 0.08
Nodes (33): PlatformAdmin, _build_job_response(), JobUpdate, LRCreate, LRUpdate, create_job(), create_lr(), get_all_jobs() (+25 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.11
Nodes (57): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+49 more)

### Community 8 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (8): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagTripCreate, FastagWalletTransaction, TestFASTagTracking

### Community 9 - "ai/router.py"
Cohesion: 0.03
Nodes (64): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context() (+56 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.09
Nodes (24): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+16 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (63): AppException, MarketVehicleCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), cancel_own_truck_challan(), check_and_deduct_fastag_credit(), close_lr_workflow() (+55 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (79): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+71 more)

### Community 13 - "general/service.py"
Cohesion: 0.09
Nodes (56): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type() (+48 more)

### Community 14 - "get_company_setting"
Cohesion: 0.17
Nodes (29): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), get_branches() (+21 more)

### Community 15 - "AsyncSession"
Cohesion: 0.12
Nodes (27): check_series(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+19 more)

### Community 16 - "GstPanClient"
Cohesion: 0.14
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.10
Nodes (6): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/schemas.py"
Cohesion: 0.06
Nodes (59): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+51 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.10
Nodes (30): build_user_navigation(), get_permissions_schema(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+22 more)

### Community 20 - "rag.py"
Cohesion: 0.12
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 21 - "lr_draft_service.py"
Cohesion: 0.05
Nodes (30): resolve_or_create_job_location(), clean_party_name(), extract_booking_entities_via_llm(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+22 more)

### Community 22 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 23 - "create_contra_voucher"
Cohesion: 0.15
Nodes (11): ContraVoucherCreate, create_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer(), test_contra_voiding_reversal() (+3 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (41): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+33 more)

### Community 25 - "excel_import.py"
Cohesion: 0.10
Nodes (19): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location(), JobStatus, LRStatus (+11 more)

### Community 26 - "reports/service.py"
Cohesion: 0.05
Nodes (108): derive_financial_year(), list_billing_client_ledgers(), list_company_bank_account_ledgers(), list_duties_and_taxes_ledgers(), trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem (+100 more)

### Community 27 - "get_or_create_party_account"
Cohesion: 0.07
Nodes (39): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail() (+31 more)

### Community 28 - "fleet/service.py"
Cohesion: 0.09
Nodes (30): RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate, create_document(), create_service() (+22 more)

### Community 29 - "home/service.py"
Cohesion: 0.07
Nodes (50): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+42 more)

### Community 30 - "tenancy.py"
Cohesion: 0.10
Nodes (13): TenantInactiveException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code() (+5 more)

### Community 31 - "normalize_financial_year"
Cohesion: 0.15
Nodes (14): fy_date_bounds(), normalize_financial_year(), DriverSettlementResponse, Config, get_company_vehicle_accounting_summary(), get_driver_ledger_report(), get_trip_profitability_report(), _driver_settlement_load_options() (+6 more)

### Community 32 - "control/service.py"
Cohesion: 0.09
Nodes (39): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+31 more)

### Community 33 - "settings/service.py"
Cohesion: 0.09
Nodes (29): create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), _format_recipient_response() (+21 more)

### Community 34 - "Any"
Cohesion: 0.11
Nodes (19): _build_search_variants(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), create_arrival_report(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+11 more)

### Community 35 - "test_branch_job_import.py"
Cohesion: 0.19
Nodes (11): list_consignees(), list_consigners(), import_jobs_from_excel(), _normalize_header(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates() (+3 more)

### Community 36 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (81): Entitlement, Plan, Tenant, get_authorized_navigation_catalog(), handle_conversational_lr_booking(), call_llm(), is_provider_configured(), confirm_lr_draft() (+73 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (75): CompanyBankAccountCreate, CompanyBankAccountResponse, TransportInvoiceCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment() (+67 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.09
Nodes (40): sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse (+32 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 41 - "transport-invoice/page.tsx"
Cohesion: 0.03
Nodes (186): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord (+178 more)

### Community 42 - "dependencies.py"
Cohesion: 0.10
Nodes (37): _deserialize_auth_user(), get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission() (+29 more)

### Community 43 - "api-client.ts"
Cohesion: 0.04
Nodes (73): DriverLedgerReportPage(), ReportResponse, TripProfitabilityReportPage(), TripProfitRow, TripDrilldown, TruckPnLData, TruckPnLPage(), TruckPnLVehicle (+65 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.23
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+2 more)

### Community 46 - "misc/service.py"
Cohesion: 0.06
Nodes (72): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+64 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (142): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, AccountsOverviewPage() (+134 more)

### Community 48 - "test_consignee_consigner_location.py"
Cohesion: 0.20
Nodes (12): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee() (+4 more)

### Community 49 - "settings/router.py"
Cohesion: 0.11
Nodes (41): create_role(), list_roles(), map_user_to_list_item(), update_email_settings(), update_role(), update_series_category(), update_staff_recipient(), update_user() (+33 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "series_service.py"
Cohesion: 0.11
Nodes (29): SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data() (+21 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.09
Nodes (8): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 53 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 54 - "errors.py"
Cohesion: 0.12
Nodes (12): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+4 more)

### Community 55 - "test_gps_tracking.py"
Cohesion: 0.10
Nodes (15): GPSConfigResponse, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_config(), get_gps_fleet() (+7 more)

### Community 56 - "test_sim_tracking_wallet.py"
Cohesion: 0.10
Nodes (11): check_and_deduct_sim_credit(), check_sim_wallet_balance(), create_sim_trip(), HireChallanStatus, PODCondition, PODVerificationStatus, SIMConsentStatus, SIMTripRecord (+3 more)

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (54): QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), validate_and_update_hc_draft() (+46 more)

### Community 58 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (44): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+36 more)

### Community 59 - "User"
Cohesion: 0.10
Nodes (46): resolve_office_scope(), change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup() (+38 more)

### Community 60 - "transport/router.py"
Cohesion: 0.04
Nodes (114): ResourceNotFoundException, list_staff_recipients(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response() (+106 more)

### Community 61 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 62 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 63 - "chat_with_copilot"
Cohesion: 0.05
Nodes (53): build_how_to_lr_response(), chat_with_copilot(), get_blocked_delete_message(), get_lr_explanation_markdown(), get_lr_guide_response(), handle_record_prefill_intent(), ChatMessage, ChatRequest (+45 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/router.py"
Cohesion: 0.13
Nodes (41): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+33 more)

### Community 67 - "main.py"
Cohesion: 0.03
Nodes (26): CacheControlMiddleware, health_check(), preflight_handler(), root(), _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key() (+18 more)

### Community 68 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "react"
Cohesion: 0.02
Nodes (153): LoginPage(), PlanOption, PLANS, SignupPage(), Branch, CompanyBankAccount, INDIAN_BANKS, BillAllocationItem (+145 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (89): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, BankReconciliationPage(), BankReconciliationResponse, BankReconTransaction (+81 more)

### Community 75 - "BranchUpdate"
Cohesion: 0.29
Nodes (3): BranchUpdate, EmailSettingResponse, EmailSettingUpdate

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "test_activity_audit_log_system.py"
Cohesion: 0.13
Nodes (15): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+7 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 83 - "tools.py"
Cohesion: 0.06
Nodes (43): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), clear_chat_session(), discard_active_lr_draft(), get_active_lr_draft(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard (+35 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "get_group_company_ledger"
Cohesion: 0.25
Nodes (4): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), GroupCompany

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.31
Nodes (4): CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.10
Nodes (14): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+6 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "react"
Cohesion: 0.05
Nodes (142): BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem (+134 more)

### Community 181 - "account-dashboard/page.tsx"
Cohesion: 0.33
Nodes (8): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend()

### Community 182 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 184 - "FastAPI"
Cohesion: 0.14
Nodes (15): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), get_arrival_register(), get_hc_register() (+7 more)

### Community 185 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 186 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 187 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 188 - "config.py"
Cohesion: 0.10
Nodes (8): json_serial(), process_async_job(), WorkerSettings, test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (5): BaseDraftBackend, InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 192 - "CompanySetting"
Cohesion: 0.16
Nodes (6): seed_tally_chart_of_accounts_for_office(), _ensure_office_settings_and_coa(), get_email_setting(), update_email_setting(), CompanySetting, EmailSetting

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.15
Nodes (23): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+15 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.11
Nodes (35): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+27 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (32): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note() (+24 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1875 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **95 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `tenant_db/models.py`, `Location`, `LR`, `fleet/router.py`, `ai/router.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `get_company_setting`, `AsyncSession`, `test_issuing_office_system.py`, `lr_draft_service.py`, `create_contra_voucher`, `excel_import.py`, `reports/service.py`, `get_or_create_party_account`, `home/service.py`, `control/service.py`, `settings/service.py`, `test_branch_job_import.py`, `Tenant`, `Voucher`, `profile/schemas.py`, `dependencies.py`, `test_consignee_consigner_location.py`, `settings/router.py`, `series_service.py`, `FastAPI`, `test_ai_real_postgres_redis.py`, `User`, `transport/router.py`, `test_loading_slip.py`, `chat_with_copilot`, `CompanySetting`, `misc/router.py`, `transport_reports/service.py`, `test_activity_audit_log_system.py`, `tools.py`, `get_voucher_by_id`, `test_company_nature.py`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 601 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 601 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04177683765203596 - nodes in this community are weakly interconnected._
- **Why does `User` connect `fleet/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `tenant_db/models.py`, `Location`, `Branch`, `LR`, `ai/router.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `get_company_setting`, `AsyncSession`, `test_issuing_office_system.py`, `lr_draft_service.py`, `excel_import.py`, `reports/service.py`, `get_or_create_party_account`, `home/service.py`, `control/service.py`, `settings/service.py`, `test_branch_job_import.py`, `Tenant`, `Voucher`, `dependencies.py`, `settings/router.py`, `FastAPI`, `test_ai_real_postgres_redis.py`, `User`, `transport/router.py`, `chat_with_copilot`, `CompanySetting`, `misc/router.py`, `transport_reports/service.py`, `test_activity_audit_log_system.py`, `tools.py`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 632 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 632 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.036048458583669854 - nodes in this community are weakly interconnected._
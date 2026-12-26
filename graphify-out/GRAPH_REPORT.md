# Graph Report - panther-tms-v2  (2026-12-26)

## Corpus Check
- 475 files · ~852,333 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5628 nodes · 24790 edges · 201 communities (109 shown, 92 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3556 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a4f78182`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- resolve_freight_tiger_token
- accounts/schemas.py
- tenant_db/models.py
- opening_balance_service.py
- trip_service.py
- general/service.py
- Tenant
- fleet/router.py
- TestFASTagTracking
- re
- bank_statement_service.py
- transport/service.py
- accounts/router.py
- reports/router.py
- get_company_setting
- _load_user
- GstPanClient
- field_validator
- transport/schemas.py
- test_issuing_office_system.py
- rag.py
- Branch
- apiClient
- hire-challan/page.tsx
- general/schemas.py
- SeriesMaster
- reports/service.py
- master_ledger_service.py
- AsyncSession
- home/service.py
- create_purchase_bill
- transport-invoice/page.tsx
- control/service.py
- settings/service.py
- ArrivalReport
- Any
- statements/service.py
- test_ai_copilot.py
- accounts/service.py
- profile/schemas.py
- payment-voucher/page.tsx
- transport-invoice/page.tsx
- dependencies.py
- master-ledger/page.tsx
- settings/roles/page.tsx
- formatCurrency
- journal-voucher/page.tsx
- Button
- test_transport_invoice_voucher_e2e.py
- settings/router.py
- package.json
- AppException
- FreightTigerClient
- Location
- errors.py
- AIDraftStore
- numberToWords
- test_ai_real_postgres_redis.py
- fleet/service.py
- User
- Branch
- fastapi
- lr-status-drawer.tsx
- chat_with_copilot
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- datetime
- GSPProviderInterface
- Client Component Flow (2)
- test_branch_job_import.py
- Client Component Flow (3)
- auth.ts
- Button
- put
- Any
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- test_profile_and_notifications_resilience.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- tools.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- normal-purchase/page.tsx
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- cache_set
- Docker Compose.Yml Component Flow (7)
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- tenancy.py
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
- BaseDraftBackend
- InMemoryDraftBackend
- output_guards.py
- AsyncSession
- Any
- json_serial
- process_async_job
- RedisDraftBackend
- theme-context.tsx
- Job
- toast-provider.tsx
- scripts
- tailwindcss
- fastag_expense_service.py
- transport_reports/service.py
- test_live_api.py
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `Branch` - 699 edges
2. `User` - 699 edges
3. `Tenant` - 256 edges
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
- `get_sim_wallet_info()` --uses--> `SIMTripRecord`  [INFERRED]
  backend/app/modules/profile/service.py → backend/app/tenant_db/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (201 total, 92 thin omitted)

### Community 0 - "resolve_freight_tiger_token"
Cohesion: 0.22
Nodes (10): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+2 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (44): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+36 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (55): seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), get_os_creditor(), get_os_debtor(), ArrivalReportUpdate, get_all_hire_challans(), Account, BillingClient (+47 more)

### Community 3 - "opening_balance_service.py"
Cohesion: 0.13
Nodes (26): bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_fy_opening_snapshot(), get_opening_balance_details(), get_or_create_fy_config() (+18 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (56): AppException, derive_financial_year(), DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse (+48 more)

### Community 5 - "general/service.py"
Cohesion: 0.08
Nodes (55): _assign_billing_clients(), create_billing_client(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+47 more)

### Community 6 - "Tenant"
Cohesion: 0.05
Nodes (62): Plan, Tenant, confirm_lr_draft(), ConfirmLRDraftRequest, execute_lr_tool(), execute_tracking_tool(), copilot_env(), test_api_chat_endpoint_live_mock_response() (+54 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.07
Nodes (70): ensure_record_office_access(), resolve_office_scope(), update_contra_voucher_endpoint(), update_credit_debit_note_endpoint(), update_journal_voucher_endpoint(), update_manual_fastag_ledger_endpoint(), update_payment_voucher_endpoint(), update_purchase_bill_endpoint() (+62 more)

### Community 8 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (16): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+8 more)

### Community 9 - "re"
Cohesion: 0.04
Nodes (48): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, clean_party_name() (+40 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (30): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+22 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (68): GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSHistoryResponse, GPSHistorySummary, GPSTimelineItem, GPSTrackResponse, GPSTripInfo (+60 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.06
Nodes (47): delete_company_bank_account(), _ensure_bank_statement_line_access(), get_bank_statement_import(), get_billing_client_ledger_detail(), get_billing_clients_with_due_bills_endpoint(), get_client_open_invoices(), get_company_bank_account(), get_company_bank_account_ledger_detail() (+39 more)

### Community 13 - "reports/router.py"
Cohesion: 0.34
Nodes (11): cached_tenant_call(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_profit_and_loss(), get_purchase_register() (+3 more)

### Community 14 - "get_company_setting"
Cohesion: 0.12
Nodes (34): get_gst_pan_client(), update_company(), CompanySettingUpdate, TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch() (+26 more)

### Community 15 - "_load_user"
Cohesion: 0.22
Nodes (5): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), override_get_admin(), override_get_db()

### Community 16 - "GstPanClient"
Cohesion: 0.15
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (15): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, _calculate_loading_slip_total() (+7 more)

### Community 18 - "transport/schemas.py"
Cohesion: 0.07
Nodes (53): CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate, DriverResponse (+45 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.08
Nodes (40): build_user_navigation(), get_me(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+32 more)

### Community 20 - "rag.py"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 21 - "Branch"
Cohesion: 0.13
Nodes (35): delete_billing_client(), delete_consignee(), delete_consigner(), delete_group_company(), delete_industry(), delete_load_type(), delete_location(), delete_packing_method() (+27 more)

### Community 22 - "apiClient"
Cohesion: 0.05
Nodes (148): CompanyBankAccountsPage(), ContraVoucherPage(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), AccountsOverviewPage(), PaymentVoucherPage() (+140 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.08
Nodes (44): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+36 more)

### Community 25 - "SeriesMaster"
Cohesion: 0.09
Nodes (20): generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+12 more)

### Community 26 - "reports/service.py"
Cohesion: 0.12
Nodes (45): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+37 more)

### Community 27 - "master_ledger_service.py"
Cohesion: 0.06
Nodes (48): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+40 more)

### Community 28 - "AsyncSession"
Cohesion: 0.08
Nodes (36): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+28 more)

### Community 29 - "home/service.py"
Cohesion: 0.11
Nodes (37): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+29 more)

### Community 30 - "create_purchase_bill"
Cohesion: 0.10
Nodes (25): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_payment_voucher(), create_purchase_bill(), test_part_payment_vendor_bill() (+17 more)

### Community 31 - "transport-invoice/page.tsx"
Cohesion: 0.10
Nodes (22): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+14 more)

### Community 32 - "control/service.py"
Cohesion: 0.07
Nodes (41): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+33 more)

### Community 33 - "settings/service.py"
Cohesion: 0.08
Nodes (28): list_admin_settings(), UserUpdate, create_new_role(), create_new_user(), create_series_category(), delete_existing_role(), delete_series_category(), get_activity_filters_service() (+20 more)

### Community 34 - "ArrivalReport"
Cohesion: 0.20
Nodes (10): create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report(), ArrivalReport (+2 more)

### Community 35 - "Any"
Cohesion: 0.11
Nodes (20): MarketVehicleCreate, _build_search_variants(), cancel_own_truck_challan(), close_own_truck_challan(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), create_market_vehicle() (+12 more)

### Community 36 - "statements/service.py"
Cohesion: 0.15
Nodes (29): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+21 more)

### Community 37 - "test_ai_copilot.py"
Cohesion: 0.03
Nodes (50): build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), call_llm() (+42 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (62): CompanyBankAccountResponse, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+54 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.09
Nodes (31): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest, CompanySettingResponse (+23 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.06
Nodes (27): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+19 more)

### Community 41 - "transport-invoice/page.tsx"
Cohesion: 0.02
Nodes (147): ActivityLog, ActivityStats, FilterOptions, UserActivityLogPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary (+139 more)

### Community 42 - "dependencies.py"
Cohesion: 0.09
Nodes (30): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission() (+22 more)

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

### Community 48 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.22
Nodes (11): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), e2e_session(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split() (+3 more)

### Community 49 - "settings/router.py"
Cohesion: 0.11
Nodes (39): list_roles(), list_users(), map_user_to_list_item(), test_email_gateway(), update_email_settings(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse (+31 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "AppException"
Cohesion: 0.11
Nodes (27): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+19 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.07
Nodes (12): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_sim_wallet_balance(), create_sim_trip(), SIMTripRecord (+4 more)

### Community 53 - "Location"
Cohesion: 0.19
Nodes (12): resolve_or_create_job_location(), get_location(), search_locations(), update_consignee(), create_consignee(), get_consignee(), get_location(), list_locations() (+4 more)

### Community 54 - "errors.py"
Cohesion: 0.11
Nodes (11): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+3 more)

### Community 55 - "AIDraftStore"
Cohesion: 0.15
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (52): Entitlement, PlatformAdmin, QuotaExceededException, AIDraft, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent() (+44 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.04
Nodes (88): fy_date_bounds(), normalize_financial_year(), update_vehicle_health(), CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate (+80 more)

### Community 59 - "User"
Cohesion: 0.13
Nodes (32): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+24 more)

### Community 60 - "Branch"
Cohesion: 0.04
Nodes (159): check_entitlement_limit(), resolve_write_office_id(), ResourceNotFoundException, confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+151 more)

### Community 61 - "fastapi"
Cohesion: 0.08
Nodes (34): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_contra_voucher(), create_journal_voucher(), get_account_by_code(), e2e_session(), test_bank_to_bank_transfer_with_charges() (+26 more)

### Community 62 - "lr-status-drawer.tsx"
Cohesion: 0.27
Nodes (7): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawer(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 63 - "chat_with_copilot"
Cohesion: 0.04
Nodes (78): _deserialize_auth_user(), _deser_role(), chat_with_copilot(), ChatMessage, ChatRequest, search_lrs(), CompanyVehicle, Consignee (+70 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.05
Nodes (101): activate_employee_imprest_endpoint(), create_employee(), deactivate_employee_imprest_endpoint(), delete_account(), delete_charge_head(), delete_employee(), delete_group_in_primary(), delete_primary_group() (+93 more)

### Community 67 - "datetime"
Cohesion: 0.03
Nodes (35): bump_tenant_cache_version(), CacheControlMiddleware, health_check(), preflight_handler(), root(), _call_groq(), _call_nvidia(), _call_openai() (+27 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "test_branch_job_import.py"
Cohesion: 0.27
Nodes (7): create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates(), test_job_import_date_and_numeric_exceptions(), test_job_import_missing_mandatory_headers(), test_job_excel_template_and_deduplicated_import()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "auth.ts"
Cohesion: 0.03
Nodes (91): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), AICardTargetInput, AIPrintTarget (+83 more)

### Community 73 - "Button"
Cohesion: 0.04
Nodes (82): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, GPSConfig, GPSTrackingPage(), TimelineItem (+74 more)

### Community 74 - "put"
Cohesion: 0.13
Nodes (15): update_consigner(), update_industry(), update_load_type(), update_location(), update_packing_method(), update_unit(), update_vehicle_type(), IndustryUpdate (+7 more)

### Community 75 - "Any"
Cohesion: 0.20
Nodes (4): update_vendor(), VendorUpdate, test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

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

### Community 80 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.17
Nodes (7): FastagCooldownUpdate, FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 83 - "tools.py"
Cohesion: 0.03
Nodes (88): get_user_assigned_office_ids(), build_job_preview_card(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii() (+80 more)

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

### Community 93 - "cache_set"
Cohesion: 0.22
Nodes (10): get_user_navigation(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default(), _mark_redis_down() (+2 more)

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

### Community 99 - "tenancy.py"
Cohesion: 0.11
Nodes (13): login(), TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code() (+5 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.15
Nodes (18): get_gsp_provider(), cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), CancelIRNRequest (+10 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "react"
Cohesion: 0.03
Nodes (150): Branch, CompanyBankAccount, INDIAN_BANKS, ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, CompanyVehicleOption (+142 more)

### Community 183 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 184 - "AsyncSession"
Cohesion: 0.35
Nodes (9): export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor(), get_tds_payable() (+1 more)

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 194 - "Job"
Cohesion: 0.08
Nodes (35): compute_canonical_hash(), _build_job_response(), JobCreate, JobUpdate, LRCreate, LRUpdate, create_job(), create_lr() (+27 more)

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
Nodes (18): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+10 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (30): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+22 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1858 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **92 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `tenant_db/models.py`, `opening_balance_service.py`, `Tenant`, `fleet/router.py`, `re`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `reports/router.py`, `get_company_setting`, `field_validator`, `test_issuing_office_system.py`, `Branch`, `general/schemas.py`, `SeriesMaster`, `reports/service.py`, `master_ledger_service.py`, `AsyncSession`, `home/service.py`, `create_purchase_bill`, `control/service.py`, `settings/service.py`, `Any`, `test_ai_copilot.py`, `accounts/service.py`, `profile/schemas.py`, `dependencies.py`, `test_transport_invoice_voucher_e2e.py`, `settings/router.py`, `AppException`, `Location`, `AsyncSession`, `test_ai_real_postgres_redis.py`, `fleet/service.py`, `User`, `fastapi`, `chat_with_copilot`, `misc/service.py`, `Job`, `test_branch_job_import.py`, `put`, `Any`, `transport_reports/service.py`, `query_activity_logs`, `test_profile_and_notifications_resilience.py`, `tools.py`, `get_voucher_by_id`, `cache_set`, `einvoicing/router.py`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 599 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 599 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08502415458937199 - nodes in this community are weakly interconnected._
- **Why does `User` connect `Branch` to `tenant_db/models.py`, `opening_balance_service.py`, `Tenant`, `fleet/router.py`, `re`, `bank_statement_service.py`, `accounts/router.py`, `reports/router.py`, `get_company_setting`, `_load_user`, `test_issuing_office_system.py`, `Branch`, `SeriesMaster`, `reports/service.py`, `AsyncSession`, `home/service.py`, `create_purchase_bill`, `control/service.py`, `settings/service.py`, `Any`, `test_ai_copilot.py`, `accounts/service.py`, `dependencies.py`, `settings/router.py`, `Location`, `AsyncSession`, `test_ai_real_postgres_redis.py`, `fleet/service.py`, `User`, `fastapi`, `chat_with_copilot`, `misc/service.py`, `Job`, `test_branch_job_import.py`, `put`, `Any`, `transport_reports/service.py`, `query_activity_logs`, `tools.py`, `cache_set`, `einvoicing/router.py`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 631 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 631 INFERRED edges - model-reasoned connections that need verification._
- **Should `tenant_db/models.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04795857737034208 - nodes in this community are weakly interconnected._
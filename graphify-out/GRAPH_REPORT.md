# Graph Report - panther-tms-v2  (2026-12-29)

## Corpus Check
- 495 files · ~888,072 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5935 nodes · 26383 edges · 210 communities (122 shown, 88 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3922 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8287ce65`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- excel_import.py
- test_ai_phase3_lr_creation.py
- trip_service.py
- accounting.py
- test_ai_phase3_lr_creation.py
- fleet/router.py
- opening_balance_service.py
- ai/router.py
- bank_statement_service.py
- transport/service.py
- accounts/router.py
- ensure_record_office_access
- profile/service.py
- AsyncSession
- GstPanClient
- field_validator
- test_gps_tracking.py
- test_issuing_office_system.py
- test_branch_job_import.py
- re
- Branch
- ForbiddenException
- general/schemas.py
- SeriesMaster
- apiClient
- tenant_db/models.py
- statements/service.py
- home/service.py
- errors.py
- LRStatus
- control/service.py
- settings/service.py
- PantherKnowledgeEngine
- fastag_import/router.py
- package.json
- Tenant
- transport/models.py
- fastag-import-workspace.tsx
- normal-purchase/page.tsx
- consignment-360/page.tsx
- auth/dependencies.py
- general-invoice/page.tsx
- accounting.py
- statements/router.py
- misc/service.py
- button.tsx
- email_service.py
- settings/router.py
- TestFASTagTracking
- GSPProviderInterface
- FreightTigerClient
- Any
- payment-voucher/page.tsx
- fleet/models.py
- fastag_import/service.py
- CompanyVehicle
- fleet/service.py
- profile/router.py
- transport/router.py
- Any
- get_hc_register
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- settings/roles/page.tsx
- tenant_db/models.py
- daybook/page.tsx
- Client Component Flow (2)
- parser.py
- Client Component Flow (3)
- auth.ts
- Button
- update_api_center
- EmailSetting
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- journal-voucher/page.tsx
- gps-tracking-map.tsx
- fastag_import/schemas.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- StructuredCard
- transport-invoice/page.tsx
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_internal_wa_api.py
- fastag-import-workspace.tsx
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- list_vendors
- Docker Compose.Yml Component Flow (7)
- test_performance_optimizations.py
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- CompanySetting
- ai/schemas.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- test_consignee_consigner_location.py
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
- toast-provider.tsx
- DataTable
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
- TripAdvanceResponse
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- lr-status-drawer.tsx
- hire-challan/page.tsx
- fastag-ledger/page.tsx
- fleet/schemas.py
- matcher.py
- test_profile_and_notifications_resilience.py
- CacheControlMiddleware
- tailwindcss
- Any
- test_clean_hq_provisioning_and_no_null_rows
- trial-balance/page.tsx
- get_group_company_ledger
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- theme-context.tsx
- scripts
- fastag_expense_service.py
- LR
- discard_active_lr_draft
- test_live_api.py
- Voucher

## God Nodes (most connected - your core abstractions)
1. `User` - 753 edges
2. `Branch` - 739 edges
3. `Tenant` - 271 edges
4. `apiClient()` - 241 edges
5. `PageHeader()` - 225 edges
6. `AppException` - 217 edges
7. `resolve_office_scope()` - 213 edges
8. `react` - 204 edges
9. `Button` - 193 edges
10. `ensure_record_office_access()` - 185 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `create_ath_payment()` --uses--> `ATHPaymentCreate`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/accounts/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (210 total, 88 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (34): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+26 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (61): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest, CategoryOverviewStat (+53 more)

### Community 2 - "excel_import.py"
Cohesion: 0.10
Nodes (29): SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data() (+21 more)

### Community 3 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.08
Nodes (25): QuotaExceededException, handle_conversational_lr_booking(), validate_and_update_draft(), validate_eway_bill_number(), confirm_lr_draft(), ConfirmLRDraftRequest, anyio_backend(), test_atomic_database_idempotency_record_created() (+17 more)

### Community 4 - "trip_service.py"
Cohesion: 0.12
Nodes (42): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseResponse, Config (+34 more)

### Community 5 - "accounting.py"
Cohesion: 0.07
Nodes (75): ensure_record_office_access(), resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+67 more)

### Community 6 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.07
Nodes (40): _build_job_response(), JobCreate, JobUpdate, LRCreate, LRUpdate, create_job(), create_lr(), get_all_jobs() (+32 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.13
Nodes (49): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+41 more)

### Community 8 - "opening_balance_service.py"
Cohesion: 0.10
Nodes (49): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+41 more)

### Community 9 - "ai/router.py"
Cohesion: 0.03
Nodes (65): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), build_system_prompt(), format_page_registry_entry() (+57 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (31): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+23 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (77): AppException, CompanyVehicleCreate, DriverCreate, MarketVehicleCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants() (+69 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (82): check_entitlement_limit(), is_admin_user(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+74 more)

### Community 13 - "ensure_record_office_access"
Cohesion: 0.09
Nodes (56): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type() (+48 more)

### Community 14 - "profile/service.py"
Cohesion: 0.14
Nodes (25): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+17 more)

### Community 15 - "AsyncSession"
Cohesion: 0.12
Nodes (27): check_series(), create_series_category(), create_series_master(), create_staff_recipient(), delete_role(), delete_series_category(), delete_series_master(), get_activity_filters() (+19 more)

### Community 16 - "GstPanClient"
Cohesion: 0.13
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.07
Nodes (15): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, _calculate_loading_slip_total() (+7 more)

### Community 18 - "test_gps_tracking.py"
Cohesion: 0.05
Nodes (67): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse (+59 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.09
Nodes (40): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+32 more)

### Community 20 - "test_branch_job_import.py"
Cohesion: 0.15
Nodes (12): list_consignees(), list_consigners(), import_jobs_from_excel(), _normalize_header(), _parse_date(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch() (+4 more)

### Community 21 - "re"
Cohesion: 0.04
Nodes (39): build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), clean_party_name(), extract_booking_entities_via_llm() (+31 more)

### Community 22 - "Branch"
Cohesion: 0.14
Nodes (40): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+32 more)

### Community 23 - "ForbiddenException"
Cohesion: 0.05
Nodes (49): get_effective_role(), _matches_permission(), require_permission(), _check_permission(), build_user_navigation(), ForbiddenException, require_accounts_permission(), _check() (+41 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (41): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+33 more)

### Community 25 - "SeriesMaster"
Cohesion: 0.12
Nodes (16): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _resolve_or_create_location(), test_resolve_location_autocreate_when_missing(), test_resolve_location_city_state_pincode(), create_sample_lr_excel() (+8 more)

### Community 26 - "apiClient"
Cohesion: 0.04
Nodes (170): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+162 more)

### Community 27 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (73): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+65 more)

### Community 28 - "statements/service.py"
Cohesion: 0.07
Nodes (61): derive_financial_year(), list_billing_client_ledgers(), list_company_bank_account_ledgers(), list_duties_and_taxes_ledgers(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv() (+53 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (30): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+22 more)

### Community 30 - "errors.py"
Cohesion: 0.07
Nodes (19): DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, TenantInactiveException, TenantNotFoundException, ValidationException, generate_tenant_id() (+11 more)

### Community 31 - "LRStatus"
Cohesion: 0.12
Nodes (16): create_pod_record(), parse_iso_or_utc(), record_tracking_ping(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), verify_pod_record(), LRStatus (+8 more)

### Community 32 - "control/service.py"
Cohesion: 0.08
Nodes (40): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+32 more)

### Community 33 - "settings/service.py"
Cohesion: 0.09
Nodes (30): delete_staff_recipient(), update_staff_recipient(), create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category() (+22 more)

### Community 34 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 35 - "fastag_import/router.py"
Cohesion: 0.14
Nodes (29): approve_reimbursement_claim(), _do(), create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs() (+21 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (73): _deserialize_auth_user(), _deser_role(), Entitlement, Plan, PlatformAdmin, Tenant, WebhookEvent, get_authorized_navigation_catalog() (+65 more)

### Community 38 - "transport/models.py"
Cohesion: 0.05
Nodes (83): BTHPaymentCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoucherCreate, calculate_account_balance() (+75 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.13
Nodes (35): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse, DLLookupResponse (+27 more)

### Community 40 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (139): FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem (+131 more)

### Community 42 - "auth/dependencies.py"
Cohesion: 0.07
Nodes (34): get_current_company_admin(), get_current_office(), get_current_user(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get() (+26 more)

### Community 43 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 44 - "accounting.py"
Cohesion: 0.13
Nodes (30): _allocate_fastag_claim_number(), apply_review_decisions(), approve_reimbursement_claim(), _build_employee_or_driver_credit_lines(), create_manual_claim_for_row(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account() (+22 more)

### Community 45 - "statements/router.py"
Cohesion: 0.23
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 46 - "misc/service.py"
Cohesion: 0.05
Nodes (75): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+67 more)

### Community 47 - "button.tsx"
Cohesion: 0.03
Nodes (83): ApiCenterData, TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData, FastagWalletTxn (+75 more)

### Community 49 - "settings/router.py"
Cohesion: 0.11
Nodes (40): get_permissions_schema(), create_role(), create_user(), get_permissions_schema_endpoint(), map_user_to_list_item(), update_email_settings(), update_role(), ActivityFiltersResponse (+32 more)

### Community 50 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (12): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+4 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (14): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance() (+6 more)

### Community 53 - "Any"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 54 - "payment-voucher/page.tsx"
Cohesion: 0.14
Nodes (12): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+4 more)

### Community 55 - "fleet/models.py"
Cohesion: 0.20
Nodes (8): update_tyre(), TyreUpdate, create_tyre(), list_tyres(), update_tyre(), FastagExpenseLine, TripAdvanceLine, TyreRecord

### Community 56 - "fastag_import/service.py"
Cohesion: 0.13
Nodes (22): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+14 more)

### Community 57 - "CompanyVehicle"
Cohesion: 0.03
Nodes (57): AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text() (+49 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.07
Nodes (39): fy_date_bounds(), normalize_financial_year(), update_document(), update_service(), update_vehicle_health(), RepairServiceUpdate, TruckPnLResponse, TruckPnLSummary (+31 more)

### Community 59 - "profile/router.py"
Cohesion: 0.16
Nodes (26): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+18 more)

### Community 60 - "transport/router.py"
Cohesion: 0.04
Nodes (100): resolve_office_scope(), ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response() (+92 more)

### Community 61 - "Any"
Cohesion: 0.18
Nodes (10): create_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report(), ArrivalReport, test_arrival_lr_options_and_auto_series() (+2 more)

### Community 62 - "get_hc_register"
Cohesion: 0.35
Nodes (8): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series()

### Community 63 - "Location"
Cohesion: 0.04
Nodes (54): get_active_lr_draft(), ChatMessage, ChatRequest, Consignee, Consigner, anyio_backend(), setup_test_tms_db(), test_active_draft_destination_slot_filling() (+46 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "settings/roles/page.tsx"
Cohesion: 0.20
Nodes (9): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+1 more)

### Community 67 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (42): ContraVoucherCreate, AdminSetting, DriverSettlement, FastagAuditLog, FastagImportRow, FastagPayerAlias, FastagVehicleAlias, GroupNature (+34 more)

### Community 68 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "parser.py"
Cohesion: 0.24
Nodes (20): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+12 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "auth.ts"
Cohesion: 0.03
Nodes (129): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchData, CompanySettingData, LedgerEntry (+121 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (96): IssuingOfficesPage(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ProfileBranchRedirect(), ActivityLog (+88 more)

### Community 74 - "update_api_center"
Cohesion: 0.31
Nodes (10): sanitize_ft_base_url(), update_api_center(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+2 more)

### Community 75 - "EmailSetting"
Cohesion: 0.14
Nodes (10): update_branch_details(), update_email(), update_user_account(), BranchUpdate, EmailSettingUpdate, get_email_setting(), update_branch(), update_email_setting() (+2 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "fastag_import/schemas.py"
Cohesion: 0.23
Nodes (16): FastagClaimRejectRequest, FastagClaimRepayRequest, FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse (+8 more)

### Community 83 - "StructuredCard"
Cohesion: 0.06
Nodes (45): get_user_assigned_office_ids(), clear_chat_session(), stream_chat_with_copilot(), upload_and_extract_document(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+37 more)

### Community 84 - "transport-invoice/page.tsx"
Cohesion: 0.20
Nodes (8): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_internal_wa_api.py"
Cohesion: 0.11
Nodes (13): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), _make_service_token(), test_admin_and_employee_scoped_endpoints() (+5 more)

### Community 88 - "fastag-import-workspace.tsx"
Cohesion: 0.19
Nodes (17): FastagImportPage(), FastagImportPageInner(), FastagImportReportsPanel(), ReportsPanelProps, toPlainError(), FastagImportWorkspace(), getRowPlateKey(), MAPPING_FIELDS (+9 more)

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
Cohesion: 0.50
Nodes (3): create_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "test_performance_optimizations.py"
Cohesion: 0.24
Nodes (16): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+8 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "CompanySetting"
Cohesion: 0.22
Nodes (6): update_company(), CompanySettingUpdate, update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

### Community 100 - "ai/schemas.py"
Cohesion: 0.18
Nodes (10): _build_hc_idempotent_response(), _build_job_idempotent_response(), _build_lr_idempotent_response(), get_ai_status(), get_context_suggestions(), AIStatusResponse, ContextSuggestionResponse, HireChallanConfirmationResponse (+2 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "test_consignee_consigner_location.py"
Cohesion: 0.20
Nodes (12): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee() (+4 more)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.20
Nodes (12): get_gsp_provider(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn() (+4 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 143 - "DataTable"
Cohesion: 0.04
Nodes (141): VoucherRecord, BranchItem, EInvoiceRecord, TaxpayerDetails, EmployeeRecord, defaultInitialValues, EmployeeRecord, FleetDoc (+133 more)

### Community 178 - "TripAdvanceResponse"
Cohesion: 0.36
Nodes (8): TripAdvanceResponse, Config, get_trip_advance(), list_trip_advances(), serialize_trip_advance(), settle_trip_advance(), _trip_advance_load_options(), update_trip_advance()

### Community 181 - "lr-status-drawer.tsx"
Cohesion: 0.27
Nodes (7): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawer(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 182 - "hire-challan/page.tsx"
Cohesion: 0.07
Nodes (29): EInvoiceResponse, VoucherRecord, CompanyVehicleRecord, CompanyVehiclesPageProps, DriverOption, OwnerOption, BranchOption, ChargeHeadOption (+21 more)

### Community 183 - "fastag-ledger/page.tsx"
Cohesion: 0.25
Nodes (7): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem

### Community 184 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (47): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+39 more)

### Community 185 - "matcher.py"
Cohesion: 0.26
Nodes (4): build_dedup_key(), compute_fallback_hash(), match_batch_rows(), normalize_payer_pattern()

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 195 - "get_group_company_ledger"
Cohesion: 0.22
Nodes (5): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), list_group_companies(), GroupCompany

### Community 196 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.15
Nodes (7): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 198 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 200 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.22
Nodes (17): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense(), update_fastag_expense() (+9 more)

### Community 203 - "LR"
Cohesion: 0.17
Nodes (22): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+14 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "Voucher"
Cohesion: 0.06
Nodes (47): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, TransportInvoiceCreate, VoidVoucherRequest (+39 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1919 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **88 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `excel_import.py`, `test_ai_phase3_lr_creation.py`, `accounting.py`, `test_ai_phase3_lr_creation.py`, `fleet/router.py`, `opening_balance_service.py`, `ai/router.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `profile/service.py`, `AsyncSession`, `field_validator`, `test_issuing_office_system.py`, `test_branch_job_import.py`, `re`, `ForbiddenException`, `SeriesMaster`, `tenant_db/models.py`, `statements/service.py`, `home/service.py`, `LRStatus`, `control/service.py`, `settings/service.py`, `fastag_import/router.py`, `Tenant`, `transport/models.py`, `fastag-import-workspace.tsx`, `auth/dependencies.py`, `statements/router.py`, `misc/service.py`, `settings/router.py`, `fleet/models.py`, `CompanyVehicle`, `fleet/service.py`, `profile/router.py`, `transport/router.py`, `Any`, `get_hc_register`, `Location`, `test_clean_hq_provisioning_and_no_null_rows`, `test_profile_and_notifications_resilience.py`, `tenant_db/models.py`, `test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard`, `update_api_center`, `EmailSetting`, `LR`, `discard_active_lr_draft`, `fastag_import/schemas.py`, `StructuredCard`, `test_internal_wa_api.py`, `Voucher`, `test_performance_optimizations.py`, `CompanySetting`, `test_consignee_consigner_location.py`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 653 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 653 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.040825285338015806 - nodes in this community are weakly interconnected._
- **Why does `User` connect `fleet/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `test_ai_phase3_lr_creation.py`, `accounting.py`, `test_ai_phase3_lr_creation.py`, `ai/router.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `profile/service.py`, `AsyncSession`, `test_issuing_office_system.py`, `test_branch_job_import.py`, `re`, `Branch`, `ForbiddenException`, `SeriesMaster`, `tenant_db/models.py`, `statements/service.py`, `control/service.py`, `settings/service.py`, `fastag_import/router.py`, `Tenant`, `transport/models.py`, `fastag-import-workspace.tsx`, `auth/dependencies.py`, `accounting.py`, `statements/router.py`, `settings/router.py`, `fleet/models.py`, `fastag_import/service.py`, `CompanyVehicle`, `fleet/service.py`, `profile/router.py`, `transport/router.py`, `get_hc_register`, `Location`, `test_clean_hq_provisioning_and_no_null_rows`, `tenant_db/models.py`, `parser.py`, `update_api_center`, `EmailSetting`, `LR`, `discard_active_lr_draft`, `fastag_import/schemas.py`, `StructuredCard`, `test_internal_wa_api.py`, `test_performance_optimizations.py`, `CompanySetting`, `ai/schemas.py`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 633 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 633 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05864197530864197 - nodes in this community are weakly interconnected._
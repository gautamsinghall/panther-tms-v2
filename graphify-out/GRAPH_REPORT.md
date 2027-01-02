# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 510 files · ~902,837 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6017 nodes · 27095 edges · 200 communities (110 shown, 90 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3963 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `27026d50`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- tools.py
- settings/service.py
- ai/router.py
- trip_service.py
- typing
- session
- misc/service.py
- Plan
- route-lanes-selector.tsx
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- resolve_office_scope
- get_company_setting
- LR
- GstPanClient
- field_validator
- transport/service.py
- test_issuing_office_system.py
- transport/router.py
- accounts/schemas.py
- tenant_db/models.py
- internal_wa/router.py
- general/schemas.py
- formatDate
- general-invoice/page.tsx
- BillingClient
- Location
- home/service.py
- fleet/service.py
- AsyncSession
- typing
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/schemas.py
- tracking/fastag/page.tsx
- TestFASTagTracking
- accounts/service.py
- fastag-import-workspace.tsx
- rag.py
- consignment-360/page.tsx
- fastag_expense_service.py
- Tenant
- _run_safe
- test_series_master_all_vouchers.py
- job_draft_service.py
- PageHeader
- normal-purchase/page.tsx
- statements/service.py
- ensure_record_office_access
- CompanyBankAccount
- FreightTigerClient
- daybook/page.tsx
- test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split
- test_clean_hq_provisioning_and_no_null_rows
- email_service.py
- test_branch_job_import.py
- errors.py
- cached_tenant_call
- calculate_monthly_pnl
- accounting.py
- test_company_nature.py
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- parser.py
- fastag_import/service.py
- Client Component Flow (2)
- trial-balance/page.tsx
- Client Component Flow (3)
- test_ai_real_postgres_redis.py
- fleet/router.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- auth.ts
- gps-tracking-map.tsx
- DataTable
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- fastag-import-workspace.tsx
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- state-select.tsx
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- GSPProviderInterface
- Docker Compose.Yml Component Flow (8)
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- Multi-Tenant Auth & Permissions (9)
- fastag_import/schemas.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- test_ai_perfect_tms_enhancements.py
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
- matcher.py
- journal-voucher/page.tsx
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
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- FastagWalletTransaction
- resolve_freight_tiger_token
- main.py
- Account
- test_live_api.py
- generate_irn
- Any
- test_activity_audit_log_system.py
- test_performance_optimizations.py
- User
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `User` - 754 edges
2. `Branch` - 741 edges
3. `Tenant` - 286 edges
4. `apiClient()` - 243 edges
5. `PageHeader()` - 228 edges
6. `resolve_office_scope()` - 218 edges
7. `AppException` - 213 edges
8. `react` - 212 edges
9. `Button` - 185 edges
10. `ensure_record_office_access()` - 174 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `fastag_db()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_fastag_import_e2e.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (200 total, 90 thin omitted)

### Community 0 - "react"
Cohesion: 0.04
Nodes (85): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, LRSummary, SIMTrackingPage(), SIMTripRecord (+77 more)

### Community 1 - "tools.py"
Cohesion: 0.06
Nodes (46): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), _filter_history_for_office(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+38 more)

### Community 2 - "settings/service.py"
Cohesion: 0.12
Nodes (20): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+12 more)

### Community 3 - "ai/router.py"
Cohesion: 0.04
Nodes (50): is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_valid_location_name(), is_valid_party_name(), extract_claim_tokens(), find_ungrounded_claims() (+42 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (53): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+45 more)

### Community 5 - "typing"
Cohesion: 0.05
Nodes (51): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+43 more)

### Community 6 - "session"
Cohesion: 0.12
Nodes (16): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _resolve_or_create_location(), test_resolve_location_autocreate_when_missing(), test_resolve_location_city_state_pincode(), create_sample_lr_excel() (+8 more)

### Community 7 - "misc/service.py"
Cohesion: 0.06
Nodes (77): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+69 more)

### Community 8 - "Plan"
Cohesion: 0.06
Nodes (35): QuotaExceededException, handle_conversational_lr_booking(), is_cancel_intent(), is_instructional_inquiry(), is_lr_booking_intent(), parse_lr_entities_from_text(), validate_and_update_draft(), validate_eway_bill_number() (+27 more)

### Community 9 - "route-lanes-selector.tsx"
Cohesion: 0.31
Nodes (7): formatLocationLabel(), LocationApiRow, RouteLanePayload, RouteLanesSelector(), RouteLanesSelectorProps, toSelectOption(), SearchableSelectOption

### Community 10 - "transport_reports/service.py"
Cohesion: 0.14
Nodes (27): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+19 more)

### Community 11 - "reports/service.py"
Cohesion: 0.09
Nodes (55): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse, BankReconClearRequest (+47 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (71): check_entitlement_limit(), is_admin_user(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+63 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.08
Nodes (48): resolve_office_scope(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+40 more)

### Community 14 - "get_company_setting"
Cohesion: 0.12
Nodes (34): get_gst_pan_client(), get_rc_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+26 more)

### Community 15 - "LR"
Cohesion: 0.08
Nodes (30): ArrivalReportCreate, ArrivalReportUpdate, create_arrival_report(), create_hire_challan(), create_vehicle_owner(), delete_arrival_report(), get_all_arrival_reports(), get_all_hire_challans() (+22 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.09
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/service.py"
Cohesion: 0.04
Nodes (83): AppException, create_series_category(), delete_series_category(), LoadingSlipCreate, OwnTruckChallanCloseRequest, add_sim_trip_comment(), _allocate_otc_number(), _build_search_variants() (+75 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.10
Nodes (37): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+29 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (116): ResourceNotFoundException, get_email_setting(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response() (+108 more)

### Community 21 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (61): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem (+53 more)

### Community 22 - "tenant_db/models.py"
Cohesion: 0.06
Nodes (37): cancel_irn(), get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher() (+29 more)

### Community 23 - "internal_wa/router.py"
Cohesion: 0.15
Nodes (11): get_wa_acting_office(), resolve_wa_office_ids(), get_driver_own_trips(), get_loading_slips_by_date(), get_lr_count(), get_pending_pods(), get_user_context(), list_tenant_users_for_linking() (+3 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.04
Nodes (74): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+66 more)

### Community 25 - "formatDate"
Cohesion: 0.05
Nodes (82): FleetDoc, FleetDocumentsPage(), DriverLedgerReportPage(), DriverSettlementPage(), DrCrRow, FastagExpenseContent(), FastagExpensePage(), RepairServicePage() (+74 more)

### Community 26 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 27 - "BillingClient"
Cohesion: 0.06
Nodes (47): VehicleTypeCreate, VehicleTypeUpdate, create_vehicle_type(), list_vehicle_types(), _build_job_response(), JobCreate, JobUpdate, LRCreate (+39 more)

### Community 28 - "Location"
Cohesion: 0.04
Nodes (49): _deser_role(), compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number(), parse_hc_entities_from_text() (+41 more)

### Community 29 - "home/service.py"
Cohesion: 0.09
Nodes (38): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+30 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.07
Nodes (42): create_document(), get_vehicle_health(), update_document(), update_service(), update_vehicle_health(), CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate (+34 more)

### Community 31 - "AsyncSession"
Cohesion: 0.10
Nodes (31): check_series(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+23 more)

### Community 32 - "typing"
Cohesion: 0.04
Nodes (43): _deserialize_auth_user(), get_current_office(), get_current_user(), _serialize_auth_user(), build_user_navigation(), PlatformAdmin, initialize_tenant_schema_and_admin(), get_tenant_session_maker() (+35 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.05
Nodes (75): RouteLaneItem, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate, DriverResponse (+67 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.07
Nodes (37): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_contra_voucher(), create_journal_voucher(), get_account_by_code(), preview_journal_voucher() (+29 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (48): fy_date_bounds(), CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate (+40 more)

### Community 36 - "tracking/fastag/page.tsx"
Cohesion: 0.04
Nodes (57): FastagTripSummary, LRSummary, computePathDistanceKm(), FastagMap(), FastagMapProps, geocodeCache, getHaversineDistanceKm(), MARKER_COLORS (+49 more)

### Community 37 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (12): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), create_manual_fastag_trip() (+4 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (65): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate, _assert_voucher_balanced(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment() (+57 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.10
Nodes (46): change_user_password(), create_new_branch(), test_dl(), test_ewb(), test_gst(), test_pan(), test_rc(), test_wheelseye() (+38 more)

### Community 40 - "rag.py"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (141): CreditDebitNotesPage(), JournalVouchersPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem (+133 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.20
Nodes (16): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+8 more)

### Community 43 - "Tenant"
Cohesion: 0.04
Nodes (73): Entitlement, Plan, Tenant, get_authorized_navigation_catalog(), get_ai_tenant_db(), classify_operational_intent(), execute_lr_tool(), execute_tracking_tool() (+65 more)

### Community 44 - "_run_safe"
Cohesion: 0.23
Nodes (17): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+9 more)

### Community 45 - "test_series_master_all_vouchers.py"
Cohesion: 0.17
Nodes (18): _load_accs(), SeriesMasterCreate, SeriesMasterUpdate, create_series_master(), delete_series_master(), update_series_master(), SeriesMaster, test_session() (+10 more)

### Community 46 - "job_draft_service.py"
Cohesion: 0.06
Nodes (22): build_job_preview_card(), handle_conversational_job_booking(), is_job_cancel_intent(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), extract_booking_entities_via_llm() (+14 more)

### Community 47 - "PageHeader"
Cohesion: 0.02
Nodes (167): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, CompanyVehicleOption, FastagLedgerPage(), GroupInPrimaryOption, LedgerStatementResponse (+159 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (57): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+49 more)

### Community 49 - "statements/service.py"
Cohesion: 0.15
Nodes (31): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+23 more)

### Community 50 - "ensure_record_office_access"
Cohesion: 0.05
Nodes (117): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+109 more)

### Community 51 - "CompanyBankAccount"
Cohesion: 0.16
Nodes (16): CompanyBankAccountCreate, CompanyBankAccountResponse, create_company_bank_account(), get_company_bank_account(), get_contra_eligible_accounts(), get_default_bank_account_for_office(), list_company_bank_accounts(), lookup_ifsc() (+8 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.08
Nodes (5): detect_telecom_operator(), FreightTigerClient, SimWalletTransaction, TestSIMTrackingFreightTiger, TestSIMTrackingWallet

### Community 53 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 54 - "test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split"
Cohesion: 0.32
Nodes (3): test_gta_rcm_transport_invoice(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_transport_invoice_routes_tariff_fields_via_charge_head_accounts()

### Community 55 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 56 - "email_service.py"
Cohesion: 0.19
Nodes (4): send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 57 - "test_branch_job_import.py"
Cohesion: 0.17
Nodes (10): import_jobs_from_excel(), _normalize_header(), _parse_date(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates(), test_job_import_date_and_numeric_exceptions() (+2 more)

### Community 58 - "errors.py"
Cohesion: 0.19
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 59 - "cached_tenant_call"
Cohesion: 0.22
Nodes (18): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+10 more)

### Community 61 - "accounting.py"
Cohesion: 0.17
Nodes (17): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+9 more)

### Community 62 - "test_company_nature.py"
Cohesion: 0.18
Nodes (4): CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 63 - "ChatMessage"
Cohesion: 0.04
Nodes (58): is_valid_indian_vehicle(), validate_indian_gstin(), anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), chat_with_copilot(), filter_nav_suggestions() (+50 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 67 - "parser.py"
Cohesion: 0.29
Nodes (16): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+8 more)

### Community 68 - "fastag_import/service.py"
Cohesion: 0.12
Nodes (26): StatementParseResult, _do(), _do(), _do(), _do(), _do(), _do(), _do() (+18 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.16
Nodes (8): flatten_rc_payload(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope(), test_verify_rc_respects_explicit_failure_and_electric_norms()

### Community 72 - "test_ai_real_postgres_redis.py"
Cohesion: 0.05
Nodes (29): AIDraft, AIDraftStore, clear_chat_session(), confirm_hire_challan_draft(), confirm_job_draft(), ConfirmHireChallanDraftRequest, ConfirmJobDraftRequest, AIOperationIdempotency (+21 more)

### Community 75 - "fleet/router.py"
Cohesion: 0.09
Nodes (54): create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response(), delete_document() (+46 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "auth.ts"
Cohesion: 0.02
Nodes (159): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BillingClientRecord, BranchRecord, ChargeHeadRecord (+151 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.09
Nodes (27): metadata, RootLayout(), viewport, buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute() (+19 more)

### Community 80 - "DataTable"
Cohesion: 0.04
Nodes (168): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillingClientItem (+160 more)

### Community 83 - "fastag-import-workspace.tsx"
Cohesion: 0.16
Nodes (17): FastagImportPage(), FastagImportPageInner(), FastagImportReportsPanel(), ReportsPanelProps, FastagImportWorkspace(), getRowPlateKey(), MAPPING_FIELDS, rowHasNonVehicleQuestion() (+9 more)

### Community 84 - "settings/router.py"
Cohesion: 0.07
Nodes (59): get_permissions_schema(), create_role(), list_roles(), map_user_to_list_item(), update_email_settings(), update_role(), update_series_category(), update_staff_recipient() (+51 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "master-ledger-workspace.tsx"
Cohesion: 0.10
Nodes (22): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+14 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "GSPProviderInterface"
Cohesion: 0.14
Nodes (3): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.13
Nodes (8): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db(), test_direct_upload_without_issuer_account_records_dr_only(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "fastag_import/schemas.py"
Cohesion: 0.18
Nodes (16): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+8 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (43): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, build_system_prompt() (+35 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "matcher.py"
Cohesion: 0.31
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 143 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 182 - "FastagWalletTransaction"
Cohesion: 0.67
Nodes (3): get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office()

### Community 183 - "resolve_freight_tiger_token"
Cohesion: 0.38
Nodes (4): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_api_center_setting(), update_api_center_setting()

### Community 184 - "main.py"
Cohesion: 0.04
Nodes (22): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud() (+14 more)

### Community 185 - "Account"
Cohesion: 0.05
Nodes (79): derive_financial_year(), normalize_financial_year(), _as_utc_dt(), create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds() (+71 more)

### Community 186 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 188 - "generate_irn"
Cohesion: 0.43
Nodes (4): generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "test_activity_audit_log_system.py"
Cohesion: 0.07
Nodes (37): get_current_company_admin(), get_effective_role(), _matches_permission(), require_any_permission(), _check_any(), require_permission(), _check_permission(), ForbiddenException (+29 more)

### Community 192 - "test_performance_optimizations.py"
Cohesion: 0.24
Nodes (11): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+3 more)

### Community 194 - "User"
Cohesion: 0.14
Nodes (42): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+34 more)

### Community 216 - "get_voucher_by_id"
Cohesion: 0.08
Nodes (35): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), e2e_session() (+27 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1955 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **90 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `User` to `tools.py`, `settings/service.py`, `ai/router.py`, `typing`, `session`, `misc/service.py`, `Plan`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `LR`, `transport/service.py`, `test_issuing_office_system.py`, `transport/router.py`, `accounts/schemas.py`, `tenant_db/models.py`, `internal_wa/router.py`, `general/schemas.py`, `BillingClient`, `Location`, `home/service.py`, `fleet/service.py`, `AsyncSession`, `typing`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `Tenant`, `_run_safe`, `test_series_master_all_vouchers.py`, `job_draft_service.py`, `ensure_record_office_access`, `CompanyBankAccount`, `FastagWalletTransaction`, `test_clean_hq_provisioning_and_no_null_rows`, `test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split`, `Account`, `test_branch_job_import.py`, `cached_tenant_call`, `generate_irn`, `calculate_monthly_pnl`, `test_company_nature.py`, `test_activity_audit_log_system.py`, `test_performance_optimizations.py`, `ChatMessage`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `settings/router.py`, `get_voucher_by_id`, `fastag_import/schemas.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 647 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 647 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.0413637937002423 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `tools.py`, `ai/router.py`, `typing`, `session`, `Plan`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `LR`, `test_issuing_office_system.py`, `tenant_db/models.py`, `internal_wa/router.py`, `general/schemas.py`, `BillingClient`, `Location`, `home/service.py`, `fleet/service.py`, `AsyncSession`, `typing`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `Tenant`, `_run_safe`, `job_draft_service.py`, `ensure_record_office_access`, `CompanyBankAccount`, `test_clean_hq_provisioning_and_no_null_rows`, `Account`, `test_branch_job_import.py`, `cached_tenant_call`, `generate_irn`, `accounting.py`, `ChatMessage`, `test_performance_optimizations.py`, `test_activity_audit_log_system.py`, `User`, `fastag_import/service.py`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `settings/router.py`, `fastag_import/schemas.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 627 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 627 INFERRED edges - model-reasoned connections that need verification._
- **Should `tools.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0581140350877193 - nodes in this community are weakly interconnected._
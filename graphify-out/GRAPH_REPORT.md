# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 505 files · ~891,637 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5939 nodes · 26567 edges · 203 communities (116 shown, 87 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3719 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3e00fab1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- LRStatus
- get_account_by_code
- session
- lr_draft_service.py
- trip_service.py
- ensure_record_office_access
- create_lr
- fleet/router.py
- lr_draft_service.py
- Any
- transport_reports/service.py
- statements/service.py
- accounts/router.py
- statements/router.py
- profile/service.py
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- transport/router.py
- get_api_center_setting
- settings/service.py
- ForbiddenException
- general/schemas.py
- test_gps_tracking.py
- main.py
- general/service.py
- tenant_db/models.py
- home/service.py
- test_performance_optimizations.py
- test_transport_invoice_voucher_e2e.py
- control/service.py
- balance-sheet/page.tsx
- io
- fleet/service.py
- package.json
- Tenant
- Voucher
- fastag-import-workspace.tsx
- fastag_import/schemas.py
- consignment-360/page.tsx
- resolve_office_scope
- PantherKnowledgeEngine
- fastag_import/service.py
- .__init__
- misc/service.py
- PageHeader
- receipt-voucher/page.tsx
- Account
- transport/schemas.py
- list_vendors
- FreightTigerClient
- formatDate
- hire-challan/page.tsx
- StaffEmailRecipient
- AsyncSession
- bank-reconciliation/page.tsx
- fleet/schemas.py
- trial-balance/page.tsx
- create_purchase_bill
- get_group_company_ledger
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- route-lanes-selector.tsx
- ai/router.py
- accounting.py
- Client Component Flow (2)
- BranchUpdate
- Client Component Flow (3)
- update_admin_settings
- cn
- DriverSettlementResponse
- create_consignee
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- lr-booking/page.tsx
- gps-tracking-map.tsx
- auth/dependencies.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- ai/router.py
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- email_service.py
- auth.ts
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard
- Docker Compose.Yml Component Flow (7)
- update_email_settings
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- get_permissions_schema
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- seed_tally_chart_of_accounts_for_office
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
- list_unassigned_billing_clients
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- TestFASTagTracking
- next
- tailwindcss
- Any
- test_issuing_office_system.py
- fastag_import/router.py
- matcher.py
- theme-context.tsx
- scripts
- fastag_expense_service.py
- User
- Consigner
- tenancy.py
- test_transport_invoice_voucher_e2e.py

## God Nodes (most connected - your core abstractions)
1. `User` - 748 edges
2. `Branch` - 686 edges
3. `Tenant` - 283 edges
4. `apiClient()` - 240 edges
5. `PageHeader()` - 227 edges
6. `resolve_office_scope()` - 216 edges
7. `react` - 209 edges
8. `AppException` - 207 edges
9. `Button` - 181 edges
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
- `update_contra_voucher()` --uses--> `ContraVoucherCreate`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/accounts/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (203 total, 87 thin omitted)

### Community 0 - "LRStatus"
Cohesion: 0.08
Nodes (21): auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), create_pod_record(), parse_iso_or_utc(), record_tracking_ping(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip() (+13 more)

### Community 1 - "get_account_by_code"
Cohesion: 0.16
Nodes (13): ContraVoucherCreate, create_contra_voucher(), get_account_by_code(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer() (+5 more)

### Community 2 - "session"
Cohesion: 0.05
Nodes (55): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+47 more)

### Community 3 - "lr_draft_service.py"
Cohesion: 0.05
Nodes (26): resolve_freight_tiger_token(), extract_booking_entities_via_llm(), _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key() (+18 more)

### Community 4 - "trip_service.py"
Cohesion: 0.11
Nodes (47): derive_financial_year(), LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseLineResponse (+39 more)

### Community 5 - "ensure_record_office_access"
Cohesion: 0.11
Nodes (57): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+49 more)

### Community 6 - "create_lr"
Cohesion: 0.07
Nodes (46): _build_job_response(), JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), get_all_jobs(), get_all_lrs() (+38 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.07
Nodes (65): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+57 more)

### Community 8 - "lr_draft_service.py"
Cohesion: 0.07
Nodes (22): clean_party_name(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_location_name(), is_valid_party_name(), parse_lr_entities_from_text(), resolve_or_create_consignee() (+14 more)

### Community 9 - "Any"
Cohesion: 0.09
Nodes (22): _build_search_variants(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), create_arrival_report(), _fmt_city(), _fmt_date(), _fmt_money() (+14 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (30): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+22 more)

### Community 11 - "statements/service.py"
Cohesion: 0.08
Nodes (57): normalize_financial_year(), list_staff_imprest_ledgers(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_fy_opening_snapshot() (+49 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.06
Nodes (70): check_entitlement_limit(), resolve_office_scope(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+62 more)

### Community 13 - "statements/router.py"
Cohesion: 0.13
Nodes (25): cached_tenant_call(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_profit_and_loss(), get_purchase_register() (+17 more)

### Community 14 - "profile/service.py"
Cohesion: 0.12
Nodes (36): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+28 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.04
Nodes (77): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail() (+69 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/service.py"
Cohesion: 0.07
Nodes (61): AppException, normalize_and_resolve_route_lanes(), LoadingSlipCreate, add_sim_trip_comment(), _allocate_otc_number(), _calculate_loading_slip_total(), cancel_own_truck_challan(), close_lr_workflow() (+53 more)

### Community 19 - "auth/router.py"
Cohesion: 0.10
Nodes (28): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+20 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (116): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+108 more)

### Community 21 - "get_api_center_setting"
Cohesion: 0.33
Nodes (9): sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection(), update_api_center_setting() (+1 more)

### Community 22 - "settings/service.py"
Cohesion: 0.12
Nodes (27): create_series_category(), create_user(), delete_role(), delete_series_category(), delete_series_master(), update_user(), SeriesCategoryCreate, UserCreate (+19 more)

### Community 23 - "ForbiddenException"
Cohesion: 0.07
Nodes (43): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), _check_permission(), ForbiddenException (+35 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (43): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerBase, ConsignerResponse (+35 more)

### Community 25 - "test_gps_tracking.py"
Cohesion: 0.10
Nodes (20): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+12 more)

### Community 26 - "main.py"
Cohesion: 0.05
Nodes (15): health_check(), root(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root() (+7 more)

### Community 27 - "general/service.py"
Cohesion: 0.09
Nodes (55): create_billing_client(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type(), delete_billing_client() (+47 more)

### Community 28 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (93): _as_utc_dt(), ensure_fastag_ledger_hierarchy(), _extract_vendor_voucher_tds(), get_master_ledger_summary(), list_billing_client_ledgers(), list_cash_account_ledgers(), list_combined_master_ledgers(), _party_ts() (+85 more)

### Community 29 - "home/service.py"
Cohesion: 0.10
Nodes (39): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+31 more)

### Community 30 - "test_performance_optimizations.py"
Cohesion: 0.15
Nodes (13): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+5 more)

### Community 31 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.25
Nodes (10): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_unbilled_and_invoice_register_reports() (+2 more)

### Community 32 - "control/service.py"
Cohesion: 0.08
Nodes (38): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+30 more)

### Community 33 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 34 - "io"
Cohesion: 0.23
Nodes (20): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+12 more)

### Community 35 - "fleet/service.py"
Cohesion: 0.08
Nodes (29): fy_date_bounds(), CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, create_document(), create_service(), create_tyre(), delete_document() (+21 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.03
Nodes (91): Entitlement, Plan, PlatformAdmin, Tenant, handle_conversational_lr_booking(), confirm_lr_draft(), get_active_lr_draft(), ConfirmLRDraftRequest (+83 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (74): get_or_create_party_account(), CompanyBankAccountResponse, VoucherCreate, _assert_voucher_balanced(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment() (+66 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.11
Nodes (30): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse, DLLookupResponse (+22 more)

### Community 40 - "fastag_import/schemas.py"
Cohesion: 0.22
Nodes (15): FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+7 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (144): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, CreditDebitNotesPage() (+136 more)

### Community 42 - "resolve_office_scope"
Cohesion: 0.14
Nodes (30): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+22 more)

### Community 43 - "PantherKnowledgeEngine"
Cohesion: 0.12
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 44 - "fastag_import/service.py"
Cohesion: 0.13
Nodes (22): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+14 more)

### Community 45 - ".__init__"
Cohesion: 0.19
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 46 - "misc/service.py"
Cohesion: 0.06
Nodes (75): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+67 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (148): FastagLedgerPage(), AccountsOverviewPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage() (+140 more)

### Community 48 - "receipt-voucher/page.tsx"
Cohesion: 0.17
Nodes (10): AccountOption, AllocationRow, BillAllocationItem, BillingClientOption, BranchOption, CompanyBankAccount, CompanySettingData, LedgerEntry (+2 more)

### Community 49 - "Account"
Cohesion: 0.08
Nodes (60): mark_bank_entry_cleared_endpoint(), mark_bank_entry_uncleared_endpoint(), trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption (+52 more)

### Community 50 - "transport/schemas.py"
Cohesion: 0.07
Nodes (53): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleCreate, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult (+45 more)

### Community 51 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (13): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip() (+5 more)

### Community 53 - "formatDate"
Cohesion: 0.04
Nodes (56): FastagImportPage(), FastagImportPageInner(), AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview() (+48 more)

### Community 54 - "hire-challan/page.tsx"
Cohesion: 0.04
Nodes (50): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+42 more)

### Community 55 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 56 - "AsyncSession"
Cohesion: 0.17
Nodes (16): check_series(), create_series_master(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), import_default_series_template(), initialize_standard_series() (+8 more)

### Community 57 - "bank-reconciliation/page.tsx"
Cohesion: 0.22
Nodes (6): BankReconAccountOption, BankReconAuditItem, BankReconciliationPage(), BankReconciliationResponse, BankReconTransaction, getSelectionStorageKey()

### Community 58 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (44): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput, RepairServiceBase (+36 more)

### Community 59 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 61 - "create_purchase_bill"
Cohesion: 0.11
Nodes (27): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense() (+19 more)

### Community 62 - "get_group_company_ledger"
Cohesion: 0.22
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), list_group_companies(), update_group_company(), GroupCompany

### Community 63 - "Location"
Cohesion: 0.04
Nodes (51): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, ChatMessage (+43 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "route-lanes-selector.tsx"
Cohesion: 0.31
Nodes (7): formatLocationLabel(), LocationApiRow, RouteLanePayload, RouteLanesSelector(), RouteLanesSelectorProps, toSelectOption(), SearchableSelectOption

### Community 67 - "ai/router.py"
Cohesion: 0.03
Nodes (55): QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text() (+47 more)

### Community 68 - "accounting.py"
Cohesion: 0.19
Nodes (16): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+8 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "update_admin_settings"
Cohesion: 0.32
Nodes (7): update_admin_settings(), update_series_category(), update_series_master(), SeriesCategoryUpdate, SeriesMasterUpdate, update_series_category(), update_series_master()

### Community 73 - "cn"
Cohesion: 0.04
Nodes (92): LoginPage(), PlanOption, PLANS, SignupPage(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+84 more)

### Community 74 - "DriverSettlementResponse"
Cohesion: 0.48
Nodes (7): DriverSettlementResponse, Config, _driver_settlement_load_options(), get_driver_settlement(), list_driver_settlements(), _serialize_driver_settlement(), void_driver_settlement()

### Community 75 - "create_consignee"
Cohesion: 0.28
Nodes (7): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "lr-booking/page.tsx"
Cohesion: 0.04
Nodes (60): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+52 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "auth/dependencies.py"
Cohesion: 0.06
Nodes (28): _deserialize_auth_user(), get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), initialize_tenant_schema_and_admin(), _cors_headers_for_request(), EntitlementLockedException (+20 more)

### Community 83 - "ai/router.py"
Cohesion: 0.03
Nodes (116): get_user_assigned_office_ids(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), is_cancel_intent() (+108 more)

### Community 84 - "settings/router.py"
Cohesion: 0.15
Nodes (31): create_role(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+23 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 88 - "auth.ts"
Cohesion: 0.02
Nodes (134): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+126 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.15
Nodes (7): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.25
Nodes (5): update_company(), CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.08
Nodes (20): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns() (+12 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 143 - "react"
Cohesion: 0.04
Nodes (173): BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem (+165 more)

### Community 181 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (11): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+3 more)

### Community 188 - "next"
Cohesion: 0.04
Nodes (45): Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption (+37 more)

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (5): BaseDraftBackend, InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 191 - "test_issuing_office_system.py"
Cohesion: 0.14
Nodes (15): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+7 more)

### Community 194 - "fastag_import/router.py"
Cohesion: 0.17
Nodes (20): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+12 more)

### Community 196 - "matcher.py"
Cohesion: 0.27
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 198 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 200 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (19): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+11 more)

### Community 205 - "User"
Cohesion: 0.13
Nodes (43): ensure_record_office_access(), resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+35 more)

### Community 206 - "Consigner"
Cohesion: 0.03
Nodes (52): _deser_role(), build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions() (+44 more)

### Community 211 - "tenancy.py"
Cohesion: 0.10
Nodes (13): TenantInactiveException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code() (+5 more)

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.09
Nodes (35): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), get_voucher_by_id() (+27 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1924 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **87 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `ensure_record_office_access` to `get_account_by_code`, `session`, `lr_draft_service.py`, `create_lr`, `fleet/router.py`, `lr_draft_service.py`, `Any`, `transport_reports/service.py`, `accounts/router.py`, `statements/router.py`, `profile/service.py`, `accounts/schemas.py`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `settings/service.py`, `ForbiddenException`, `tenant_db/models.py`, `home/service.py`, `test_performance_optimizations.py`, `test_transport_invoice_voucher_e2e.py`, `control/service.py`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/schemas.py`, `resolve_office_scope`, `misc/service.py`, `Account`, `StaffEmailRecipient`, `AsyncSession`, `create_purchase_bill`, `test_issuing_office_system.py`, `Location`, `fastag_import/router.py`, `ai/router.py`, `update_admin_settings`, `User`, `Consigner`, `auth/dependencies.py`, `ai/router.py`, `settings/router.py`, `email_service.py`, `test_transport_invoice_voucher_e2e.py`, `test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard`, `update_email_settings`, `test_company_nature.py`, `einvoicing/router.py`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 595 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 595 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `LRStatus` be split into smaller, more focused modules?**
  _Cohesion score 0.08095238095238096 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `session`, `lr_draft_service.py`, `ensure_record_office_access`, `create_lr`, `fleet/router.py`, `lr_draft_service.py`, `transport_reports/service.py`, `statements/service.py`, `accounts/router.py`, `statements/router.py`, `profile/service.py`, `accounts/schemas.py`, `auth/router.py`, `settings/service.py`, `ForbiddenException`, `tenant_db/models.py`, `home/service.py`, `test_performance_optimizations.py`, `control/service.py`, `io`, `Tenant`, `Voucher`, `fastag_import/schemas.py`, `resolve_office_scope`, `fastag_import/service.py`, `Account`, `StaffEmailRecipient`, `AsyncSession`, `test_issuing_office_system.py`, `Location`, `fastag_import/router.py`, `ai/router.py`, `accounting.py`, `update_admin_settings`, `User`, `Consigner`, `auth/dependencies.py`, `ai/router.py`, `settings/router.py`, `email_service.py`, `update_email_settings`, `test_company_nature.py`, `get_permissions_schema`, `einvoicing/router.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 575 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 575 INFERRED edges - model-reasoned connections that need verification._
- **Should `session` be split into smaller, more focused modules?**
  _Cohesion score 0.046618204804045514 - nodes in this community are weakly interconnected._
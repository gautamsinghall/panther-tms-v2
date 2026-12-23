# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 472 files · ~848,512 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5634 nodes · 24329 edges · 226 communities (111 shown, 115 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 2522 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cb11030e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- series_service.py
- test_ai_phase3_lr_creation.py
- tenant_db/models.py
- reports/service.py
- trip_service.py
- general/service.py
- tools.py
- fleet/router.py
- test_gps_tracking.py
- allocate_or_validate_voucher_number
- test_consignee_consigner_location.py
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
- apiClient
- hire-challan/page.tsx
- general/schemas.py
- daybook/page.tsx
- ensure_record_office_access
- accounts/schemas.py
- fleet/schemas.py
- home/service.py
- get_account_by_code
- control/service.py
- email_service.py
- AsyncSession
- Tenant
- typing
- test_series_master_all_vouchers.py
- accounts/service.py
- profile/schemas.py
- general-purchase/page.tsx
- transport-invoice/page.tsx
- dependencies.py
- TestFASTagTracking
- test_transport_invoice_voucher_e2e.py
- fastag-ledger/page.tsx
- update_api_center
- Badge
- normalize_financial_year
- settings/router.py
- package.json
- GSPProviderInterface
- FreightTigerClient
- TestSIMTrackingWallet
- einvoicing/router.py
- test_dl
- TripAdvanceResponse
- test_ai_real_postgres_redis.py
- fleet/service.py
- discard_active_lr_draft
- Branch
- test_contra_voucher_e2e.py
- lr-booking/page.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- get_current_office
- settings/service.py
- Client Component Flow (2)
- Client Component Flow (3)
- auth.ts
- Button
- Account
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
- get_group_company_ledger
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
- FastAPI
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
- general-invoice/page.tsx
- test_clean_hq_provisioning_and_no_null_rows
- Any
- theme-context.tsx
- LR
- toast-provider.tsx
- cached_tenant_call
- scripts
- tailwindcss
- update_existing_user
- fastag_expense_service.py
- transport_reports/service.py
- BranchUpdate
- test_live_api.py
- get_voucher_by_id
- list_vendors
- get_permissions_schema

## God Nodes (most connected - your core abstractions)
1. `User` - 684 edges
2. `Branch` - 467 edges
3. `Tenant` - 250 edges
4. `apiClient()` - 236 edges
5. `PageHeader()` - 221 edges
6. `resolve_office_scope()` - 204 edges
7. `react` - 199 edges
8. `Button` - 187 edges
9. `AppException` - 176 edges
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
- `test_fetch_live_eway_bill_validation_expiry_cancelled_and_mapping()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_eway_bill_fetch.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (226 total, 115 thin omitted)

### Community 0 - "series_service.py"
Cohesion: 0.11
Nodes (23): _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges(), get_real_voucher_usage() (+15 more)

### Community 1 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.04
Nodes (52): QuotaExceededException, compute_canonical_hash(), normalize_val(), clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text() (+44 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (60): _deser_role(), Entitlement, initialize_tenant_schema_and_admin(), seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), _ensure_office_settings_and_coa(), AdminSetting, CompanyVehicle (+52 more)

### Community 3 - "reports/service.py"
Cohesion: 0.09
Nodes (45): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+37 more)

### Community 4 - "trip_service.py"
Cohesion: 0.13
Nodes (38): DriverSettlementCreate, DriverSettlementPreviewResponse, LinkedAdvanceSummaryItem, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseLineResponse, Config (+30 more)

### Community 5 - "general/service.py"
Cohesion: 0.09
Nodes (55): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type() (+47 more)

### Community 6 - "tools.py"
Cohesion: 0.06
Nodes (43): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+35 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.14
Nodes (55): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+47 more)

### Community 8 - "test_gps_tracking.py"
Cohesion: 0.09
Nodes (20): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+12 more)

### Community 9 - "allocate_or_validate_voucher_number"
Cohesion: 0.13
Nodes (18): PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor(), test_hire_challan_transporter_settlement() (+10 more)

### Community 10 - "test_consignee_consigner_location.py"
Cohesion: 0.20
Nodes (12): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee() (+4 more)

### Community 11 - "transport/service.py"
Cohesion: 0.03
Nodes (110): BTHPaymentCreate, validate_and_update_hc_draft(), ArrivalReportCreate, CompanyVehicleUpdate, DriverCreate, HireChallanCreate, MarketVehicleCreate, OwnTruckChallanCloseRequest (+102 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (87): check_entitlement_limit(), is_admin_user(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+79 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.13
Nodes (30): create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+22 more)

### Community 14 - "get_company_setting"
Cohesion: 0.19
Nodes (26): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), get_branches(), get_company_setting() (+18 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (56): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+48 more)

### Community 16 - "GstPanClient"
Cohesion: 0.18
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/schemas.py"
Cohesion: 0.08
Nodes (46): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse, DriverUpdate (+38 more)

### Community 19 - "auth/router.py"
Cohesion: 0.11
Nodes (28): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+20 more)

### Community 20 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (38): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+30 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (32): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+24 more)

### Community 22 - "apiClient"
Cohesion: 0.04
Nodes (170): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+162 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.05
Nodes (47): ActivityLog, ActivityStats, FilterOptions, UserActivityLogPage(), FastagTripSummary, LRSummary, BranchOption, ChargeHeadOption (+39 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (41): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+33 more)

### Community 25 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 26 - "ensure_record_office_access"
Cohesion: 0.09
Nodes (71): ensure_record_office_access(), resolve_or_create_job_location(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+63 more)

### Community 27 - "accounts/schemas.py"
Cohesion: 0.10
Nodes (39): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest, CategoryOverviewStat (+31 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (43): CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, FastagExpenseBase, FastagExpenseLineInput, RepairServiceBase, RepairServiceResponse, Config (+35 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (33): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+25 more)

### Community 30 - "get_account_by_code"
Cohesion: 0.11
Nodes (19): JournalEntryLineCreate, JournalVoucherCreate, JournalVoucherReverseRequest, create_journal_voucher(), get_journal_adjustment_types_list(), post_draft_journal_voucher(), reverse_journal_voucher(), journal_session() (+11 more)

### Community 32 - "control/service.py"
Cohesion: 0.07
Nodes (40): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+32 more)

### Community 33 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 34 - "AsyncSession"
Cohesion: 0.17
Nodes (22): check_series(), create_series_master(), create_staff_recipient(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient(), get_activity_filters() (+14 more)

### Community 35 - "Tenant"
Cohesion: 0.04
Nodes (69): Plan, PlatformAdmin, Tenant, get_authorized_navigation_catalog(), call_llm(), get_active_lr_draft(), classify_operational_intent(), execute_lr_tool() (+61 more)

### Community 36 - "typing"
Cohesion: 0.03
Nodes (31): _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm(), _stream_nvidia() (+23 more)

### Community 37 - "test_series_master_all_vouchers.py"
Cohesion: 0.33
Nodes (10): update_series_master(), SeriesMasterCreate, SeriesMasterUpdate, create_series_master(), delete_series_master(), update_series_master(), test_delete_series_rules_used_and_automatic_replacement(), test_initialize_all_standard_series() (+2 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (47): ContraAccountItem, EligibleInvoiceItem, OpenBillItem, OpenInvoiceItem, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill() (+39 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.12
Nodes (28): test_ewb(), test_rc(), ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, CompanySettingResponse (+20 more)

### Community 40 - "general-purchase/page.tsx"
Cohesion: 0.04
Nodes (39): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+31 more)

### Community 41 - "transport-invoice/page.tsx"
Cohesion: 0.03
Nodes (108): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+100 more)

### Community 42 - "dependencies.py"
Cohesion: 0.10
Nodes (24): get_current_company_admin(), get_effective_role(), _matches_permission(), require_permission(), _check_permission(), ForbiddenException, require_accounts_permission(), _check() (+16 more)

### Community 43 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (10): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+2 more)

### Community 44 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.18
Nodes (13): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_receipt_against_invoice(), create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), void_voucher(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts() (+5 more)

### Community 45 - "fastag-ledger/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 46 - "update_api_center"
Cohesion: 0.29
Nodes (11): sanitize_ft_base_url(), test_wheelseye(), update_api_center(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting() (+3 more)

### Community 47 - "Badge"
Cohesion: 0.04
Nodes (50): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, BillingClientLedgerItem (+42 more)

### Community 48 - "normalize_financial_year"
Cohesion: 0.20
Nodes (12): fy_date_bounds(), normalize_financial_year(), DriverSettlementResponse, Config, get_company_vehicle_accounting_summary(), _driver_settlement_load_options(), get_driver_settlement(), list_driver_settlements() (+4 more)

### Community 49 - "settings/router.py"
Cohesion: 0.12
Nodes (36): create_role(), create_user(), list_roles(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse (+28 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.10
Nodes (8): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, create_sim_trip(), TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 53 - "TestSIMTrackingWallet"
Cohesion: 0.12
Nodes (4): resolve_freight_tiger_token(), check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 54 - "einvoicing/router.py"
Cohesion: 0.43
Nodes (4): generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 55 - "test_dl"
Cohesion: 0.24
Nodes (9): change_user_password(), test_dl(), test_pan(), ChangePasswordRequest, DLTestRequest, DLTestResponse, PANTestRequest, change_password() (+1 more)

### Community 56 - "TripAdvanceResponse"
Cohesion: 0.25
Nodes (11): TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripAdvanceUpdate, get_trip_advance(), serialize_trip_advance(), settle_trip_advance() (+3 more)

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (46): AIDraft, AIDraftStore, build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text() (+38 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.09
Nodes (32): CompanyVehicleAccountingCreate, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate (+24 more)

### Community 60 - "Branch"
Cohesion: 0.03
Nodes (106): generate_job_import_template(), generate_lr_import_template(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response() (+98 more)

### Community 61 - "test_contra_voucher_e2e.py"
Cohesion: 0.11
Nodes (21): ContraVoucherCreate, VoidVoucherRequest, create_contra_voucher(), get_account_by_code(), update_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal() (+13 more)

### Community 62 - "lr-booking/page.tsx"
Cohesion: 0.08
Nodes (25): LRRecord, SelectOption, SeriesRangeItem, STANDARD_VEHICLE_TYPES, ShipmentStatusPage(), ShipmentStatusRedirectContent(), LinkedJobData, LinkedJobSummaryCard() (+17 more)

### Community 63 - "ChatMessage"
Cohesion: 0.08
Nodes (40): chat_with_copilot(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft() (+32 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (106): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+98 more)

### Community 67 - "get_current_office"
Cohesion: 0.09
Nodes (20): _deserialize_auth_user(), get_current_office(), get_current_user(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get() (+12 more)

### Community 68 - "settings/service.py"
Cohesion: 0.10
Nodes (25): create_series_category(), update_staff_recipient(), SeriesCategoryCreate, StaffRecipientUpdate, create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category() (+17 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "auth.ts"
Cohesion: 0.03
Nodes (126): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), AuditLogItem, CarryForwardPreview (+118 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (103): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, TaxCounterData, TaxTransactionItem, ApiCenterData (+95 more)

### Community 75 - "Account"
Cohesion: 0.08
Nodes (55): derive_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_opening_balance_details(), get_or_create_fy_config() (+47 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.23
Nodes (11): get_activity_filters(), query_activity_logs(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility(), test_log_activity_sanitizes_zero_and_invalid_offices(), test_log_activity_with_complex_json_and_model_preservation() (+3 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.32
Nodes (3): get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office()

### Community 83 - "ai/router.py"
Cohesion: 0.03
Nodes (72): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), build_system_prompt() (+64 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 88 - "get_group_company_ledger"
Cohesion: 0.22
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), list_group_companies(), update_group_company(), GroupCompany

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
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.06
Nodes (26): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+18 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "FastAPI"
Cohesion: 0.18
Nodes (14): get_gsp_provider(), cancel_irn(), get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+6 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "react"
Cohesion: 0.03
Nodes (180): VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, EInvoiceRecord, EInvoiceRecord, TaxpayerDetails (+172 more)

### Community 181 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 186 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 194 - "LR"
Cohesion: 0.03
Nodes (93): list_consignees(), list_consigners(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+85 more)

### Community 196 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 198 - "cached_tenant_call"
Cohesion: 0.18
Nodes (24): resolve_office_scope(), cached_tenant_call(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_profit_and_loss() (+16 more)

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 201 - "update_existing_user"
Cohesion: 0.28
Nodes (7): update_email_settings(), update_series_category(), update_user(), SeriesCategoryUpdate, UserUpdate, update_existing_user(), update_series_category()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.15
Nodes (24): AppException, _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag() (+16 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 205 - "BranchUpdate"
Cohesion: 0.29
Nodes (3): BranchUpdate, CompanySettingUpdate, EmailSettingResponse

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (30): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), create_receipt_voucher() (+22 more)

### Community 217 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1886 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **115 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `fleet/router.py` to `test_ai_phase3_lr_creation.py`, `tenant_db/models.py`, `tools.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `accounts/schemas.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `ensure_record_office_access`, `home/service.py`, `get_account_by_code`, `control/service.py`, `email_service.py`, `AsyncSession`, `Tenant`, `test_series_master_all_vouchers.py`, `accounts/service.py`, `profile/schemas.py`, `dependencies.py`, `update_api_center`, `settings/router.py`, `einvoicing/router.py`, `test_dl`, `test_ai_real_postgres_redis.py`, `test_clean_hq_provisioning_and_no_null_rows`, `discard_active_lr_draft`, `Branch`, `ChatMessage`, `misc/service.py`, `get_current_office`, `settings/service.py`, `LR`, `cached_tenant_call`, `update_existing_user`, `Account`, `transport_reports/service.py`, `query_activity_logs`, `ai/router.py`, `get_permissions_schema`, `FastAPI`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 375 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 375 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `series_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1073170731707317 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `ensure_record_office_access` to `series_service.py`, `test_ai_phase3_lr_creation.py`, `tenant_db/models.py`, `reports/service.py`, `tools.py`, `fleet/router.py`, `test_consignee_consigner_location.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `accounts/schemas.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `home/service.py`, `get_account_by_code`, `control/service.py`, `Tenant`, `test_series_master_all_vouchers.py`, `accounts/service.py`, `profile/schemas.py`, `dependencies.py`, `test_transport_invoice_voucher_e2e.py`, `update_api_center`, `settings/router.py`, `einvoicing/router.py`, `test_dl`, `test_ai_real_postgres_redis.py`, `test_clean_hq_provisioning_and_no_null_rows`, `discard_active_lr_draft`, `Branch`, `test_contra_voucher_e2e.py`, `ChatMessage`, `misc/service.py`, `get_current_office`, `settings/service.py`, `LR`, `cached_tenant_call`, `Account`, `transport_reports/service.py`, `query_activity_logs`, `test_profile_and_notifications_resilience.py`, `ai/router.py`, `get_voucher_by_id`, `FastAPI`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 364 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 364 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_ai_phase3_lr_creation.py` be split into smaller, more focused modules?**
  _Cohesion score 0.036196911196911194 - nodes in this community are weakly interconnected._
# Graph Report - panther-tms-v2  (2026-12-26)

## Corpus Check
- 478 files · ~856,230 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5666 nodes · 25065 edges · 217 communities (114 shown, 103 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3694 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7b1d7e8e`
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
- reports/service.py
- ai/router.py
- test_transport_invoice_voucher_e2e.py
- transport/service.py
- accounts/router.py
- general/service.py
- get_company_setting
- AsyncSession
- GstPanClient
- field_validator
- transport/schemas.py
- test_issuing_office_system.py
- job_draft_service.py
- lr_draft_service.py
- trial-balance/page.tsx
- AsyncSession
- general/schemas.py
- excel_import.py
- statements/service.py
- get_or_create_party_account
- fleet/service.py
- home/service.py
- tenancy.py
- test_issuing_office_system.py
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
- SIMTripRecord
- test_ai_real_postgres_redis.py
- fleet/schemas.py
- AsyncSession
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
- cached_tenant_call
- Docker Compose.Yml Component Flow (8)
- get_group_company_ledger
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- TaxApiTransaction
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
- test_clean_hq_provisioning_and_no_null_rows
- get_hc_register
- toast-provider.tsx
- scripts
- tailwindcss
- resolve_freight_tiger_token
- generate_irn
- Any
- test_profile_and_notifications_resilience.py
- list_unassigned_billing_clients
- fastag_expense_service.py
- transport_reports/service.py
- import_jobs_excel
- test_live_api.py
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `Branch` - 710 edges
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
- `test_market_vehicle_full_workflow_and_guards()` --uses--> `ATHPaymentCreate`  [INFERRED]
  backend/tests/test_market_and_own_vehicle_e2e.py → backend/app/modules/accounts/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (217 total, 103 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (34): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, _dynamic_navigation_chunks() (+26 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.03
Nodes (84): confirm_and_post_line(), ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest (+76 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (56): answer_line_question(), bulk_confirm_ready_lines(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess(), normalize_text() (+48 more)

### Community 3 - "Location"
Cohesion: 0.04
Nodes (53): _deserialize_auth_user(), _deser_role(), Entitlement, get_all_lrs(), CompanyVehicle, Consignee, Consigner, Location (+45 more)

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (52): fy_date_bounds(), normalize_financial_year(), DriverSettlementResponse, Config, TripAdvanceResponse, Config, TripExpenseResponse, Config (+44 more)

### Community 5 - "Branch"
Cohesion: 0.11
Nodes (58): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+50 more)

### Community 6 - "LR"
Cohesion: 0.09
Nodes (31): _build_job_response(), JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), get_all_jobs(), get_job_by_id() (+23 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.08
Nodes (59): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), _csv_response(), delete_document() (+51 more)

### Community 8 - "reports/service.py"
Cohesion: 0.11
Nodes (47): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+39 more)

### Community 9 - "ai/router.py"
Cohesion: 0.03
Nodes (72): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), is_instructional_job_inquiry() (+64 more)

### Community 10 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.22
Nodes (10): TransportInvoiceCreate, create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_unbilled_and_invoice_register_reports() (+2 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (74): AppException, MarketVehicleCreate, _allocate_otc_number(), auto_sync_all_in_transit_fastag(), cancel_own_truck_challan(), check_and_deduct_fastag_credit(), close_lr_workflow(), close_own_truck_challan() (+66 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (90): check_entitlement_limit(), is_admin_user(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+82 more)

### Community 13 - "general/service.py"
Cohesion: 0.09
Nodes (56): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type() (+48 more)

### Community 14 - "get_company_setting"
Cohesion: 0.21
Nodes (20): check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches(), get_company_setting(), _get_dl_credentials(), _get_rc_credentials() (+12 more)

### Community 15 - "AsyncSession"
Cohesion: 0.13
Nodes (26): check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category() (+18 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.09
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/schemas.py"
Cohesion: 0.04
Nodes (58): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response (+50 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.11
Nodes (28): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+20 more)

### Community 20 - "job_draft_service.py"
Cohesion: 0.17
Nodes (7): build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), test_preloaded_locations_constant_across_branches_and_normalized()

### Community 21 - "lr_draft_service.py"
Cohesion: 0.09
Nodes (20): clean_party_name(), handle_conversational_lr_booking(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_location_name(), is_valid_party_name(), parse_lr_entities_from_text(), resolve_or_create_consignee() (+12 more)

### Community 22 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 23 - "AsyncSession"
Cohesion: 0.19
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (41): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+33 more)

### Community 25 - "excel_import.py"
Cohesion: 0.11
Nodes (17): _load_accs(), generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _resolve_or_create_location(), journal_session(), create_sample_lr_excel() (+9 more)

### Community 26 - "statements/service.py"
Cohesion: 0.08
Nodes (55): derive_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_opening_balance_details(), get_or_create_fy_config() (+47 more)

### Community 27 - "get_or_create_party_account"
Cohesion: 0.06
Nodes (53): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+45 more)

### Community 28 - "fleet/service.py"
Cohesion: 0.08
Nodes (37): create_tyre(), update_service(), update_tyre(), update_vehicle_health(), CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TripProfitabilityItem (+29 more)

### Community 29 - "home/service.py"
Cohesion: 0.11
Nodes (37): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+29 more)

### Community 30 - "tenancy.py"
Cohesion: 0.10
Nodes (15): TenantInactiveException, TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache() (+7 more)

### Community 31 - "test_issuing_office_system.py"
Cohesion: 0.28
Nodes (13): UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution(), test_null_legacy_data_visibility_audit() (+5 more)

### Community 32 - "control/service.py"
Cohesion: 0.07
Nodes (39): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+31 more)

### Community 33 - "settings/service.py"
Cohesion: 0.06
Nodes (36): list_admin_settings(), list_staff_recipients(), update_staff_recipient(), create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role() (+28 more)

### Community 34 - "Any"
Cohesion: 0.13
Nodes (14): _build_search_variants(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+6 more)

### Community 35 - "test_branch_job_import.py"
Cohesion: 0.15
Nodes (12): list_consignees(), list_consigners(), import_jobs_from_excel(), _normalize_header(), _parse_date(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch() (+4 more)

### Community 36 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (67): Plan, PlatformAdmin, Tenant, WebhookEvent, detect_language(), get_authorized_navigation_catalog(), resolve_navigation_suggestions(), discard_active_lr_draft() (+59 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (92): CompanyBankAccountCreate, CompanyBankAccountResponse, ContraVoucherCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate (+84 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.12
Nodes (39): get_fastag_wallet(), update_user_account(), ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate (+31 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 41 - "transport-invoice/page.tsx"
Cohesion: 0.03
Nodes (186): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord (+178 more)

### Community 42 - "dependencies.py"
Cohesion: 0.05
Nodes (41): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), _matches_permission(), require_permission(), _check_permission(), _serialize_auth_user() (+33 more)

### Community 43 - "api-client.ts"
Cohesion: 0.04
Nodes (73): DriverLedgerReportPage(), ReportResponse, TripProfitabilityReportPage(), TripProfitRow, TripDrilldown, TruckPnLData, TruckPnLPage(), TruckPnLVehicle (+65 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.23
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+2 more)

### Community 46 - "misc/service.py"
Cohesion: 0.06
Nodes (72): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+64 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (142): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, AccountsOverviewPage() (+134 more)

### Community 48 - "test_consignee_consigner_location.py"
Cohesion: 0.20
Nodes (12): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee() (+4 more)

### Community 49 - "settings/router.py"
Cohesion: 0.10
Nodes (42): get_permissions_schema(), get_permissions_schema_endpoint(), list_roles(), list_users(), map_user_to_list_item(), test_email_gateway(), update_email_settings(), ActivityFiltersResponse (+34 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "series_service.py"
Cohesion: 0.11
Nodes (27): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+19 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 53 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 54 - "errors.py"
Cohesion: 0.13
Nodes (11): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+3 more)

### Community 55 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (19): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+11 more)

### Community 56 - "SIMTripRecord"
Cohesion: 0.08
Nodes (14): add_sim_trip_comment(), check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip(), create_sim_trip(), parse_iso_or_utc(), simulate_sim_consent(), sync_all_active_sim_trips() (+6 more)

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (65): QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), validate_and_update_hc_draft(), confirm_hire_challan_draft(), confirm_job_draft() (+57 more)

### Community 58 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (51): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput, LinkedAdvanceSummaryItem (+43 more)

### Community 59 - "AsyncSession"
Cohesion: 0.12
Nodes (22): change_user_password(), create_new_branch(), delete_branch_record(), get_company(), get_dl_lookup(), get_email(), get_gst_lookup(), get_monthly_pnl() (+14 more)

### Community 60 - "transport/router.py"
Cohesion: 0.04
Nodes (98): resolve_office_scope(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+90 more)

### Community 61 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 62 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 63 - "chat_with_copilot"
Cohesion: 0.05
Nodes (46): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), ChatMessage, ChatRequest, test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup() (+38 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/router.py"
Cohesion: 0.12
Nodes (49): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+41 more)

### Community 67 - "main.py"
Cohesion: 0.04
Nodes (25): extract_booking_entities_via_llm(), is_grounded_in_text(), _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key() (+17 more)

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
Cohesion: 0.16
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "react"
Cohesion: 0.02
Nodes (153): LoginPage(), PlanOption, PLANS, SignupPage(), Branch, CompanyBankAccount, INDIAN_BANKS, BillAllocationItem (+145 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (89): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, BankReconciliationPage(), BankReconciliationResponse, BankReconTransaction (+81 more)

### Community 75 - "BranchUpdate"
Cohesion: 0.20
Nodes (5): update_branch_details(), update_email(), update_fastag_cooldown(), EmailSettingUpdate, update_email_setting()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "test_activity_audit_log_system.py"
Cohesion: 0.15
Nodes (14): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+6 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 83 - "tools.py"
Cohesion: 0.05
Nodes (50): get_user_assigned_office_ids(), clear_chat_session(), get_active_lr_draft(), stream_chat_with_copilot(), upload_and_extract_document(), NavigationSuggestion, StructuredCard, execute_accounting_tool() (+42 more)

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

### Community 95 - "cached_tenant_call"
Cohesion: 0.34
Nodes (11): cached_tenant_call(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_profit_and_loss(), get_purchase_register() (+3 more)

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
Cohesion: 0.25
Nodes (5): update_company(), CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 100 - "TaxApiTransaction"
Cohesion: 0.16
Nodes (10): get_dl_counter(), get_gst_counter(), get_pan_counter(), get_rc_counter(), TaxApiTransactionItem, get_dl_counter_info(), get_gst_counter_info(), get_pan_counter_info() (+2 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.09
Nodes (16): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest (+8 more)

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

### Community 183 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.19
Nodes (7): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db(), test_parth_ai_security_company_rbac_and_injection()

### Community 184 - "get_hc_register"
Cohesion: 0.35
Nodes (8): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series()

### Community 185 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 186 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 187 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 188 - "resolve_freight_tiger_token"
Cohesion: 0.24
Nodes (9): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_api_center(), update_api_center(), ApiCenterSettingResponse, ApiCenterSettingUpdate, get_api_center_setting(), update_api_center_setting() (+1 more)

### Community 189 - "generate_irn"
Cohesion: 0.43
Nodes (4): generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (21): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+13 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.17
Nodes (21): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+13 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (25): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice(), e2e_session() (+17 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1881 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **103 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `misc/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `tenant_db/models.py`, `Location`, `Branch`, `LR`, `fleet/router.py`, `reports/service.py`, `ai/router.py`, `test_transport_invoice_voucher_e2e.py`, `transport/service.py`, `accounts/router.py`, `get_company_setting`, `AsyncSession`, `test_issuing_office_system.py`, `job_draft_service.py`, `lr_draft_service.py`, `AsyncSession`, `excel_import.py`, `get_or_create_party_account`, `fleet/service.py`, `home/service.py`, `test_issuing_office_system.py`, `control/service.py`, `settings/service.py`, `test_branch_job_import.py`, `Tenant`, `Voucher`, `profile/schemas.py`, `dependencies.py`, `misc/service.py`, `test_consignee_consigner_location.py`, `settings/router.py`, `series_service.py`, `test_clean_hq_provisioning_and_no_null_rows`, `get_hc_register`, `test_ai_real_postgres_redis.py`, `AsyncSession`, `transport/router.py`, `generate_irn`, `resolve_freight_tiger_token`, `test_loading_slip.py`, `chat_with_copilot`, `test_profile_and_notifications_resilience.py`, `BranchUpdate`, `transport_reports/service.py`, `import_jobs_excel`, `test_activity_audit_log_system.py`, `tools.py`, `get_voucher_by_id`, `cached_tenant_call`, `test_company_nature.py`, `TaxApiTransaction`, `einvoicing/router.py`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 608 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 608 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03421545041432772 - nodes in this community are weakly interconnected._
- **Why does `User` connect `Branch` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `tenant_db/models.py`, `Location`, `LR`, `fleet/router.py`, `reports/service.py`, `ai/router.py`, `transport/service.py`, `accounts/router.py`, `get_company_setting`, `AsyncSession`, `test_issuing_office_system.py`, `job_draft_service.py`, `lr_draft_service.py`, `AsyncSession`, `excel_import.py`, `statements/service.py`, `get_or_create_party_account`, `fleet/service.py`, `home/service.py`, `test_issuing_office_system.py`, `control/service.py`, `settings/service.py`, `test_branch_job_import.py`, `Tenant`, `Voucher`, `profile/schemas.py`, `dependencies.py`, `settings/router.py`, `test_clean_hq_provisioning_and_no_null_rows`, `get_hc_register`, `test_ai_real_postgres_redis.py`, `AsyncSession`, `transport/router.py`, `generate_irn`, `resolve_freight_tiger_token`, `chat_with_copilot`, `misc/router.py`, `BranchUpdate`, `transport_reports/service.py`, `import_jobs_excel`, `test_activity_audit_log_system.py`, `tools.py`, `cached_tenant_call`, `test_company_nature.py`, `TaxApiTransaction`, `einvoicing/router.py`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Are the 632 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 632 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03323546682325308 - nodes in this community are weakly interconnected._
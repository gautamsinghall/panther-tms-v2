# Graph Report - panther-tms-v2  (2026-12-28)

## Corpus Check
- 478 files · ~854,143 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5654 nodes · 25019 edges · 214 communities (105 shown, 109 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3685 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4f294db7`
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
- Location
- lr_draft_service.py
- test_voucher_edit_e2e.py
- AsyncSession
- general/schemas.py
- excel_import.py
- statements/service.py
- get_or_create_party_account
- opening_balance_service.py
- home/service.py
- tenancy.py
- create_purchase_bill
- control/service.py
- AsyncSession
- PantherKnowledgeEngine
- test_branch_job_import.py
- package.json
- Tenant
- Voucher
- profile/schemas.py
- Button
- trip-expense/page.tsx
- test_performance_optimizations.py
- hire-challan/page.tsx
- test_auth.py
- misc/service.py
- react
- email_service.py
- settings/router.py
- test_packing_job_workflow.py
- series_service.py
- FreightTigerClient
- master-ledger/page.tsx
- errors.py
- test_gps_tracking.py
- TestSIMTrackingWallet
- test_ai_real_postgres_redis.py
- fleet/router.py
- AsyncSession
- transport/router.py
- settings/roles/page.tsx
- StaffEmailRecipient
- chat_with_copilot
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- EmailSetting
- main.py
- daybook/page.tsx
- Client Component Flow (2)
- CacheControlMiddleware
- Client Component Flow (3)
- react
- Button
- summarize_lr_statuses
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- test_activity_audit_log_system.py
- gps-tracking-map.tsx
- OutstandingCreditorsPage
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
- asyncio
- Docker Compose.Yml Component Flow (7)
- cached_tenant_call
- Docker Compose.Yml Component Flow (8)
- OutstandingDebtorsPage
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
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- account-dashboard/page.tsx
- lr-booking/page.tsx
- resolve_freight_tiger_token
- einvoicing/router.py
- Any
- test_profile_and_notifications_resilience.py
- fastag_expense_service.py
- LR
- log_activity
- test_live_api.py
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `Branch` - 708 edges
2. `User` - 698 edges
3. `Tenant` - 246 edges
4. `apiClient()` - 237 edges
5. `PageHeader()` - 223 edges
6. `resolve_office_scope()` - 204 edges
7. `react` - 201 edges
8. `Button` - 189 edges
9. `AppException` - 181 edges
10. `lucide-react` - 170 edges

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

## Communities (214 total, 109 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (28): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+20 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (61): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest, CategoryOverviewStat (+53 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.06
Nodes (31): ArrivalReportUpdate, create_hire_challan(), BillingClient, Driver, DriverSettlement, EmployeeMaster, HireChallan, SeriesMaster (+23 more)

### Community 3 - "Location"
Cohesion: 0.05
Nodes (36): _deserialize_auth_user(), _deser_role(), CompanyVehicle, Consignee, Consigner, MarketVehicle, Role, RolePermission (+28 more)

### Community 4 - "trip_service.py"
Cohesion: 0.08
Nodes (62): DriverSettlementPreviewResponse, DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config (+54 more)

### Community 5 - "Branch"
Cohesion: 0.12
Nodes (38): create_group_company(), delete_billing_client(), delete_consignee(), delete_consigner(), delete_group_company(), delete_industry(), delete_load_type(), delete_location() (+30 more)

### Community 6 - "LR"
Cohesion: 0.07
Nodes (39): _build_job_response(), _build_lr_response(), _load_lrs(), JobResponse, JobUpdate, LRCreate, LRUpdate, create_job() (+31 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.10
Nodes (41): _csv_response(), export_driver_ledger_csv(), export_trip_profitability_csv(), export_truck_pnl_csv(), get_company_vehicle_accounting(), get_driver_ledger_report(), get_driver_settlement(), get_fastag_expense() (+33 more)

### Community 8 - "reports/service.py"
Cohesion: 0.10
Nodes (49): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+41 more)

### Community 9 - "ai/router.py"
Cohesion: 0.03
Nodes (67): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), build_system_prompt(), format_page_registry_entry(), get_page_registry_entry() (+59 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.06
Nodes (40): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+32 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (98): AppException, ArrivalReportCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), check_and_deduct_fastag_credit() (+90 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (79): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), resolve_office_scope(), ForbiddenException (+71 more)

### Community 13 - "general/service.py"
Cohesion: 0.08
Nodes (55): update_group_company(), update_industry(), update_load_type(), update_location(), update_packing_method(), update_unit(), _assign_billing_clients(), create_billing_client() (+47 more)

### Community 14 - "get_company_setting"
Cohesion: 0.21
Nodes (20): check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches(), get_company_setting(), _get_dl_credentials(), _get_rc_credentials() (+12 more)

### Community 15 - "AsyncSession"
Cohesion: 0.21
Nodes (17): create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient() (+9 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.06
Nodes (20): _build_loading_slip_response(), _build_otc_response_from_diag(), _load_otcs(), _location_display(), ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipResponse (+12 more)

### Community 18 - "transport/schemas.py"
Cohesion: 0.04
Nodes (66): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response (+58 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.16
Nodes (17): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+9 more)

### Community 20 - "Location"
Cohesion: 0.12
Nodes (17): resolve_or_create_job_location(), get_location(), search_locations(), update_consignee(), create_consignee(), create_consigner(), create_location(), get_consignee() (+9 more)

### Community 21 - "lr_draft_service.py"
Cohesion: 0.06
Nodes (26): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+18 more)

### Community 22 - "test_voucher_edit_e2e.py"
Cohesion: 0.12
Nodes (16): ContraVoucherCreate, update_contra_voucher(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer(), test_contra_voiding_reversal(), test_get_contra_eligible_accounts() (+8 more)

### Community 23 - "AsyncSession"
Cohesion: 0.23
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (49): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+41 more)

### Community 25 - "excel_import.py"
Cohesion: 0.08
Nodes (24): allocate_or_validate_voucher_number(), build_used_lookup(), canonical_series_token(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges(), is_voucher_used() (+16 more)

### Community 26 - "statements/service.py"
Cohesion: 0.15
Nodes (32): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+24 more)

### Community 27 - "get_or_create_party_account"
Cohesion: 0.05
Nodes (60): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+52 more)

### Community 28 - "opening_balance_service.py"
Cohesion: 0.14
Nodes (25): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), get_company_vehicle_accounting_summary(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv() (+17 more)

### Community 29 - "home/service.py"
Cohesion: 0.14
Nodes (28): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+20 more)

### Community 30 - "tenancy.py"
Cohesion: 0.10
Nodes (11): _serialize_auth_user(), PlatformAdmin, TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), invalidate_tenant_cache(), _verify_tenant_active() (+3 more)

### Community 31 - "create_purchase_bill"
Cohesion: 0.16
Nodes (15): BTHPaymentCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), _assert_trial_balance_zero_diff(), test_hire_challan_tds_separate_ledger_entries_indian_as(), test_market_vehicle_full_workflow_and_guards() (+7 more)

### Community 32 - "control/service.py"
Cohesion: 0.06
Nodes (50): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+42 more)

### Community 33 - "AsyncSession"
Cohesion: 0.07
Nodes (27): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_manual_series_ranges(), get_permissions_schema_endpoint(), list_activity_logs(), list_admin_settings() (+19 more)

### Community 34 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 35 - "test_branch_job_import.py"
Cohesion: 0.18
Nodes (13): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), import_jobs_from_excel(), _normalize_header(), create_sample_excel(), test_db() (+5 more)

### Community 36 - "package.json"
Cohesion: 0.06
Nodes (44): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, framer-motion@^13.4.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10 (+36 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (79): Entitlement, Plan, Tenant, get_authorized_navigation_catalog(), confirm_lr_draft(), ConfirmLRDraftRequest, classify_operational_intent(), execute_lr_tool() (+71 more)

### Community 38 - "Voucher"
Cohesion: 0.06
Nodes (63): CompanyBankAccountResponse, TransportInvoiceCreate, VoucherCreate, calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+55 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.13
Nodes (38): ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate (+30 more)

### Community 40 - "Button"
Cohesion: 0.02
Nodes (157): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+149 more)

### Community 41 - "trip-expense/page.tsx"
Cohesion: 0.03
Nodes (118): EMPTY_LINE, EXPENSE_CATEGORIES, ExpenseLineRow, PAYMENT_MODES, FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data (+110 more)

### Community 42 - "test_performance_optimizations.py"
Cohesion: 0.14
Nodes (20): get_current_office(), get_current_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis() (+12 more)

### Community 43 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 45 - "test_auth.py"
Cohesion: 0.18
Nodes (13): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), get_tenant_id_from_request(), test_demo_admin_auto_reactivation_on_login(), test_jwt_token_payload_and_tenant_isolation() (+5 more)

### Community 46 - "misc/service.py"
Cohesion: 0.05
Nodes (108): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+100 more)

### Community 47 - "react"
Cohesion: 0.03
Nodes (162): BillingClientItem, LedgerEntry, VoucherRecord, ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData (+154 more)

### Community 48 - "email_service.py"
Cohesion: 0.13
Nodes (7): get_email_settings(), get_email_setting(), send_test_email_service(), update_email_setting(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 49 - "settings/router.py"
Cohesion: 0.12
Nodes (38): create_role(), map_user_to_list_item(), test_email_gateway(), update_email_settings(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption (+30 more)

### Community 50 - "test_packing_job_workflow.py"
Cohesion: 0.28
Nodes (10): create_vehicle_type(), update_vehicle_type(), VehicleTypeCreate, VehicleTypeUpdate, create_vehicle_type(), get_vehicle_type(), list_vehicle_types(), update_vehicle_type() (+2 more)

### Community 51 - "series_service.py"
Cohesion: 0.14
Nodes (24): SeriesMasterCreate, SeriesMasterUpdate, _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), get_real_voucher_usage(), initialize_all_standard_series(), replace_hq_prefix() (+16 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.12
Nodes (3): detect_telecom_operator(), FreightTigerClient, TestSIMTrackingFreightTiger

### Community 53 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 54 - "errors.py"
Cohesion: 0.11
Nodes (13): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+5 more)

### Community 55 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (17): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle() (+9 more)

### Community 56 - "TestSIMTrackingWallet"
Cohesion: 0.15
Nodes (3): check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (59): QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number() (+51 more)

### Community 58 - "fleet/router.py"
Cohesion: 0.05
Nodes (93): create_document(), create_service(), create_tyre(), get_vehicle_health(), list_documents(), list_services(), list_tyres(), list_vehicle_health() (+85 more)

### Community 59 - "AsyncSession"
Cohesion: 0.08
Nodes (30): change_user_password(), create_new_branch(), delete_branch_record(), get_company(), get_dl_counter(), get_dl_lookup(), get_gst_counter(), get_gst_lookup() (+22 more)

### Community 60 - "transport/router.py"
Cohesion: 0.05
Nodes (96): ensure_record_office_access(), delete_document(), delete_fastag_expense(), delete_trip_expense(), delete_tyre(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response() (+88 more)

### Community 61 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 62 - "StaffEmailRecipient"
Cohesion: 0.25
Nodes (7): list_staff_recipients(), update_staff_recipient(), create_staff_recipient(), _format_recipient_response(), list_staff_recipients(), update_staff_recipient(), StaffEmailRecipient

### Community 63 - "chat_with_copilot"
Cohesion: 0.07
Nodes (43): chat_with_copilot(), handle_record_prefill_intent(), ChatMessage, ChatRequest, test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved() (+35 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "EmailSetting"
Cohesion: 0.18
Nodes (10): get_email(), update_branch_details(), update_email(), update_fastag_cooldown(), update_user_account(), EmailSettingUpdate, get_email_setting(), update_email_setting() (+2 more)

### Community 67 - "main.py"
Cohesion: 0.03
Nodes (28): health_check(), root(), _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key() (+20 more)

### Community 68 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.16
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "react"
Cohesion: 0.02
Nodes (139): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchRecord, LedgerEntry, LRRecord (+131 more)

### Community 73 - "Button"
Cohesion: 0.04
Nodes (84): BranchOption, CompanyDetailsPage(), loadData(), CompanySettingData, CompanyNaturePage(), ActiveTab, DashboardPage(), FunnelRow() (+76 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "test_activity_audit_log_system.py"
Cohesion: 0.15
Nodes (14): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserOfficeAssignment, test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+6 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.09
Nodes (25): metadata, RootLayout(), viewport, buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute() (+17 more)

### Community 83 - "tools.py"
Cohesion: 0.05
Nodes (52): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), build_how_to_lr_response(), get_active_lr_draft(), get_bulk_pii_refusal_message(), get_job_guide_response(), get_lr_explanation_markdown(), stream_chat_with_copilot() (+44 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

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

### Community 95 - "cached_tenant_call"
Cohesion: 0.28
Nodes (15): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+7 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.22
Nodes (6): update_company(), CompanySettingUpdate, update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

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
Nodes (135): IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), IRNListPage(), EmployeeImprestPage(), defaultInitialValues, EmployeeMasterPage(), EmployeeRecord (+127 more)

### Community 181 - "account-dashboard/page.tsx"
Cohesion: 0.33
Nodes (8): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend()

### Community 182 - "lr-booking/page.tsx"
Cohesion: 0.08
Nodes (26): LRRecord, SelectOption, SeriesRangeItem, STANDARD_VEHICLE_TYPES, ShipmentStatusPage(), ShipmentStatusRedirectContent(), LinkedJobData, LinkedJobSummaryCard() (+18 more)

### Community 188 - "resolve_freight_tiger_token"
Cohesion: 0.28
Nodes (6): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_api_center(), update_api_center(), get_api_center_setting(), update_api_center_setting()

### Community 189 - "einvoicing/router.py"
Cohesion: 0.25
Nodes (7): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), get_tenant_db()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 192 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.25
Nodes (4): get_fastag_wallet(), get_fastag_wallet_info(), test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.21
Nodes (16): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense(), update_fastag_expense() (+8 more)

### Community 203 - "LR"
Cohesion: 0.08
Nodes (41): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+33 more)

### Community 204 - "log_activity"
Cohesion: 0.08
Nodes (48): check_entitlement_limit(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+40 more)

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.09
Nodes (38): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note() (+30 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1881 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **109 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `fleet/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `tenant_db/models.py`, `Location`, `Branch`, `LR`, `reports/service.py`, `ai/router.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `general/service.py`, `get_company_setting`, `AsyncSession`, `field_validator`, `test_issuing_office_system.py`, `Location`, `lr_draft_service.py`, `test_voucher_edit_e2e.py`, `AsyncSession`, `general/schemas.py`, `excel_import.py`, `get_or_create_party_account`, `home/service.py`, `tenancy.py`, `create_purchase_bill`, `control/service.py`, `AsyncSession`, `test_branch_job_import.py`, `Tenant`, `Voucher`, `profile/schemas.py`, `test_performance_optimizations.py`, `misc/service.py`, `email_service.py`, `settings/router.py`, `test_packing_job_workflow.py`, `series_service.py`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `AsyncSession`, `transport/router.py`, `einvoicing/router.py`, `resolve_freight_tiger_token`, `chat_with_copilot`, `test_profile_and_notifications_resilience.py`, `StaffEmailRecipient`, `EmailSetting`, `LR`, `log_activity`, `test_activity_audit_log_system.py`, `tools.py`, `get_voucher_by_id`, `cached_tenant_call`, `test_company_nature.py`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 606 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 606 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.040719196192490745 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `test_ai_perfect_tms_enhancements.py`, `accounts/schemas.py`, `tenant_db/models.py`, `Location`, `Branch`, `LR`, `fleet/router.py`, `reports/service.py`, `ai/router.py`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `general/service.py`, `get_company_setting`, `AsyncSession`, `test_issuing_office_system.py`, `Location`, `lr_draft_service.py`, `AsyncSession`, `excel_import.py`, `get_or_create_party_account`, `opening_balance_service.py`, `tenancy.py`, `control/service.py`, `AsyncSession`, `test_branch_job_import.py`, `Tenant`, `Voucher`, `profile/schemas.py`, `test_performance_optimizations.py`, `test_auth.py`, `misc/service.py`, `email_service.py`, `settings/router.py`, `test_packing_job_workflow.py`, `series_service.py`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `AsyncSession`, `resolve_freight_tiger_token`, `einvoicing/router.py`, `StaffEmailRecipient`, `chat_with_copilot`, `test_profile_and_notifications_resilience.py`, `EmailSetting`, `LR`, `log_activity`, `test_activity_audit_log_system.py`, `tools.py`, `cached_tenant_call`, `test_company_nature.py`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 630 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 630 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.060759493670886074 - nodes in this community are weakly interconnected._
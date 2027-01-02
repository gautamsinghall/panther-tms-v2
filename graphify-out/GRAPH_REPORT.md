# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 510 files · ~902,319 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6017 nodes · 27095 edges · 223 communities (123 shown, 100 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3963 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `476e04c0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- tools.py
- settings/service.py
- ai/router.py
- trip_service.py
- typing
- general/service.py
- misc/service.py
- hire-challan/page.tsx
- apiClient
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- resolve_office_scope
- get_company_setting
- Any
- GstPanClient
- field_validator
- transport/service.py
- test_issuing_office_system.py
- transport/router.py
- accounts/schemas.py
- tenant_db/models.py
- internal_wa/router.py
- general/schemas.py
- lr-status-drawer.tsx
- general-invoice/page.tsx
- LR
- transport/models.py
- home/service.py
- fleet/service.py
- AsyncSession
- typing
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/schemas.py
- dependencies
- TestFASTagTracking
- accounts/service.py
- fastag-import-workspace.tsx
- rag.py
- consignment-360/page.tsx
- fastag_expense_service.py
- Tenant
- _run_safe
- update_existing_user
- lr_draft_service.py
- PageHeader
- normal-purchase/page.tsx
- statements/service.py
- User
- ForbiddenException
- FreightTigerClient
- test_gps_tracking.py
- AsyncSession
- test_clean_hq_provisioning_and_no_null_rows
- email_service.py
- EmailSetting
- errors.py
- job_draft_service.py
- test_party_duplicate_filters
- accounting.py
- CompanySetting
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
- package.json
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- StaffEmailRecipient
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
- test_profile_and_notifications_resilience.py
- update_api_center
- main.py
- Voucher
- test_live_api.py
- generate_irn
- Any
- log_activity
- test_performance_optimizations.py
- balance-sheet/page.tsx
- test_internal_wa_api.py
- test_consignee_consigner_location.py
- theme-context.tsx
- get_group_company_ledger
- LoadingSlip
- test_tenancy.py
- otc-register/page.tsx
- account-dashboard/page.tsx
- lr-client-wise/page.tsx
- fastag-ledger/page.tsx
- toast-provider.tsx
- update_email_settings
- test_otc_register_and_pending_otc_report
- test_vendor_and_vehicle_owner_multiple_route_lanes
- scripts
- tailwindcss
- get_permissions_schema
- process_async_job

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

## Communities (223 total, 100 thin omitted)

### Community 0 - "react"
Cohesion: 0.03
Nodes (93): BranchOption, CompanyDetailsPage(), loadData(), CompanySettingData, CompanyNatureResponse, ActiveTab, DashboardPage(), FunnelRow() (+85 more)

### Community 1 - "tools.py"
Cohesion: 0.06
Nodes (45): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), _filter_history_for_office(), get_active_lr_draft(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool() (+37 more)

### Community 2 - "settings/service.py"
Cohesion: 0.15
Nodes (19): replace_hq_prefix(), replace_hq_series_name(), create_new_user(), create_series_category(), delete_existing_role(), delete_series_category(), get_activity_filters_service(), get_activity_logs() (+11 more)

### Community 3 - "ai/router.py"
Cohesion: 0.03
Nodes (63): is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context() (+55 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (54): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripContextByHCResponse (+46 more)

### Community 5 - "typing"
Cohesion: 0.07
Nodes (43): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+35 more)

### Community 6 - "general/service.py"
Cohesion: 0.08
Nodes (57): create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type(), delete_billing_client(), delete_consignee() (+49 more)

### Community 7 - "misc/service.py"
Cohesion: 0.05
Nodes (112): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+104 more)

### Community 8 - "hire-challan/page.tsx"
Cohesion: 0.06
Nodes (38): FastagTripSummary, LRSummary, BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord (+30 more)

### Community 9 - "apiClient"
Cohesion: 0.08
Nodes (73): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, GeneralInvoicePage(), JournalVouchersPage(), IssuingOfficesPage(), EmployeeImprestPage() (+65 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.11
Nodes (35): _expand_voucher_type_filter(), get_vouchers(), ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow (+27 more)

### Community 11 - "reports/service.py"
Cohesion: 0.10
Nodes (53): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse, BankReconClearRequest (+45 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (70): check_entitlement_limit(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+62 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.09
Nodes (44): resolve_office_scope(), cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook() (+36 more)

### Community 14 - "get_company_setting"
Cohesion: 0.17
Nodes (29): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), delete_branch(), get_company_setting(), get_dl_counter_info() (+21 more)

### Community 15 - "Any"
Cohesion: 0.09
Nodes (24): get_otc_register(), get_pending_otcs(), _build_search_variants(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), create_arrival_report(), _fmt_city(), _fmt_date() (+16 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/service.py"
Cohesion: 0.07
Nodes (60): AppException, CompanyVehicleUpdate, MarketVehicleCreate, MarketVehicleUpdate, add_sim_trip_comment(), _allocate_otc_number(), cancel_own_truck_challan(), close_lr_workflow() (+52 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.13
Nodes (27): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+19 more)

### Community 20 - "transport/router.py"
Cohesion: 0.03
Nodes (106): ResourceNotFoundException, generate_job_import_template(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response() (+98 more)

### Community 21 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (27): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), TaxCategory, test_gst_output_and_input_compliance() (+19 more)

### Community 22 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (70): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_or_create_party_account(), list_vehicle_fastag_ledgers(), _serialize_fastag_ledger_item(), update_manual_fastag_ledger() (+62 more)

### Community 23 - "internal_wa/router.py"
Cohesion: 0.09
Nodes (23): UnauthorizedException, _decode_wa_service_jwt(), _extract_service_token(), get_wa_acting_office(), get_wa_acting_user(), get_wa_public_base_url(), get_wa_service_secret(), is_allowed_wa_callback() (+15 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (43): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+35 more)

### Community 25 - "lr-status-drawer.tsx"
Cohesion: 0.27
Nodes (7): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawer(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 26 - "general-invoice/page.tsx"
Cohesion: 0.04
Nodes (67): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+59 more)

### Community 27 - "LR"
Cohesion: 0.03
Nodes (115): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+107 more)

### Community 28 - "transport/models.py"
Cohesion: 0.07
Nodes (16): check_and_deduct_sim_credit(), check_sim_wallet_balance(), parse_iso_or_utc(), record_tracking_ping(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), update_sim_trip() (+8 more)

### Community 29 - "home/service.py"
Cohesion: 0.11
Nodes (36): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+28 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.07
Nodes (44): create_service(), update_document(), update_service(), update_tyre(), update_vehicle_health(), RepairServiceCreate, RepairServiceUpdate, TripProfitabilityItem (+36 more)

### Community 31 - "AsyncSession"
Cohesion: 0.14
Nodes (23): check_series(), create_series_category(), create_series_master(), create_user(), delete_role(), delete_series_category(), delete_series_master(), get_activity_filters() (+15 more)

### Community 32 - "typing"
Cohesion: 0.08
Nodes (20): _deserialize_auth_user(), get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), _cors_headers_for_request(), EntitlementLockedException, register_error_handlers() (+12 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.07
Nodes (57): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+49 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.05
Nodes (66): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem (+58 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (38): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+30 more)

### Community 36 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+10 more)

### Community 37 - "TestFASTagTracking"
Cohesion: 0.06
Nodes (12): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), track_fastag_vehicle() (+4 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.03
Nodes (122): CompanyBankAccountResponse, CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, TransportInvoiceCreate (+114 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.14
Nodes (32): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse, DLLookupResponse (+24 more)

### Community 40 - "rag.py"
Cohesion: 0.12
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (144): getSelectionStorageKey(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem, LRBookingPage() (+136 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (19): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+11 more)

### Community 43 - "Tenant"
Cohesion: 0.03
Nodes (93): _deser_role(), Plan, PlatformAdmin, Tenant, get_tenant_by_company_code(), get_tenant_by_id(), _verify_tenant_active(), get_authorized_navigation_catalog() (+85 more)

### Community 44 - "_run_safe"
Cohesion: 0.23
Nodes (17): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+9 more)

### Community 45 - "update_existing_user"
Cohesion: 0.27
Nodes (9): update_series_category(), update_series_master(), update_user(), SeriesCategoryUpdate, SeriesMasterUpdate, UserUpdate, update_existing_user(), update_series_category() (+1 more)

### Community 46 - "lr_draft_service.py"
Cohesion: 0.04
Nodes (38): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle(), is_valid_location_name() (+30 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (145): CreditDebitNotesPage(), FastagLedgerPage(), ProformaInvoicePage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData (+137 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.03
Nodes (76): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption (+68 more)

### Community 49 - "statements/service.py"
Cohesion: 0.08
Nodes (58): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), get_company_vehicle_accounting_summary(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv() (+50 more)

### Community 50 - "User"
Cohesion: 0.12
Nodes (57): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+49 more)

### Community 51 - "ForbiddenException"
Cohesion: 0.13
Nodes (25): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), _check_permission(), build_user_navigation() (+17 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.09
Nodes (6): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, close_sim_trip(), create_sim_trip(), TestSIMTrackingFreightTiger

### Community 53 - "test_gps_tracking.py"
Cohesion: 0.10
Nodes (20): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+12 more)

### Community 54 - "AsyncSession"
Cohesion: 0.11
Nodes (27): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+19 more)

### Community 55 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 56 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 57 - "EmailSetting"
Cohesion: 0.15
Nodes (10): update_branch_details(), update_email(), update_fastag_cooldown(), update_user_account(), BranchUpdate, EmailSettingUpdate, get_email_setting(), update_branch() (+2 more)

### Community 58 - "errors.py"
Cohesion: 0.18
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 59 - "job_draft_service.py"
Cohesion: 0.18
Nodes (7): build_job_preview_card(), handle_conversational_job_booking(), is_job_cancel_intent(), parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft()

### Community 60 - "test_party_duplicate_filters"
Cohesion: 0.17
Nodes (11): create_billing_client(), create_consignee(), create_consigner(), create_vendor(), _ensure_unique_party(), list_vendors(), normalize_and_resolve_route_lanes(), update_vendor() (+3 more)

### Community 61 - "accounting.py"
Cohesion: 0.17
Nodes (19): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+11 more)

### Community 62 - "CompanySetting"
Cohesion: 0.13
Nodes (8): seed_tally_chart_of_accounts_for_office(), update_company(), CompanySettingUpdate, _ensure_office_settings_and_coa(), update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

### Community 63 - "ChatMessage"
Cohesion: 0.06
Nodes (48): chat_with_copilot(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved() (+40 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 67 - "parser.py"
Cohesion: 0.27
Nodes (16): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+8 more)

### Community 68 - "fastag_import/service.py"
Cohesion: 0.15
Nodes (22): StatementParseResult, _do(), _do(), _do(), _do(), _do(), _do(), FastagImportBatchResponse (+14 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (74): Entitlement, QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking() (+66 more)

### Community 75 - "fleet/router.py"
Cohesion: 0.11
Nodes (47): create_document(), create_driver_settlement(), create_fastag_expense(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response(), delete_document() (+39 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "auth.ts"
Cohesion: 0.03
Nodes (104): LoginPage(), PlanOption, PLANS, SignupPage(), FastagImportPage(), FastagImportPageInner(), DashboardLayout(), WorkspaceCanvas() (+96 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "DataTable"
Cohesion: 0.04
Nodes (137): BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, EInvoiceRecord, EmployeeRecord, defaultInitialValues, EmployeeRecord (+129 more)

### Community 83 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 84 - "settings/router.py"
Cohesion: 0.14
Nodes (33): create_role(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+25 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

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
Cohesion: 0.09
Nodes (15): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+7 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.29
Nodes (5): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "fastag_import/schemas.py"
Cohesion: 0.11
Nodes (19): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput (+11 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.05
Nodes (28): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+20 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "matcher.py"
Cohesion: 0.29
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 143 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 183 - "update_api_center"
Cohesion: 0.48
Nodes (7): sanitize_ft_base_url(), update_api_center(), ApiCenterSettingResponse, ApiCenterSettingUpdate, get_api_center_setting(), update_api_center_setting(), test_api_center_wheelseye_schema()

### Community 184 - "main.py"
Cohesion: 0.05
Nodes (17): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+9 more)

### Community 185 - "Voucher"
Cohesion: 0.08
Nodes (37): _as_utc_dt(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary() (+29 more)

### Community 186 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 188 - "generate_irn"
Cohesion: 0.36
Nodes (5): cancel_irn(), generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "log_activity"
Cohesion: 0.10
Nodes (26): update_arrival_report(), update_company_vehicle(), update_driver(), update_hire_challan(), update_job(), update_loading_slip(), update_lr(), update_market_vehicle() (+18 more)

### Community 192 - "test_performance_optimizations.py"
Cohesion: 0.16
Nodes (13): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+5 more)

### Community 194 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 198 - "test_internal_wa_api.py"
Cohesion: 0.23
Nodes (7): get_control_db(), _make_service_token(), test_admin_and_employee_scoped_endpoints(), test_disabled_flag_blocks_all_requests(), test_inactive_user_and_unassigned_branch_blocked(), test_invalid_or_missing_service_token_rejected(), test_permissions_multibranch_driver_and_handoff()

### Community 199 - "test_consignee_consigner_location.py"
Cohesion: 0.26
Nodes (9): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, db_session(), test_consignee_location_sync() (+1 more)

### Community 201 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 202 - "get_group_company_ledger"
Cohesion: 0.22
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), list_group_companies(), update_group_company(), GroupCompany

### Community 203 - "LoadingSlip"
Cohesion: 0.31
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 204 - "test_tenancy.py"
Cohesion: 0.27
Nodes (6): get_tenant_id_from_request(), sanitize_company_code(), test_generate_tenant_id(), test_get_tenant_id_from_headers(), test_sanitize_company_code(), test_tenant_engine_isolation()

### Community 205 - "otc-register/page.tsx"
Cohesion: 0.27
Nodes (8): AVAILABLE_COLUMNS, ColumnConfig, formatOfficeName(), getDefaultFinancialYearDates(), OTCRegisterPage(), OTCRegisterRow, toOtcPrintRecord(), VehicleOption

### Community 206 - "account-dashboard/page.tsx"
Cohesion: 0.33
Nodes (8): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend()

### Community 208 - "lr-client-wise/page.tsx"
Cohesion: 0.28
Nodes (7): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, TABLE_COLUMNS

### Community 209 - "fastag-ledger/page.tsx"
Cohesion: 0.25
Nodes (7): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem

### Community 210 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 211 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 214 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 216 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1957 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **100 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `tools.py`, `settings/service.py`, `ai/router.py`, `typing`, `misc/service.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `transport/service.py`, `test_issuing_office_system.py`, `transport/router.py`, `accounts/schemas.py`, `tenant_db/models.py`, `internal_wa/router.py`, `LR`, `home/service.py`, `fleet/service.py`, `AsyncSession`, `typing`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `fastag_expense_service.py`, `Tenant`, `_run_safe`, `update_existing_user`, `lr_draft_service.py`, `statements/service.py`, `ForbiddenException`, `AsyncSession`, `update_api_center`, `email_service.py`, `EmailSetting`, `test_clean_hq_provisioning_and_no_null_rows`, `job_draft_service.py`, `generate_irn`, `accounting.py`, `CompanySetting`, `ChatMessage`, `test_performance_optimizations.py`, `log_activity`, `fastag_import/service.py`, `test_internal_wa_api.py`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `update_email_settings`, `settings/router.py`, `test_otc_register_and_pending_otc_report`, `test_vendor_and_vehicle_owner_multiple_route_lanes`, `StaffEmailRecipient`, `get_permissions_schema`, `fastag_import/schemas.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 647 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 647 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.03427719821162444 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `accounts/router.py` to `tools.py`, `settings/service.py`, `ai/router.py`, `typing`, `misc/service.py`, `transport_reports/service.py`, `reports/service.py`, `resolve_office_scope`, `get_company_setting`, `Any`, `transport/service.py`, `test_issuing_office_system.py`, `transport/router.py`, `accounts/schemas.py`, `tenant_db/models.py`, `internal_wa/router.py`, `test_profile_and_notifications_resilience.py`, `LR`, `home/service.py`, `fleet/service.py`, `AsyncSession`, `typing`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `fastag_expense_service.py`, `Tenant`, `_run_safe`, `update_existing_user`, `lr_draft_service.py`, `User`, `ForbiddenException`, `AsyncSession`, `update_api_center`, `email_service.py`, `Voucher`, `EmailSetting`, `job_draft_service.py`, `generate_irn`, `test_clean_hq_provisioning_and_no_null_rows`, `CompanySetting`, `ChatMessage`, `test_performance_optimizations.py`, `log_activity`, `test_internal_wa_api.py`, `test_consignee_consigner_location.py`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `LoadingSlip`, `update_email_settings`, `settings/router.py`, `test_otc_register_and_pending_otc_report`, `test_vendor_and_vehicle_owner_multiple_route_lanes`, `StaffEmailRecipient`, `fastag_import/schemas.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 627 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 627 INFERRED edges - model-reasoned connections that need verification._
- **Should `tools.py` be split into smaller, more focused modules?**
  _Cohesion score 0.058678611422172455 - nodes in this community are weakly interconnected._
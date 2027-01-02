# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 510 files · ~903,137 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5999 nodes · 27090 edges · 200 communities (117 shown, 83 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 4015 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `11c52cfb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- utils.ts
- tools.py
- settings/service.py
- ai/router.py
- trip_service.py
- typing
- session
- misc/service.py
- Plan
- hire-challan/page.tsx
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- resolve_office_scope
- get_company_setting
- settings/service.py
- GstPanClient
- field_validator
- transport/service.py
- test_issuing_office_system.py
- transport/router.py
- accounts/schemas.py
- tenant_db/models.py
- internal_wa/router.py
- general/schemas.py
- react
- general-invoice/page.tsx
- general/service.py
- LR
- home/service.py
- fleet/service.py
- AsyncSession
- get_or_create_party_account
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/schemas.py
- package.json
- TestFASTagTracking
- accounts/service.py
- fastag-import-workspace.tsx
- rag.py
- consignment-360/page.tsx
- fastag_expense_service.py
- test_issuing_office_system.py
- _run_safe
- test_series_master_all_vouchers.py
- ForbiddenException
- PageHeader
- normal-purchase/page.tsx
- dependencies
- ensure_record_office_access
- transport/models.py
- FreightTigerClient
- einvoicing/service.py
- test_transport_invoice_voucher_e2e.py
- email_service.py
- excel_import.py
- errors.py
- cached_tenant_call
- theme-context.tsx
- accounting.py
- BranchUpdate
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_branch_job_import.py
- parser.py
- fastag_import/service.py
- Client Component Flow (2)
- TrialBalancePage
- Client Component Flow (3)
- pytest
- clean_vehicle_number
- statements/router.py
- TripExpense
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- cn
- gps-tracking-map.tsx
- DataTable
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- formatDate
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- otc-register/page.tsx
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
- toast-provider.tsx
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- test_loading_slip.py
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
- scripts
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- GroupCompany
- get_tenant_session_maker
- get_api_center_setting
- CacheControlMiddleware
- Account
- test_live_api.py
- normalize_and_resolve_route_lanes
- get_current_office
- tailwindcss
- Any
- test_activity_audit_log_system.py
- test_performance_optimizations.py
- get_user_navigation
- User
- test_consignee_consigner_location.py
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `Branch` - 757 edges
2. `User` - 753 edges
3. `Tenant` - 285 edges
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

## Communities (200 total, 83 thin omitted)

### Community 0 - "utils.ts"
Cohesion: 0.05
Nodes (54): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse (+46 more)

### Community 1 - "tools.py"
Cohesion: 0.04
Nodes (88): Tenant, discard_active_lr_draft(), get_active_lr_draft(), get_job_guide_response(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+80 more)

### Community 2 - "settings/service.py"
Cohesion: 0.13
Nodes (20): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+12 more)

### Community 3 - "ai/router.py"
Cohesion: 0.02
Nodes (103): get_user_assigned_office_ids(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), get_authorized_navigation_catalog() (+95 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (49): DriverSettlementResponse, Config, TripAdvanceResponse, Config, TripContextFastagTrip, TripContextLROption, TripExpenseResponse, Config (+41 more)

### Community 5 - "typing"
Cohesion: 0.03
Nodes (72): get_current_user(), _serialize_auth_user(), build_user_navigation(), PlatformAdmin, WebhookEvent, create_subscription(), get_tenant_info(), list_plans() (+64 more)

### Community 6 - "session"
Cohesion: 0.12
Nodes (16): generate_lr_import_template(), test_db(), test_job_import_chronological_ordering_and_duplicates(), test_job_import_date_and_numeric_exceptions(), test_job_import_missing_mandatory_headers(), journal_session(), create_sample_lr_excel(), test_db() (+8 more)

### Community 7 - "misc/service.py"
Cohesion: 0.09
Nodes (45): ChargeHeadCreate, EmployeeMasterCreate, activate_employee_imprest(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+37 more)

### Community 8 - "Plan"
Cohesion: 0.08
Nodes (29): Plan, QuotaExceededException, clean_party_name(), handle_conversational_lr_booking(), resolve_or_create_consignee(), resolve_or_create_consigner(), resolve_or_create_location(), confirm_lr_draft() (+21 more)

### Community 9 - "hire-challan/page.tsx"
Cohesion: 0.06
Nodes (37): CompanyVehicleRecord, CompanyVehiclesPageProps, DriverOption, OwnerOption, BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption (+29 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.16
Nodes (25): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+17 more)

### Community 11 - "reports/service.py"
Cohesion: 0.08
Nodes (57): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse, BankReconClearRequest (+49 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (68): check_entitlement_limit(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint(), create_general_invoice_payment() (+60 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.08
Nodes (76): get_current_company_admin(), resolve_office_scope(), _csv_response(), delete_document(), delete_fastag_expense(), delete_trip_expense(), delete_tyre(), export_driver_ledger_csv() (+68 more)

### Community 14 - "get_company_setting"
Cohesion: 0.09
Nodes (41): CompanySettingUpdate, DLLookupResponse, EmailSettingUpdate, GSTLookupResponse, GSTTestResponse, PANLookupResponse, PANTestResponse, TaxApiCounterResponse (+33 more)

### Community 15 - "settings/service.py"
Cohesion: 0.09
Nodes (29): get_password_hash(), create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient() (+21 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (5): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (89): AppException, ArrivalReportCreate, CompanyVehicleUpdate, MarketVehicleCreate, MarketVehicleUpdate, OwnTruckChallanCloseRequest, _allocate_otc_number(), _build_search_variants() (+81 more)

### Community 19 - "test_issuing_office_system.py"
Cohesion: 0.15
Nodes (26): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+18 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (116): ResourceNotFoundException, list_staff_recipients(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response() (+108 more)

### Community 21 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (55): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem (+47 more)

### Community 22 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (66): create_manual_fastag_ledger(), ensure_fastag_ledger_hierarchy(), verify_and_heal_chart_of_accounts(), PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate (+58 more)

### Community 23 - "internal_wa/router.py"
Cohesion: 0.09
Nodes (24): _decode_wa_service_jwt(), _extract_service_token(), get_wa_acting_office(), get_wa_acting_user(), get_wa_public_base_url(), get_wa_service_secret(), is_allowed_wa_callback(), is_wa_internal_enabled() (+16 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (45): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerBase, ConsignerCreate (+37 more)

### Community 25 - "react"
Cohesion: 0.03
Nodes (137): Branch, CompanyBankAccount, INDIAN_BANKS, BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory (+129 more)

### Community 26 - "general-invoice/page.tsx"
Cohesion: 0.04
Nodes (67): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+59 more)

### Community 27 - "general/service.py"
Cohesion: 0.09
Nodes (52): create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type(), delete_billing_client(), delete_consignee() (+44 more)

### Community 28 - "LR"
Cohesion: 0.03
Nodes (89): _deserialize_auth_user(), _deser_role(), Entitlement, LRCreate, LRUpdate, create_lr(), get_all_jobs(), update_lr() (+81 more)

### Community 29 - "home/service.py"
Cohesion: 0.11
Nodes (37): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+29 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.08
Nodes (35): fy_date_bounds(), normalize_financial_year(), DriverLedgerReportItem, TripExpenseCategorySubtotal, TripExpenseRegisterItem, TripProfitabilityItem, TruckPnLSummary, create_document() (+27 more)

### Community 31 - "AsyncSession"
Cohesion: 0.12
Nodes (27): check_series(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+19 more)

### Community 32 - "get_or_create_party_account"
Cohesion: 0.10
Nodes (25): _ensure_all_company_vehicle_fastag_ledgers(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_or_create_party_account() (+17 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.07
Nodes (56): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+48 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.11
Nodes (20): ContraVoucherCreate, create_contra_voucher(), get_account_by_code(), update_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit() (+12 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (59): update_document(), update_fastag_expense(), update_service(), update_trip_advance(), update_trip_expense(), update_tyre(), update_vehicle_health(), CompanyVehicleAccountingCreate (+51 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "TestFASTagTracking"
Cohesion: 0.10
Nodes (10): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+2 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.05
Nodes (71): CompanyBankAccountResponse, VoucherCreate, _assert_voucher_balanced(), calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment() (+63 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.12
Nodes (27): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse, DLTestRequest (+19 more)

### Community 40 - "rag.py"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (159): CreditDebitNotesPage(), JournalVouchersPage(), loadData(), getSelectionStorageKey(), PurchaseRegisterPage(), loadPurchaseRegister(), loadSettings(), Consignment360Content() (+151 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (17): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+9 more)

### Community 43 - "test_issuing_office_system.py"
Cohesion: 0.29
Nodes (12): test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution(), test_office_scoped_transport_reports_and_accounts() (+4 more)

### Community 44 - "_run_safe"
Cohesion: 0.17
Nodes (20): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+12 more)

### Community 45 - "test_series_master_all_vouchers.py"
Cohesion: 0.22
Nodes (15): VehicleTypeCreate, VehicleTypeUpdate, SeriesMasterCreate, SeriesMasterUpdate, initialize_all_standard_series(), create_series_master(), delete_series_master(), update_series_master() (+7 more)

### Community 46 - "ForbiddenException"
Cohesion: 0.19
Nodes (23): get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), require_permission(), _check_permission(), ForbiddenException (+15 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (125): FastagLedgerPage(), AccountsOverviewPage(), ProformaInvoicePage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData (+117 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (58): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+50 more)

### Community 49 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 50 - "ensure_record_office_access"
Cohesion: 0.08
Nodes (70): resolve_write_office_id(), create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre() (+62 more)

### Community 51 - "transport/models.py"
Cohesion: 0.09
Nodes (15): add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), parse_iso_or_utc(), record_tracking_ping(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), track_fastag_vehicle() (+7 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (15): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance() (+7 more)

### Community 53 - "einvoicing/service.py"
Cohesion: 0.20
Nodes (12): get_gsp_provider(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn() (+4 more)

### Community 54 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.17
Nodes (14): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), _assert_trial_balance_zero_diff(), test_hire_challan_tds_separate_ledger_entries_indian_as(), test_market_vehicle_full_workflow_and_guards(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts() (+6 more)

### Community 57 - "excel_import.py"
Cohesion: 0.12
Nodes (10): get_real_voucher_usage(), generate_job_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+2 more)

### Community 58 - "errors.py"
Cohesion: 0.15
Nodes (6): DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, TenantInactiveException, ValidationException

### Community 59 - "cached_tenant_call"
Cohesion: 0.21
Nodes (19): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+11 more)

### Community 60 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 61 - "accounting.py"
Cohesion: 0.19
Nodes (16): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+8 more)

### Community 63 - "ChatMessage"
Cohesion: 0.06
Nodes (44): ChatMessage, ChatRequest, anyio_backend(), copilot_env(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved() (+36 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "test_branch_job_import.py"
Cohesion: 0.43
Nodes (7): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), list_locations_page(), create_sample_excel(), test_import_jobs_hq_vs_branch()

### Community 67 - "parser.py"
Cohesion: 0.26
Nodes (19): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+11 more)

### Community 68 - "fastag_import/service.py"
Cohesion: 0.15
Nodes (19): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+11 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "TrialBalancePage"
Cohesion: 0.40
Nodes (3): Balances(), GroupedBalance(), TrialBalancePage()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "pytest"
Cohesion: 0.02
Nodes (84): health_check(), root(), AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking() (+76 more)

### Community 73 - "clean_vehicle_number"
Cohesion: 0.12
Nodes (13): clean_vehicle_number(), GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db() (+5 more)

### Community 74 - "statements/router.py"
Cohesion: 0.23
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 75 - "TripExpense"
Cohesion: 0.15
Nodes (11): LinkedAdvanceSummaryItem, TripExpenseLineResponse, Config, _sum_expense_buckets(), _sum_expense_buckets_6(), _build_linked_advance_items(), preview_driver_settlement(), serialize_trip_expense() (+3 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "cn"
Cohesion: 0.03
Nodes (117): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), ActiveTab, DashboardPage() (+109 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "DataTable"
Cohesion: 0.06
Nodes (102): CompanyBankAccountsPage(), GeneralInvoicePage(), IssuingOfficesPage(), IRNListPage(), EmployeeImprestPage(), defaultInitialValues, EmployeeMasterPage(), EmployeeRecord (+94 more)

### Community 83 - "formatDate"
Cohesion: 0.04
Nodes (49): DrCrRow, FastagExpenseContent(), FastagExpensePage(), FastagImportPage(), FastagImportPageInner(), AccountDashboardPage(), compact, Dashboard (+41 more)

### Community 84 - "settings/router.py"
Cohesion: 0.10
Nodes (42): get_permissions_schema(), create_role(), list_roles(), map_user_to_list_item(), update_email_settings(), update_role(), update_series_category(), update_staff_recipient() (+34 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "otc-register/page.tsx"
Cohesion: 0.18
Nodes (14): AVAILABLE_COLUMNS, ColumnConfig, formatOfficeName(), getDefaultFinancialYearDates(), OTCRegisterPage(), OTCRegisterRow, toOtcPrintRecord(), VehicleOption (+6 more)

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
Nodes (23): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+15 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.16
Nodes (7): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), test_api_create_issuer_account_audit_resilience_and_error_sanitization(), _override_db(), test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard()

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "fastag_import/schemas.py"
Cohesion: 0.25
Nodes (14): _do(), FastagImportBatchResponse, FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse (+6 more)

### Community 100 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 104 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (36): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, build_system_prompt() (+28 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "matcher.py"
Cohesion: 0.27
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 143 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 178 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 181 - "GroupCompany"
Cohesion: 0.25
Nodes (4): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), GroupCompany

### Community 182 - "get_tenant_session_maker"
Cohesion: 0.21
Nodes (5): get_tenant_session_maker(), get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 183 - "get_api_center_setting"
Cohesion: 0.33
Nodes (9): sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection(), update_api_center_setting() (+1 more)

### Community 185 - "Account"
Cohesion: 0.06
Nodes (73): derive_financial_year(), _as_utc_dt(), get_master_ledger_summary(), list_billing_client_ledgers(), list_cash_account_ledgers(), list_combined_master_ledgers(), _party_ts(), list_company_bank_account_ledgers() (+65 more)

### Community 186 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 187 - "normalize_and_resolve_route_lanes"
Cohesion: 0.19
Nodes (10): create_billing_client(), create_consignee(), create_vendor(), _ensure_unique_party(), get_consignee(), normalize_and_resolve_route_lanes(), update_consignee(), update_vendor() (+2 more)

### Community 188 - "get_current_office"
Cohesion: 0.21
Nodes (7): get_current_office(), cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "test_activity_audit_log_system.py"
Cohesion: 0.11
Nodes (18): get_activity_filters_service(), get_activity_stats_service(), build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db() (+10 more)

### Community 192 - "test_performance_optimizations.py"
Cohesion: 0.16
Nodes (17): bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default(), _mark_redis_down() (+9 more)

### Community 194 - "User"
Cohesion: 0.07
Nodes (69): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+61 more)

### Community 196 - "test_consignee_consigner_location.py"
Cohesion: 0.24
Nodes (7): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, create_consigner(), db_session(), test_consignee_location_sync(), test_consigner_location_sync()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.09
Nodes (37): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+29 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1939 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **83 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `ensure_record_office_access` to `tools.py`, `settings/service.py`, `ai/router.py`, `typing`, `session`, `misc/service.py`, `Plan`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `settings/service.py`, `transport/service.py`, `test_issuing_office_system.py`, `transport/router.py`, `accounts/schemas.py`, `tenant_db/models.py`, `internal_wa/router.py`, `LR`, `home/service.py`, `AsyncSession`, `test_voucher_edit_e2e.py`, `fleet/schemas.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `test_issuing_office_system.py`, `_run_safe`, `test_series_master_all_vouchers.py`, `ForbiddenException`, `get_tenant_session_maker`, `test_transport_invoice_voucher_e2e.py`, `Account`, `excel_import.py`, `cached_tenant_call`, `get_current_office`, `test_activity_audit_log_system.py`, `ChatMessage`, `get_user_navigation`, `User`, `test_branch_job_import.py`, `test_consignee_consigner_location.py`, `test_performance_optimizations.py`, `pytest`, `statements/router.py`, `TripExpense`, `settings/router.py`, `get_voucher_by_id`, `fastag_import/schemas.py`, `test_loading_slip.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Are the 643 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 643 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `utils.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.04528158295281583 - nodes in this community are weakly interconnected._
- **Why does `User` connect `resolve_office_scope` to `tools.py`, `ai/router.py`, `typing`, `session`, `Plan`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `get_company_setting`, `settings/service.py`, `transport/service.py`, `test_issuing_office_system.py`, `transport/router.py`, `accounts/schemas.py`, `tenant_db/models.py`, `internal_wa/router.py`, `LR`, `home/service.py`, `AsyncSession`, `fleet/schemas.py`, `accounts/service.py`, `test_issuing_office_system.py`, `_run_safe`, `ForbiddenException`, `ensure_record_office_access`, `Account`, `cached_tenant_call`, `get_current_office`, `accounting.py`, `test_activity_audit_log_system.py`, `ChatMessage`, `get_user_navigation`, `User`, `parser.py`, `fastag_import/service.py`, `test_branch_job_import.py`, `test_performance_optimizations.py`, `pytest`, `statements/router.py`, `settings/router.py`, `get_voucher_by_id`, `fastag_import/schemas.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Are the 663 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 663 INFERRED edges - model-reasoned connections that need verification._
- **Should `tools.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03770423125261835 - nodes in this community are weakly interconnected._
# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 510 files · ~903,152 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6022 nodes · 26988 edges · 217 communities (111 shown, 106 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3754 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c8d082de`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- utils.ts
- accounts/schemas.py
- series_service.py
- accounts/schemas.py
- trip_service.py
- general/service.py
- misc/service.py
- hire-challan/page.tsx
- DataTable
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- reports/router.py
- get_company_setting
- VehicleOwner
- GstPanClient
- field_validator
- transport/service.py
- typing
- transport/router.py
- test_general_invoice_voucher_e2e.py
- BillingClient
- get_user_context
- general/schemas.py
- import_lrs_from_excel
- general-invoice/page.tsx
- excel_import.py
- Branch
- home/service.py
- fleet/service.py
- Tenant
- PurchaseBillCreate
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
- tenant_db/models.py
- _run_safe
- state-select.tsx
- ai/router.py
- PageHeader
- normal-purchase/page.tsx
- statements/service.py
- User
- test_branch_job_import.py
- FreightTigerClient
- AsyncSession
- VehicleDocument
- errors.py
- test_series_master_all_vouchers.py
- test_party_duplicate_filters
- accounting.py
- test_company_nature.py
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- parser.py
- fastag_import/service.py
- Client Component Flow (2)
- TrialBalancePage
- Client Component Flow (3)
- AIDraftStore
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
- test_transport_invoice_voucher_e2e.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- einvoicing/service.py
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
- resolve_freight_tiger_token
- test_ai_phase3_lr_creation.py
- GSPProviderInterface
- test_eway_bill_fetch.py
- BaseDraftBackend
- RedisDraftBackend
- log_activity
- InMemoryDraftBackend
- AsyncSession
- test_loading_slip.py
- Any
- update_tyre
- test_clean_hq_provisioning_and_no_null_rows
- cancel_irn
- db_session
- theme-context.tsx
- get_group_company_ledger
- test_live_api.py
- otc-register/page.tsx
- formatDate
- normalize_val
- db_session
- toast-provider.tsx
- scripts
- tailwindcss

## God Nodes (most connected - your core abstractions)
1. `User` - 754 edges
2. `Branch` - 739 edges
3. `Tenant` - 286 edges
4. `apiClient()` - 243 edges
5. `PageHeader()` - 228 edges
6. `resolve_office_scope()` - 218 edges
7. `AppException` - 212 edges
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
- `fastag_session()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_fastag_expense_e2e.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (217 total, 106 thin omitted)

### Community 0 - "utils.ts"
Cohesion: 0.05
Nodes (54): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse (+46 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (37): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem, CompanyBankAccountBase (+29 more)

### Community 2 - "series_service.py"
Cohesion: 0.17
Nodes (16): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), check_series_status(), compute_series_display_data(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+8 more)

### Community 3 - "accounts/schemas.py"
Cohesion: 0.05
Nodes (73): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), _as_utc_dt(), create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds() (+65 more)

### Community 4 - "trip_service.py"
Cohesion: 0.08
Nodes (56): DriverSettlementPreviewResponse, DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip (+48 more)

### Community 6 - "general/service.py"
Cohesion: 0.08
Nodes (55): create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type(), delete_billing_client(), delete_consignee() (+47 more)

### Community 7 - "misc/service.py"
Cohesion: 0.04
Nodes (95): ensure_fastag_ledger_hierarchy(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+87 more)

### Community 8 - "hire-challan/page.tsx"
Cohesion: 0.06
Nodes (37): CompanyVehicleRecord, CompanyVehiclesPageProps, DriverOption, OwnerOption, BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption (+29 more)

### Community 9 - "DataTable"
Cohesion: 0.06
Nodes (102): CompanyBankAccountsPage(), GeneralInvoicePage(), IssuingOfficesPage(), IRNListPage(), EmployeeImprestPage(), defaultInitialValues, EmployeeMasterPage(), EmployeeRecord (+94 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.16
Nodes (24): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+16 more)

### Community 11 - "reports/service.py"
Cohesion: 0.06
Nodes (64): get_account_net_dr_balance(), get_issuer_account_wallet_summary(), FastagIssuerAccountCreate, AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption (+56 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (71): check_entitlement_limit(), is_admin_user(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+63 more)

### Community 13 - "reports/router.py"
Cohesion: 0.12
Nodes (32): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+24 more)

### Community 14 - "get_company_setting"
Cohesion: 0.13
Nodes (34): TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches() (+26 more)

### Community 15 - "VehicleOwner"
Cohesion: 0.16
Nodes (13): create_arrival_report(), create_vehicle_owner(), delete_arrival_report(), get_all_arrival_reports(), get_all_vehicle_owners(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report() (+5 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (73): AppException, get_pending_otcs(), OwnTruckChallanCloseRequest, _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), check_and_deduct_fastag_credit() (+65 more)

### Community 19 - "typing"
Cohesion: 0.02
Nodes (119): _deserialize_auth_user(), get_current_office(), get_current_user(), _serialize_auth_user(), build_user_navigation(), get_me(), login(), logout() (+111 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (101): resolve_office_scope(), ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response() (+93 more)

### Community 21 - "test_general_invoice_voucher_e2e.py"
Cohesion: 0.09
Nodes (33): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+25 more)

### Community 22 - "BillingClient"
Cohesion: 0.06
Nodes (23): _load_accs(), seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), BillingClient, TaxCategory, e2e_session(), e2e_session(), compliance_session() (+15 more)

### Community 23 - "get_user_context"
Cohesion: 0.16
Nodes (10): get_wa_acting_office(), resolve_wa_office_ids(), get_loading_slips_by_date(), get_lr_count(), get_pending_pods(), get_user_context(), list_tenant_users_for_linking(), list_tenants_for_wa_admin() (+2 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.08
Nodes (52): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+44 more)

### Community 25 - "import_lrs_from_excel"
Cohesion: 0.16
Nodes (12): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), create_sample_lr_excel(), test_db(), test_lr_import_chronological_ordering_and_job_autocreation(), test_lr_import_continues_from_last_series_count(), test_lr_import_date_and_numeric_exceptions() (+4 more)

### Community 26 - "general-invoice/page.tsx"
Cohesion: 0.04
Nodes (67): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+59 more)

### Community 27 - "excel_import.py"
Cohesion: 0.11
Nodes (10): canonical_series_token(), extract_sequence_number(), _strip_leading_month(), import_jobs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+2 more)

### Community 28 - "Branch"
Cohesion: 0.13
Nodes (42): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+34 more)

### Community 29 - "home/service.py"
Cohesion: 0.07
Nodes (50): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+42 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.08
Nodes (36): update_document(), update_service(), CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, RepairServiceCreate, RepairServiceUpdate (+28 more)

### Community 31 - "Tenant"
Cohesion: 0.03
Nodes (80): Plan, PlatformAdmin, Tenant, WebhookEvent, process_razorpay_webhook_event(), handle_conversational_job_booking(), detect_language(), get_authorized_navigation_catalog() (+72 more)

### Community 32 - "PurchaseBillCreate"
Cohesion: 0.08
Nodes (29): BTHPaymentCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), Vendor (+21 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.05
Nodes (67): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+59 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.09
Nodes (32): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_journal_voucher(), get_account_by_code(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal() (+24 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.11
Nodes (36): DriverSettlementCreate, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase, RepairServiceResponse, Config (+28 more)

### Community 36 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 37 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (12): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+4 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.05
Nodes (78): CompanyBankAccountResponse, VoucherCreate, _assert_voucher_balanced(), calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment() (+70 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.11
Nodes (41): update_branch_details(), update_email(), update_fastag_cooldown(), update_user_account(), ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse (+33 more)

### Community 40 - "rag.py"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (159): CreditDebitNotesPage(), JournalVouchersPage(), loadData(), getSelectionStorageKey(), PurchaseRegisterPage(), loadPurchaseRegister(), loadSettings(), Consignment360Content() (+151 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.15
Nodes (20): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+12 more)

### Community 43 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (101): _deser_role(), Entitlement, validate_and_update_hc_draft(), confirm_job_draft(), ConfirmJobDraftRequest, HireChallanCreate, JobCreate, JobUpdate (+93 more)

### Community 44 - "_run_safe"
Cohesion: 0.23
Nodes (17): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+9 more)

### Community 45 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 46 - "ai/router.py"
Cohesion: 0.02
Nodes (130): get_user_assigned_office_ids(), build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text() (+122 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (125): FastagLedgerPage(), AccountsOverviewPage(), ProformaInvoicePage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData (+117 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (58): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+50 more)

### Community 49 - "statements/service.py"
Cohesion: 0.13
Nodes (32): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+24 more)

### Community 50 - "User"
Cohesion: 0.08
Nodes (75): resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+67 more)

### Community 51 - "test_branch_job_import.py"
Cohesion: 0.24
Nodes (9): list_consignees(), list_consigners(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates(), test_job_import_date_and_numeric_exceptions(), test_job_import_missing_mandatory_headers() (+1 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.05
Nodes (22): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, add_sim_trip_comment(), check_and_deduct_sim_credit(), check_sim_wallet_balance() (+14 more)

### Community 54 - "AsyncSession"
Cohesion: 0.11
Nodes (26): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+18 more)

### Community 55 - "VehicleDocument"
Cohesion: 0.47
Nodes (6): create_document(), VehicleDocumentBase, VehicleDocumentCreate, VehicleDocumentResponse, Config, create_document()

### Community 58 - "errors.py"
Cohesion: 0.18
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 59 - "test_series_master_all_vouchers.py"
Cohesion: 0.22
Nodes (12): SeriesMasterCreate, get_real_voucher_usage(), initialize_all_standard_series(), create_series_master(), delete_series_master(), update_series_master(), test_delete_series_rules_used_and_automatic_replacement(), test_initialize_all_standard_series() (+4 more)

### Community 60 - "test_party_duplicate_filters"
Cohesion: 0.17
Nodes (11): create_billing_client(), create_consignee(), create_vendor(), _ensure_unique_party(), get_consignee(), list_vendors(), normalize_and_resolve_route_lanes(), update_consignee() (+3 more)

### Community 61 - "accounting.py"
Cohesion: 0.15
Nodes (19): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts() (+11 more)

### Community 62 - "test_company_nature.py"
Cohesion: 0.15
Nodes (6): update_company(), CompanySettingUpdate, update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

### Community 63 - "ChatMessage"
Cohesion: 0.05
Nodes (44): ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved(), test_find_vehicle_dl01_searches_both_masters_and_lrs() (+36 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 67 - "parser.py"
Cohesion: 0.30
Nodes (16): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+8 more)

### Community 68 - "fastag_import/service.py"
Cohesion: 0.13
Nodes (23): StatementParseResult, _do(), _do(), _do(), _do(), _do(), _do(), FastagImportBatchResponse (+15 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "TrialBalancePage"
Cohesion: 0.40
Nodes (3): Balances(), GroupedBalance(), TrialBalancePage()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 75 - "fleet/router.py"
Cohesion: 0.09
Nodes (52): create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), _csv_response(), delete_document(), delete_fastag_expense() (+44 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "auth.ts"
Cohesion: 0.03
Nodes (117): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), ActiveTab, DashboardPage() (+109 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "DataTable"
Cohesion: 0.03
Nodes (137): Branch, CompanyBankAccount, INDIAN_BANKS, BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory (+129 more)

### Community 83 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 84 - "settings/router.py"
Cohesion: 0.04
Nodes (101): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+93 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.19
Nodes (12): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split() (+4 more)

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

### Community 95 - "einvoicing/service.py"
Cohesion: 0.19
Nodes (13): get_gsp_provider(), get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher() (+5 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard"
Cohesion: 0.50
Nodes (3): export_report_to_csv_bytes(), get_fastag_reports_overview(), _do()

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "fastag_import/schemas.py"
Cohesion: 0.27
Nodes (12): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+4 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.05
Nodes (23): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, rewrite_followup_query() (+15 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 183 - "resolve_freight_tiger_token"
Cohesion: 0.32
Nodes (5): resolve_freight_tiger_token(), sanitize_ft_base_url(), update_api_center(), get_api_center_setting(), update_api_center_setting()

### Community 184 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.02
Nodes (100): _default_locations_seeded(), _insert_missing_default_locations(), normalize_tenant_locations(), seed_default_locations(), QuotaExceededException, AIDraft, compute_canonical_hash(), build_job_preview_card() (+92 more)

### Community 188 - "test_eway_bill_fetch.py"
Cohesion: 0.18
Nodes (12): CompanyVehicleUpdate, MarketVehicleCreate, create_company_vehicle(), create_market_vehicle(), delete_market_vehicle(), _ensure_unique_vehicle(), fetch_live_eway_bill(), format_ewb_date() (+4 more)

### Community 191 - "log_activity"
Cohesion: 0.08
Nodes (35): get_current_company_admin(), get_effective_role(), _matches_permission(), require_any_permission(), _check_any(), require_permission(), _check_permission(), EntitlementLockedException (+27 more)

### Community 193 - "AsyncSession"
Cohesion: 0.31
Nodes (10): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_otc_register(), get_pending_hc(), get_pending_otc() (+2 more)

### Community 194 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 196 - "update_tyre"
Cohesion: 0.27
Nodes (10): create_tyre(), update_tyre(), TyreBase, TyreCreate, TyreResponse, Config, TyreUpdate, create_tyre() (+2 more)

### Community 197 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 198 - "cancel_irn"
Cohesion: 0.36
Nodes (5): cancel_irn(), generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 201 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 202 - "get_group_company_ledger"
Cohesion: 0.25
Nodes (4): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), GroupCompany

### Community 203 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 205 - "otc-register/page.tsx"
Cohesion: 0.18
Nodes (14): AVAILABLE_COLUMNS, ColumnConfig, formatOfficeName(), getDefaultFinancialYearDates(), OTCRegisterPage(), OTCRegisterRow, toOtcPrintRecord(), VehicleOption (+6 more)

### Community 206 - "formatDate"
Cohesion: 0.04
Nodes (49): DrCrRow, FastagExpenseContent(), FastagExpensePage(), FastagImportPage(), FastagImportPageInner(), AccountDashboardPage(), compact, Dashboard (+41 more)

### Community 210 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 214 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 216 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1959 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **106 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `User` to `accounts/schemas.py`, `series_service.py`, `accounts/schemas.py`, `misc/service.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `reports/router.py`, `get_company_setting`, `VehicleOwner`, `transport/service.py`, `typing`, `transport/router.py`, `test_general_invoice_voucher_e2e.py`, `BillingClient`, `get_user_context`, `general/schemas.py`, `import_lrs_from_excel`, `excel_import.py`, `Branch`, `home/service.py`, `fleet/service.py`, `Tenant`, `PurchaseBillCreate`, `test_voucher_edit_e2e.py`, `fleet/schemas.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `tenant_db/models.py`, `_run_safe`, `ai/router.py`, `statements/service.py`, `test_branch_job_import.py`, `AsyncSession`, `VehicleDocument`, `test_ai_phase3_lr_creation.py`, `resolve_freight_tiger_token`, `test_profile_and_notifications_resilience.py`, `test_series_master_all_vouchers.py`, `test_eway_bill_fetch.py`, `test_company_nature.py`, `log_activity`, `ChatMessage`, `AsyncSession`, `test_loading_slip.py`, `update_tyre`, `test_clean_hq_provisioning_and_no_null_rows`, `cancel_irn`, `fleet/router.py`, `settings/router.py`, `test_transport_invoice_voucher_e2e.py`, `fastag_import/schemas.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 647 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 647 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `utils.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.04528158295281583 - nodes in this community are weakly interconnected._
- **Why does `User` connect `accounts/router.py` to `accounts/schemas.py`, `accounts/schemas.py`, `misc/service.py`, `transport_reports/service.py`, `reports/service.py`, `reports/router.py`, `get_company_setting`, `typing`, `transport/router.py`, `BillingClient`, `get_user_context`, `import_lrs_from_excel`, `Branch`, `home/service.py`, `fleet/service.py`, `Tenant`, `PurchaseBillCreate`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `tenant_db/models.py`, `_run_safe`, `ai/router.py`, `User`, `test_branch_job_import.py`, `AsyncSession`, `VehicleDocument`, `test_ai_phase3_lr_creation.py`, `resolve_freight_tiger_token`, `test_eway_bill_fetch.py`, `accounting.py`, `test_company_nature.py`, `log_activity`, `ChatMessage`, `AsyncSession`, `fastag_import/service.py`, `update_tyre`, `cancel_irn`, `test_clean_hq_provisioning_and_no_null_rows`, `fleet/router.py`, `settings/router.py`, `fastag_import/schemas.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Are the 624 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 624 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08527131782945736 - nodes in this community are weakly interconnected._
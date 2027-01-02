# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 510 files · ~903,243 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6010 nodes · 27125 edges · 200 communities (114 shown, 86 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 4021 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `12174b47`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- cn
- test_market_and_own_vehicle_e2e.py
- series_service.py
- Account
- trip_service.py
- ai/router.py
- general/service.py
- misc/service.py
- Badge
- main.py
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- reports/router.py
- get_company_setting
- Job
- GstPanClient
- field_validator
- transport/service.py
- pytest
- transport/router.py
- test_general_invoice_voucher_e2e.py
- test_loading_slip.py
- auth/dependencies.py
- general/schemas.py
- session
- control/service.py
- test_home_ledger_nav_and_combined_recently_updated_order
- fleet/router.py
- home/service.py
- fleet/service.py
- tools.py
- Vendor
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/schemas.py
- package.json
- TestFASTagTracking
- accounts/service.py
- fastag-import-workspace.tsx
- test_ai_perfect_tms_enhancements.py
- consignment-360/page.tsx
- fastag_expense_service.py
- Location
- fastag_import/router.py
- branches/page.tsx
- test_ai_real_db_integration.py
- apiClient
- normal-purchase/page.tsx
- statements/service.py
- User
- settings/service.py
- FreightTigerClient
- AsyncSession
- tenant_db/models.py
- lr-register/page.tsx
- AsyncSession
- einvoicing/service.py
- log_user_activity
- statements/router.py
- accounting.py
- test_company_nature.py
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- transport/models.py
- parser.py
- fastag-import-workspace.tsx
- Client Component Flow (2)
- GSPProviderInterface
- Client Component Flow (3)
- knowledge.py
- hire-challan/page.tsx
- balance-sheet/page.tsx
- fleet/router.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- auth.ts
- gps-tracking-map.tsx
- DataTable
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- Any
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_gps_tracking.py
- test_transport_invoice_voucher_e2e.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- test_consignee_consigner_location.py
- Docker Compose.Yml Component Flow (8)
- list_vendors
- Multi-Tenant Auth & Permissions (9)
- transport-invoice/page.tsx
- email_service.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- settings/roles/page.tsx
- ArrivalReport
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
- get_permissions_schema
- StaffEmailRecipient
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
- get_group_company_ledger
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- bank-reconciliation/page.tsx
- _cached_home_call
- BranchUpdate
- Decimal
- update_email_settings
- discard_active_lr_draft
- AIDraft
- UserOfficeAssignment
- LR
- test_clean_hq_provisioning_and_no_null_rows
- test_profile_and_notifications_resilience.py
- test_live_api.py
- lr-booking/page.tsx
- Tenant

## God Nodes (most connected - your core abstractions)
1. `Branch` - 757 edges
2. `User` - 754 edges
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
- `create_ath_payment()` --uses--> `ATHPaymentCreate`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/accounts/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (200 total, 86 thin omitted)

### Community 0 - "cn"
Cohesion: 0.03
Nodes (117): ApiCenterData, TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData, FastagWalletTxn (+109 more)

### Community 1 - "test_market_and_own_vehicle_e2e.py"
Cohesion: 0.26
Nodes (11): BTHPaymentCreate, CompanyVehicleAccountingCreate, DriverSettlementCreate, post_company_vehicle_accounting_entry(), CompanyVehicleCreate, DriverCreate, OwnTruckChallanCreate, _assert_trial_balance_zero_diff() (+3 more)

### Community 2 - "series_service.py"
Cohesion: 0.09
Nodes (32): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+24 more)

### Community 3 - "Account"
Cohesion: 0.05
Nodes (72): _as_utc_dt(), create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail() (+64 more)

### Community 4 - "trip_service.py"
Cohesion: 0.08
Nodes (59): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+51 more)

### Community 5 - "ai/router.py"
Cohesion: 0.03
Nodes (68): build_hc_preview_card(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), build_job_preview_card(), is_instructional_job_inquiry() (+60 more)

### Community 6 - "general/service.py"
Cohesion: 0.09
Nodes (53): create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type(), delete_billing_client(), delete_consignee() (+45 more)

### Community 7 - "misc/service.py"
Cohesion: 0.07
Nodes (71): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+63 more)

### Community 8 - "Badge"
Cohesion: 0.04
Nodes (48): Branch, CompanyBankAccount, INDIAN_BANKS, BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory (+40 more)

### Community 9 - "main.py"
Cohesion: 0.05
Nodes (18): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+10 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (35): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_otc_register(), get_pending_hc(), get_pending_otc() (+27 more)

### Community 11 - "reports/service.py"
Cohesion: 0.09
Nodes (55): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse, BankReconClearRequest (+47 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (78): check_entitlement_limit(), resolve_office_scope(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+70 more)

### Community 13 - "reports/router.py"
Cohesion: 0.22
Nodes (18): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+10 more)

### Community 14 - "get_company_setting"
Cohesion: 0.12
Nodes (39): sanitize_ft_base_url(), get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch() (+31 more)

### Community 15 - "Job"
Cohesion: 0.08
Nodes (34): JobCreate, JobUpdate, LRCreate, LRUpdate, create_job(), create_lr(), get_all_jobs(), _serialize_lr_invoice_items() (+26 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (6): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (76): AppException, MarketVehicleCreate, MarketVehicleUpdate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan() (+68 more)

### Community 19 - "pytest"
Cohesion: 0.04
Nodes (48): AIDraft, AIDraftStore, validate_and_update_hc_draft(), validate_and_update_job_draft(), handle_conversational_lr_booking(), confirm_lr_draft(), ConfirmLRDraftRequest, HireChallanCreate (+40 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (115): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response() (+107 more)

### Community 21 - "test_general_invoice_voucher_e2e.py"
Cohesion: 0.09
Nodes (34): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+26 more)

### Community 22 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 23 - "auth/dependencies.py"
Cohesion: 0.07
Nodes (46): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), require_permission(), _check_permission() (+38 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (43): BillingClientCreate, BillingClientRef, BillingClientUpdate, ConsigneeCreate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate, GroupCompanyLedgerResponse (+35 more)

### Community 25 - "session"
Cohesion: 0.06
Nodes (32): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+24 more)

### Community 26 - "control/service.py"
Cohesion: 0.04
Nodes (55): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+47 more)

### Community 28 - "fleet/router.py"
Cohesion: 0.09
Nodes (37): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), post_company_vehicle_accounting() (+29 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (30): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+22 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.09
Nodes (33): update_service(), update_vehicle_health(), CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, RepairServiceCreate, RepairServiceUpdate, TripProfitabilityItem (+25 more)

### Community 31 - "tools.py"
Cohesion: 0.06
Nodes (48): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), get_active_lr_draft(), get_bulk_pii_refusal_message(), stream_chat_with_copilot(), event_generator(), NavigationSuggestion, StructuredCard (+40 more)

### Community 32 - "Vendor"
Cohesion: 0.05
Nodes (36): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), get_open_bills_for_vendor(), TaxCategory (+28 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.06
Nodes (56): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+48 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.05
Nodes (70): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem, CompanyBankAccountBase (+62 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.11
Nodes (35): DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase, RepairServiceResponse, Config (+27 more)

### Community 36 - "package.json"
Cohesion: 0.06
Nodes (42): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, framer-motion@^13.4.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10 (+34 more)

### Community 37 - "TestFASTagTracking"
Cohesion: 0.14
Nodes (4): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates()

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (73): CompanyBankAccountCreate, CompanyBankAccountResponse, _assert_voucher_balanced(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment(), create_bth_payment() (+65 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.10
Nodes (35): ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest (+27 more)

### Community 40 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (38): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+30 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (138): DrCrRow, INSTRUMENT_OPTIONS, PAYMENT_TYPE_OPTIONS, TRANSACTION_TYPE_OPTIONS, EMPTY_LINE, EXPENSE_CATEGORIES, ExpenseLineRow, PAYMENT_MODES (+130 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.20
Nodes (16): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+8 more)

### Community 43 - "Location"
Cohesion: 0.05
Nodes (45): _deserialize_auth_user(), _deser_role(), Entitlement, BankStatementImport, BankStatementLine, CompanyVehicle, Consignee, Consigner (+37 more)

### Community 44 - "fastag_import/router.py"
Cohesion: 0.05
Nodes (64): StatementParseResult, export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), create_issuer_account(), _do(), discard_unposted_batch(), export_fastag_report() (+56 more)

### Community 45 - "branches/page.tsx"
Cohesion: 0.13
Nodes (17): BranchItem, IssuingOfficesPage(), ProfileBranchRedirect(), CountrySelect(), CountrySelectProps, GstinInput(), StateSelect(), StateSelectProps (+9 more)

### Community 46 - "test_ai_real_db_integration.py"
Cohesion: 0.11
Nodes (9): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), anyio_backend() (+1 more)

### Community 47 - "apiClient"
Cohesion: 0.05
Nodes (137): CompanyBankAccountsPage(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), ProformaInvoicePage(), DLApiPage(), RCApiPage() (+129 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (60): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+52 more)

### Community 49 - "statements/service.py"
Cohesion: 0.08
Nodes (56): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config() (+48 more)

### Community 50 - "User"
Cohesion: 0.06
Nodes (103): ensure_record_office_access(), resolve_or_create_job_location(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+95 more)

### Community 51 - "settings/service.py"
Cohesion: 0.11
Nodes (22): list_series_categories(), create_new_role(), create_new_user(), create_series_category(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), get_activity_filters_service() (+14 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.09
Nodes (9): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, close_sim_trip(), create_sim_trip(), TestSimOperatorAndRealData (+1 more)

### Community 54 - "AsyncSession"
Cohesion: 0.14
Nodes (30): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+22 more)

### Community 55 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (75): get_current_office(), get_current_user(), _serialize_auth_user(), get_me(), get_user_navigation(), login(), logout(), refresh_token() (+67 more)

### Community 56 - "lr-register/page.tsx"
Cohesion: 0.12
Nodes (17): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, TABLE_COLUMNS, AVAILABLE_COLUMNS (+9 more)

### Community 57 - "AsyncSession"
Cohesion: 0.18
Nodes (18): create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+10 more)

### Community 58 - "einvoicing/service.py"
Cohesion: 0.13
Nodes (18): get_gsp_provider(), cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), CancelIRNRequest (+10 more)

### Community 59 - "log_user_activity"
Cohesion: 0.27
Nodes (9): update_role(), update_series_category(), update_user(), RoleUpdate, SeriesCategoryUpdate, UserUpdate, update_existing_role(), update_existing_user() (+1 more)

### Community 60 - "statements/router.py"
Cohesion: 0.25
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 61 - "accounting.py"
Cohesion: 0.19
Nodes (17): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+9 more)

### Community 62 - "test_company_nature.py"
Cohesion: 0.25
Nodes (5): update_company(), CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 63 - "ChatMessage"
Cohesion: 0.06
Nodes (46): build_how_to_lr_response(), chat_with_copilot(), get_blocked_delete_message(), get_capabilities_list_markdown(), get_lr_explanation_markdown(), get_lr_guide_response(), ChatMessage, ChatRequest (+38 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "transport/models.py"
Cohesion: 0.06
Nodes (22): check_and_deduct_sim_credit(), check_sim_wallet_balance(), create_pod_record(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), verify_pod_record(), FastagCooldown (+14 more)

### Community 67 - "parser.py"
Cohesion: 0.17
Nodes (19): build_dedup_key(), compute_fallback_hash(), match_batch_rows(), classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv() (+11 more)

### Community 68 - "fastag-import-workspace.tsx"
Cohesion: 0.19
Nodes (15): FastagImportPage(), FastagImportPageInner(), FastagImportReportsPanel(), ReportsPanelProps, FastagImportWorkspace(), getRowPlateKey(), MAPPING_FIELDS, rowHasNonVehicleQuestion() (+7 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "knowledge.py"
Cohesion: 0.11
Nodes (14): build_system_prompt(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response() (+6 more)

### Community 73 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 74 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 75 - "fleet/router.py"
Cohesion: 0.11
Nodes (32): _csv_response(), delete_document(), delete_fastag_expense(), delete_trip_expense(), delete_tyre(), export_driver_ledger_csv(), export_trip_profitability_csv(), export_truck_pnl_csv() (+24 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "auth.ts"
Cohesion: 0.03
Nodes (105): DashboardLayout(), WorkspaceCanvas(), UserAccountPage(), UserProfileData, MonthlyPnLItem, MonthlyPnLPage(), MonthlyPnLResponse, ButtonOnDeny() (+97 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.09
Nodes (25): metadata, RootLayout(), viewport, buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute() (+17 more)

### Community 80 - "DataTable"
Cohesion: 0.03
Nodes (171): BillingClientItem, LedgerEntry, VoucherRecord, CompanyNatureResponse, EInvoiceRecord, EInvoiceRecord, TaxpayerDetails, EmployeeRecord (+163 more)

### Community 83 - "Any"
Cohesion: 0.18
Nodes (4): BillingClientBase, BillingClientResponse, ConsigneeBase, ConsigneeResponse

### Community 84 - "settings/router.py"
Cohesion: 0.14
Nodes (34): get_email_settings(), list_roles(), list_users(), map_user_to_list_item(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption (+26 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (19): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+11 more)

### Community 88 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.18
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

### Community 95 - "test_consignee_consigner_location.py"
Cohesion: 0.23
Nodes (9): ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee(), update_consignee(), db_session(), test_consignee_location_sync() (+1 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "list_vendors"
Cohesion: 0.19
Nodes (9): create_billing_client(), create_consigner(), create_vendor(), _ensure_unique_party(), list_vendors(), normalize_and_resolve_route_lanes(), update_vendor(), test_vendor_full_lifecycle() (+1 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "transport-invoice/page.tsx"
Cohesion: 0.17
Nodes (10): BillAllocationItem, BillingClientRecord, BranchRecord, ChargeHeadRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord (+2 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 104 - "ArrivalReport"
Cohesion: 0.20
Nodes (9): create_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), update_arrival_report(), ArrivalReport, test_arrival_lr_options_and_auto_series(), test_create_and_update_arrival_report() (+1 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "StaffEmailRecipient"
Cohesion: 0.27
Nodes (7): update_staff_recipient(), StaffRecipientUpdate, create_staff_recipient(), _format_recipient_response(), list_staff_recipients(), update_staff_recipient(), StaffEmailRecipient

### Community 178 - "get_group_company_ledger"
Cohesion: 0.22
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), list_group_companies(), update_group_company(), GroupCompany

### Community 181 - "bank-reconciliation/page.tsx"
Cohesion: 0.22
Nodes (6): BankReconAccountOption, BankReconAuditItem, BankReconciliationPage(), BankReconciliationResponse, BankReconTransaction, getSelectionStorageKey()

### Community 182 - "_cached_home_call"
Cohesion: 0.50
Nodes (7): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope()

### Community 184 - "Decimal"
Cohesion: 0.07
Nodes (18): compute_canonical_hash(), normalize_val(), clean_party_name(), is_instructional_inquiry(), is_lr_booking_intent(), parse_lr_entities_from_text(), resolve_or_create_consignee(), resolve_or_create_consigner() (+10 more)

### Community 185 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 190 - "AIDraft"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "UserOfficeAssignment"
Cohesion: 0.09
Nodes (20): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserActivity, UserOfficeAssignment, audit_db() (+12 more)

### Community 194 - "LR"
Cohesion: 0.14
Nodes (19): get_all_lrs(), LR, SeriesCategory, test_session(), test_session(), fastag_session(), test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden() (+11 more)

### Community 197 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 199 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.29
Nodes (3): get_fastag_wallet_info(), test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 203 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 206 - "lr-booking/page.tsx"
Cohesion: 0.04
Nodes (66): LoginPage(), PlanOption, PLANS, SignupPage(), ActivityLog, ActivityStats, FilterOptions, FastagTripSummary (+58 more)

### Community 208 - "Tenant"
Cohesion: 0.04
Nodes (76): Plan, PlatformAdmin, Tenant, QuotaExceededException, handle_conversational_hc_booking(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_party() (+68 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1947 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **86 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `User` to `test_market_and_own_vehicle_e2e.py`, `series_service.py`, `Account`, `ai/router.py`, `misc/service.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `reports/router.py`, `get_company_setting`, `StaffEmailRecipient`, `Job`, `transport/service.py`, `pytest`, `transport/router.py`, `test_general_invoice_voucher_e2e.py`, `test_loading_slip.py`, `auth/dependencies.py`, `session`, `control/service.py`, `test_home_ledger_nav_and_combined_recently_updated_order`, `fleet/router.py`, `home/service.py`, `fleet/service.py`, `tools.py`, `Vendor`, `test_voucher_edit_e2e.py`, `fleet/schemas.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `test_ai_perfect_tms_enhancements.py`, `Location`, `fastag_import/router.py`, `test_ai_real_db_integration.py`, `settings/service.py`, `_cached_home_call`, `tenant_db/models.py`, `Decimal`, `AsyncSession`, `discard_active_lr_draft`, `einvoicing/service.py`, `AsyncSession`, `update_email_settings`, `test_company_nature.py`, `ChatMessage`, `log_user_activity`, `statements/router.py`, `UserOfficeAssignment`, `transport/models.py`, `LR`, `test_clean_hq_provisioning_and_no_null_rows`, `test_profile_and_notifications_resilience.py`, `knowledge.py`, `fleet/router.py`, `Tenant`, `settings/router.py`, `test_transport_invoice_voucher_e2e.py`, `test_consignee_consigner_location.py`, `ArrivalReport`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Are the 643 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 643 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `cn` be split into smaller, more focused modules?**
  _Cohesion score 0.026756152125279643 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `Account`, `ai/router.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `reports/router.py`, `get_company_setting`, `StaffEmailRecipient`, `Job`, `transport/service.py`, `pytest`, `auth/dependencies.py`, `session`, `control/service.py`, `test_home_ledger_nav_and_combined_recently_updated_order`, `fleet/router.py`, `fleet/service.py`, `tools.py`, `Vendor`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `test_ai_perfect_tms_enhancements.py`, `Location`, `fastag_import/router.py`, `test_ai_real_db_integration.py`, `statements/service.py`, `User`, `settings/service.py`, `_cached_home_call`, `tenant_db/models.py`, `Decimal`, `AsyncSession`, `einvoicing/service.py`, `discard_active_lr_draft`, `AsyncSession`, `accounting.py`, `test_company_nature.py`, `ChatMessage`, `update_email_settings`, `log_user_activity`, `statements/router.py`, `UserOfficeAssignment`, `transport/models.py`, `LR`, `test_clean_hq_provisioning_and_no_null_rows`, `knowledge.py`, `fleet/router.py`, `Tenant`, `settings/router.py`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Are the 663 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 663 INFERRED edges - model-reasoned connections that need verification._
- **Should `series_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09370199692780339 - nodes in this community are weakly interconnected._
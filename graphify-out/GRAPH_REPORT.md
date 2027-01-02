# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 509 files · ~903,110 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6016 nodes · 26919 edges · 201 communities (108 shown, 93 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3697 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7c890c2c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- pytest
- series_service.py
- test_company_bank_accounts_comprehensive_lifecycle
- trip_service.py
- ai/router.py
- general/service.py
- misc/service.py
- lr_draft_service.py
- User
- transport_reports/service.py
- Account
- accounts/router.py
- test_activity_audit_log_system.py
- profile/service.py
- create_lr
- GstPanClient
- field_validator
- transport/service.py
- pytest
- transport/router.py
- main.py
- ForbiddenException
- general/schemas.py
- Job
- control/service.py
- test_ai_perfect_tms_enhancements.py
- fastag_import/router.py
- home/service.py
- fleet/service.py
- tools.py
- accounts/schemas.py
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/service.py
- package.json
- profile/router.py
- accounts/service.py
- TestFASTagTracking
- StructuredCard
- utils.ts
- fastag_expense_service.py
- tenant_db/models.py
- accounting.py
- dependencies
- profile/router.py
- normal-purchase/page.tsx
- statements/service.py
- Branch
- settings/service.py
- FreightTigerClient
- .__init__
- AsyncSession
- AsyncSession
- einvoicing/router.py
- ArrivalReport
- auth.ts
- knowledge.py
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- account-dashboard/page.tsx
- parser.py
- _guard_ai_security_policy
- Client Component Flow (2)
- react
- Client Component Flow (3)
- resolve_freight_tiger_token
- test_clean_hq_provisioning_and_no_null_rows
- Button
- test_company_nature.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- fastag-import-workspace.tsx
- gps-tracking-map.tsx
- hire-challan/page.tsx
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- general-invoice/page.tsx
- settings/roles/page.tsx
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- toast-provider.tsx
- test_pan
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- formatDate
- Docker Compose.Yml Component Flow (8)
- test_loading_slip.py
- Multi-Tenant Auth & Permissions (9)
- state-select.tsx
- email_service.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- lr-register/page.tsx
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
- handle_conversational_hc_booking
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
- bank-reconciliation/page.tsx
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- trial-balance/page.tsx
- framer-motion
- track_gps_single_vehicle
- scripts
- AIDraft
- auth/service.py
- _resolve_or_create_location
- discard_active_lr_draft
- test_profile_and_notifications_resilience.py
- tailwindcss
- Any
- TDSReturnPage
- Tenant

## God Nodes (most connected - your core abstractions)
1. `User` - 753 edges
2. `Branch` - 705 edges
3. `Tenant` - 286 edges
4. `apiClient()` - 241 edges
5. `PageHeader()` - 226 edges
6. `resolve_office_scope()` - 218 edges
7. `AppException` - 213 edges
8. `react` - 211 edges
9. `Button` - 185 edges
10. `ensure_record_office_access()` - 173 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `create_receipt_voucher()` --calls--> `get_account_by_id()`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/misc/service.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (201 total, 93 thin omitted)

### Community 0 - "react"
Cohesion: 0.04
Nodes (187): BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, IssuingOfficesPage(), EInvoiceRecord, IRNListPage(), EmployeeRecord (+179 more)

### Community 1 - "pytest"
Cohesion: 0.02
Nodes (99): _deserialize_auth_user(), _deser_role(), Entitlement, QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val() (+91 more)

### Community 2 - "series_service.py"
Cohesion: 0.09
Nodes (33): update_series_master(), SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status() (+25 more)

### Community 3 - "test_company_bank_accounts_comprehensive_lifecycle"
Cohesion: 0.16
Nodes (14): CompanyBankAccountCreate, CompanyBankAccountResponse, calculate_bank_account_balance(), create_company_bank_account(), get_company_bank_account(), list_company_bank_accounts(), lookup_ifsc(), mask_account_number() (+6 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (53): AppException, DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextFastagTrip, TripContextLROption (+45 more)

### Community 5 - "ai/router.py"
Cohesion: 0.04
Nodes (51): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), is_cancel_intent(), is_valid_indian_vehicle() (+43 more)

### Community 6 - "general/service.py"
Cohesion: 0.05
Nodes (81): ConsigneeCreate, _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+73 more)

### Community 7 - "misc/service.py"
Cohesion: 0.05
Nodes (74): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+66 more)

### Community 8 - "lr_draft_service.py"
Cohesion: 0.07
Nodes (20): resolve_or_create_job_location(), resolve_or_create_job_party(), clean_party_name(), handle_conversational_lr_booking(), is_grounded_in_text(), is_valid_location_name(), is_valid_party_name(), parse_lr_entities_from_text() (+12 more)

### Community 9 - "User"
Cohesion: 0.11
Nodes (56): resolve_write_office_id(), create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre() (+48 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.08
Nodes (43): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+35 more)

### Community 11 - "Account"
Cohesion: 0.09
Nodes (54): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse, BankReconClearRequest (+46 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (67): check_entitlement_limit(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint(), create_general_invoice_payment() (+59 more)

### Community 13 - "test_activity_audit_log_system.py"
Cohesion: 0.12
Nodes (15): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+7 more)

### Community 14 - "profile/service.py"
Cohesion: 0.12
Nodes (34): get_tenant_session_maker(), test_gst(), DLLookupResponse, GSTLookupResponse, GSTTestRequest, GSTTestResponse, PANLookupResponse, TaxApiCounterResponse (+26 more)

### Community 15 - "create_lr"
Cohesion: 0.08
Nodes (34): _build_job_response(), JobCreate, JobUpdate, LRCreate, LRUpdate, create_job(), create_lr(), get_all_jobs() (+26 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (6): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (67): CompanyVehicleCreate, CompanyVehicleUpdate, MarketVehicleCreate, MarketVehicleUpdate, add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), close_lr_workflow() (+59 more)

### Community 19 - "pytest"
Cohesion: 0.04
Nodes (49): get_current_office(), get_current_user(), _serialize_auth_user(), build_user_navigation(), login(), logout(), initialize_tenant_schema_and_admin(), get_control_db() (+41 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (103): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+95 more)

### Community 22 - "main.py"
Cohesion: 0.03
Nodes (36): health_check(), root(), extract_booking_entities_via_llm(), _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured() (+28 more)

### Community 23 - "ForbiddenException"
Cohesion: 0.08
Nodes (36): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), require_permission(), _check_permission() (+28 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (48): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeResponse, ConsigneeUpdate (+40 more)

### Community 25 - "Job"
Cohesion: 0.07
Nodes (27): generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), create_sample_excel() (+19 more)

### Community 26 - "control/service.py"
Cohesion: 0.07
Nodes (42): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+34 more)

### Community 27 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (37): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+29 more)

### Community 28 - "fastag_import/router.py"
Cohesion: 0.07
Nodes (55): create_issuer_account(), _do(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches() (+47 more)

### Community 29 - "home/service.py"
Cohesion: 0.07
Nodes (51): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+43 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.07
Nodes (41): fy_date_bounds(), normalize_financial_year(), CompanyVehicleAccountingCreate, DriverLedgerReportItem, TripExpenseCategorySubtotal, TripExpenseRegisterItem, TripProfitabilityItem, create_document() (+33 more)

### Community 31 - "tools.py"
Cohesion: 0.08
Nodes (27): get_user_assigned_office_ids(), get_blocked_delete_message(), stream_chat_with_copilot(), event_generator(), execute_accounting_tool(), execute_branch_tool(), execute_client_tool(), execute_consigner_consignee_tool() (+19 more)

### Community 32 - "accounts/schemas.py"
Cohesion: 0.04
Nodes (78): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem, CompanyBankAccountBase (+70 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.06
Nodes (62): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+54 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.11
Nodes (27): JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), get_account_by_code(), preview_journal_voucher(), LedgerEntry, e2e_session() (+19 more)

### Community 35 - "fleet/service.py"
Cohesion: 0.07
Nodes (61): update_document(), update_service(), update_trip_expense(), update_tyre(), update_vehicle_health(), CompanyVehicleAccountingSummary, DriverLedgerReportResponse, DriverSettlementCreate (+53 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "profile/router.py"
Cohesion: 0.10
Nodes (26): test_dl(), test_ewb(), ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate (+18 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.04
Nodes (93): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, TransportInvoiceCreate, VoucherCreate, _assert_voucher_balanced() (+85 more)

### Community 39 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (12): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+4 more)

### Community 40 - "StructuredCard"
Cohesion: 0.10
Nodes (23): build_add_vehicle_driver_response(), build_how_to_lr_response(), get_lr_explanation_markdown(), get_lr_guide_response(), NavigationSuggestion, StructuredCard, addConsigneePrompt(), driverBalance() (+15 more)

### Community 41 - "utils.ts"
Cohesion: 0.03
Nodes (164): BillAllocationItem, BillingClientRecord, BranchRecord, ChargeHeadRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord (+156 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.23
Nodes (14): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+6 more)

### Community 43 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (87): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+79 more)

### Community 45 - "accounting.py"
Cohesion: 0.07
Nodes (29): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+21 more)

### Community 46 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 47 - "profile/router.py"
Cohesion: 0.17
Nodes (25): create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+17 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (77): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption (+69 more)

### Community 49 - "statements/service.py"
Cohesion: 0.06
Nodes (74): derive_financial_year(), _as_utc_dt(), get_master_ledger_summary(), list_billing_client_ledgers(), list_cash_account_ledgers(), list_combined_master_ledgers(), _party_ts(), list_company_bank_account_ledgers() (+66 more)

### Community 50 - "Branch"
Cohesion: 0.09
Nodes (74): ensure_record_office_access(), delete_document(), delete_fastag_expense(), delete_trip_expense(), delete_tyre(), update_fastag_expense(), update_trip_advance(), create_billing_client() (+66 more)

### Community 51 - "settings/service.py"
Cohesion: 0.08
Nodes (33): get_password_hash(), delete_staff_recipient(), update_staff_recipient(), create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role() (+25 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (15): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip() (+7 more)

### Community 53 - ".__init__"
Cohesion: 0.18
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 54 - "AsyncSession"
Cohesion: 0.06
Nodes (71): resolve_office_scope(), cached_tenant_call(), _csv_response(), export_driver_ledger_csv(), export_trip_profitability_csv(), export_truck_pnl_csv(), get_company_vehicle_accounting(), get_driver_ledger_report() (+63 more)

### Community 57 - "AsyncSession"
Cohesion: 0.07
Nodes (68): get_permissions_schema(), check_series(), create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role() (+60 more)

### Community 58 - "einvoicing/router.py"
Cohesion: 0.08
Nodes (20): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns() (+12 more)

### Community 59 - "ArrivalReport"
Cohesion: 0.20
Nodes (10): create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), update_arrival_report(), ArrivalReport, test_arrival_lr_options_and_auto_series() (+2 more)

### Community 61 - "auth.ts"
Cohesion: 0.02
Nodes (132): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), ButtonOnDeny(), computeLoadingSlipTotal() (+124 more)

### Community 62 - "knowledge.py"
Cohesion: 0.11
Nodes (13): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+5 more)

### Community 63 - "ChatMessage"
Cohesion: 0.06
Nodes (44): sanitize_chat_history_for_external_llm(), chat_with_copilot(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup() (+36 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "account-dashboard/page.tsx"
Cohesion: 0.15
Nodes (15): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend() (+7 more)

### Community 67 - "parser.py"
Cohesion: 0.25
Nodes (19): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+11 more)

### Community 68 - "_guard_ai_security_policy"
Cohesion: 0.17
Nodes (6): _check_restricted_module_before_rag(), clear_chat_session(), get_ai_tenant_db(), _guard_ai_security_policy(), log_blocked_rbac_attempt(), upload_and_extract_document()

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "react"
Cohesion: 0.06
Nodes (42): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse (+34 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "resolve_freight_tiger_token"
Cohesion: 0.21
Nodes (11): resolve_freight_tiger_token(), sanitize_ft_base_url(), test_wheelseye(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting() (+3 more)

### Community 73 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.19
Nodes (7): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db(), test_parth_ai_security_company_rbac_and_injection()

### Community 74 - "Button"
Cohesion: 0.03
Nodes (175): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, CreditDebitNotesPage(), CompanyVehicleOption, FastagLedgerPage(), GroupInPrimaryOption (+167 more)

### Community 75 - "test_company_nature.py"
Cohesion: 0.21
Nodes (5): CompanySettingUpdate, update_company_setting(), CompanySetting, db_session(), test_company_nature_defaults_and_transport_locked()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "fastag-import-workspace.tsx"
Cohesion: 0.19
Nodes (15): FastagImportPage(), FastagImportPageInner(), FastagImportReportsPanel(), ReportsPanelProps, FastagImportWorkspace(), getRowPlateKey(), MAPPING_FIELDS, rowHasNonVehicleQuestion() (+7 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 83 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 84 - "settings/roles/page.tsx"
Cohesion: 0.21
Nodes (11): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+3 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "toast-provider.tsx"
Cohesion: 0.24
Nodes (9): metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider(), ConfirmModalOptions (+1 more)

### Community 88 - "test_pan"
Cohesion: 0.21
Nodes (11): change_user_password(), test_pan(), test_rc(), ChangePasswordRequest, PANTestRequest, PANTestResponse, RCTestRequest, RCTestResponse (+3 more)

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

### Community 95 - "formatDate"
Cohesion: 0.04
Nodes (59): DriverLedgerReportPage(), ReportResponse, TripProfitabilityReportPage(), TripProfitRow, TripDrilldown, TruckPnLData, TruckPnLPage(), TruckPnLVehicle (+51 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "lr-register/page.tsx"
Cohesion: 0.12
Nodes (17): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, TABLE_COLUMNS, AVAILABLE_COLUMNS (+9 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "handle_conversational_hc_booking"
Cohesion: 0.20
Nodes (4): build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), extract_vehicle_number()

### Community 178 - "bank-reconciliation/page.tsx"
Cohesion: 0.22
Nodes (6): BankReconAccountOption, BankReconAuditItem, BankReconciliationPage(), BankReconciliationResponse, BankReconTransaction, getSelectionStorageKey()

### Community 183 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 185 - "track_gps_single_vehicle"
Cohesion: 0.25
Nodes (4): fetch_all_wheelseye_vehicles(), get_trip_details_from_db(), reverse_geocode_point(), track_gps_single_vehicle()

### Community 186 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 190 - "AIDraft"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "auth/service.py"
Cohesion: 0.15
Nodes (22): get_me(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse, TokenResponse, UserAuthSummary (+14 more)

### Community 193 - "_resolve_or_create_location"
Cohesion: 0.70
Nodes (3): _resolve_or_create_location(), test_resolve_location_autocreate_when_missing(), test_resolve_location_city_state_pincode()

### Community 196 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 198 - "Any"
Cohesion: 0.11
Nodes (21): get_pending_otcs(), _allocate_otc_number(), _build_search_variants(), cancel_own_truck_challan(), close_own_truck_challan(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows() (+13 more)

### Community 208 - "Tenant"
Cohesion: 0.04
Nodes (73): Plan, PlatformAdmin, Tenant, get_authorized_navigation_catalog(), classify_operational_intent(), execute_lr_tool(), execute_tracking_tool(), copilot_env() (+65 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1954 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **93 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `pytest`, `series_service.py`, `test_company_bank_accounts_comprehensive_lifecycle`, `ai/router.py`, `general/service.py`, `lr_draft_service.py`, `transport_reports/service.py`, `Account`, `accounts/router.py`, `test_activity_audit_log_system.py`, `handle_conversational_hc_booking`, `profile/service.py`, `create_lr`, `pytest`, `transport/router.py`, `main.py`, `ForbiddenException`, `Job`, `control/service.py`, `test_ai_perfect_tms_enhancements.py`, `fastag_import/router.py`, `home/service.py`, `tools.py`, `test_voucher_edit_e2e.py`, `fleet/service.py`, `profile/router.py`, `accounts/service.py`, `StructuredCard`, `tenant_db/models.py`, `accounting.py`, `profile/router.py`, `statements/service.py`, `Branch`, `settings/service.py`, `AsyncSession`, `AsyncSession`, `einvoicing/router.py`, `knowledge.py`, `auth/service.py`, `ChatMessage`, `discard_active_lr_draft`, `parser.py`, `_guard_ai_security_policy`, `Any`, `resolve_freight_tiger_token`, `test_clean_hq_provisioning_and_no_null_rows`, `Tenant`, `test_pan`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 619 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 619 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.03668364983788791 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `pytest`, `series_service.py`, `test_company_bank_accounts_comprehensive_lifecycle`, `ai/router.py`, `general/service.py`, `misc/service.py`, `lr_draft_service.py`, `User`, `transport_reports/service.py`, `Account`, `accounts/router.py`, `test_activity_audit_log_system.py`, `handle_conversational_hc_booking`, `profile/service.py`, `create_lr`, `transport/service.py`, `pytest`, `transport/router.py`, `main.py`, `ForbiddenException`, `Job`, `control/service.py`, `test_ai_perfect_tms_enhancements.py`, `fastag_import/router.py`, `home/service.py`, `tools.py`, `accounts/schemas.py`, `test_voucher_edit_e2e.py`, `fleet/service.py`, `profile/router.py`, `accounts/service.py`, `StructuredCard`, `tenant_db/models.py`, `profile/router.py`, `statements/service.py`, `settings/service.py`, `AsyncSession`, `AsyncSession`, `einvoicing/router.py`, `ArrivalReport`, `knowledge.py`, `ChatMessage`, `auth/service.py`, `discard_active_lr_draft`, `test_profile_and_notifications_resilience.py`, `_guard_ai_security_policy`, `Any`, `resolve_freight_tiger_token`, `test_clean_hq_provisioning_and_no_null_rows`, `test_company_nature.py`, `Tenant`, `test_pan`, `test_loading_slip.py`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Are the 591 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 591 INFERRED edges - model-reasoned connections that need verification._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.023421297289565903 - nodes in this community are weakly interconnected._
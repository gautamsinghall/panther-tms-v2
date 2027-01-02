# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 505 files · ~893,151 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5948 nodes · 26584 edges · 213 communities (116 shown, 97 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3647 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1403f005`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- apiClient
- test_voucher_edit_e2e.py
- session
- ai/provider.py
- fleet/service.py
- ensure_record_office_access
- create_lr
- fleet/router.py
- lr_draft_service.py
- Any
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- resolve_office_scope
- profile/service.py
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- transport/router.py
- tools.py
- settings/service.py
- ForbiddenException
- general/schemas.py
- pytest
- main.py
- general/service.py
- tenant_db/models.py
- home/service.py
- build_user_navigation
- series_service.py
- control/service.py
- balance-sheet/page.tsx
- io
- ai/schemas.py
- package.json
- Tenant
- Voucher
- fastag-import-workspace.tsx
- fastag_import/schemas.py
- consignment-360/page.tsx
- resolve_office_scope
- test_ai_perfect_tms_enhancements.py
- fastag_import/service.py
- .__init__
- misc/service.py
- PageHeader
- GSPProviderInterface
- test_issuing_office_system.py
- transport/schemas.py
- list_vendors
- FreightTigerClient
- fastag-import-workspace.tsx
- normal-purchase/page.tsx
- StaffEmailRecipient
- AsyncSession
- test_preloaded_locations_global.py
- test_own_company_vehicle_full_workflow_and_reports
- fastag-ledger/page.tsx
- test_phase6_exit_criteria.py
- get_group_company_ledger
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- hire-challan/page.tsx
- ai/router.py
- accounting.py
- Client Component Flow (2)
- einvoicing/router.py
- Client Component Flow (3)
- log_user_activity
- cn
- test_loading_slip.py
- test_consignee_consigner_location.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- general-invoice/page.tsx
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
- get_issuer_account_wallet_summary
- Docker Compose.Yml Component Flow (7)
- update_email_settings
- Docker Compose.Yml Component Flow (8)
- general-purchase/page.tsx
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- get_permissions_schema
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- seed_tally_chart_of_accounts_for_office
- einvoicing/service.py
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
- daybook/page.tsx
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
- UnauthorizedException
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- TestFASTagTracking
- master-ledger-workspace.tsx
- handle_conversational_job_booking
- Any
- test_issuing_office_system.py
- test_profile_and_notifications_resilience.py
- fastag_import/router.py
- journal-voucher/page.tsx
- matcher.py
- create_role
- test_eway_bill_fetch.py
- wa_internal_app
- discard_active_lr_draft
- User
- LR
- tenancy.py
- test_transport_invoice_voucher_e2e.py

## God Nodes (most connected - your core abstractions)
1. `User` - 748 edges
2. `Branch` - 687 edges
3. `Tenant` - 278 edges
4. `apiClient()` - 240 edges
5. `PageHeader()` - 227 edges
6. `resolve_office_scope()` - 216 edges
7. `react` - 209 edges
8. `AppException` - 202 edges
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
- `normalize_tenant_locations_background()` --indirect_call--> `session()`  [INFERRED]
  backend/app/main.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (213 total, 97 thin omitted)

### Community 0 - "apiClient"
Cohesion: 0.07
Nodes (103): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), PaymentVoucherPage() (+95 more)

### Community 1 - "test_voucher_edit_e2e.py"
Cohesion: 0.08
Nodes (32): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_journal_voucher(), get_account_by_code(), update_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges() (+24 more)

### Community 2 - "session"
Cohesion: 0.07
Nodes (30): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+22 more)

### Community 3 - "ai/provider.py"
Cohesion: 0.11
Nodes (12): _call_groq(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm() (+4 more)

### Community 4 - "fleet/service.py"
Cohesion: 0.04
Nodes (116): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+108 more)

### Community 5 - "ensure_record_office_access"
Cohesion: 0.11
Nodes (49): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+41 more)

### Community 6 - "create_lr"
Cohesion: 0.07
Nodes (39): compute_canonical_hash(), normalize_val(), _build_job_response(), JobCreate, JobUpdate, LRCreate, LRUpdate, create_job() (+31 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.05
Nodes (95): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+87 more)

### Community 8 - "lr_draft_service.py"
Cohesion: 0.07
Nodes (17): extract_booking_entities_via_llm(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_location_name(), is_valid_party_name(), parse_lr_entities_from_text(), strip_field_label() (+9 more)

### Community 9 - "Any"
Cohesion: 0.10
Nodes (22): ArrivalReportCreate, _build_search_variants(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), create_arrival_report(), delete_arrival_report(), _fmt_city() (+14 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.17
Nodes (22): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+14 more)

### Community 11 - "reports/service.py"
Cohesion: 0.03
Nodes (151): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), _ensure_all_company_vehicle_fastag_ledgers(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+143 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.06
Nodes (71): check_entitlement_limit(), is_admin_user(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint() (+63 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.08
Nodes (52): resolve_office_scope(), cached_tenant_call(), get_group_company_ledger(), list_billing_clients(), list_consignees(), list_consigners(), list_group_companies(), list_industries() (+44 more)

### Community 14 - "profile/service.py"
Cohesion: 0.11
Nodes (38): sanitize_ft_base_url(), ApiCenterSettingResponse, TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch() (+30 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (60): update_manual_fastag_ledger(), ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CombinedMasterLedgerItem (+52 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (5): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (73): get_tenant_session_maker(), AppException, normalize_and_resolve_route_lanes(), add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), cancel_own_truck_challan(), check_and_deduct_fastag_credit() (+65 more)

### Community 19 - "auth/router.py"
Cohesion: 0.16
Nodes (24): get_me(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse, TokenResponse, UserAuthSummary (+16 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (112): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+104 more)

### Community 21 - "tools.py"
Cohesion: 0.05
Nodes (50): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), get_active_lr_draft(), get_bulk_pii_refusal_message(), get_job_guide_response(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard (+42 more)

### Community 22 - "settings/service.py"
Cohesion: 0.12
Nodes (23): test_email_gateway(), EmailTestRequest, create_new_user(), create_series_category(), delete_existing_role(), delete_series_category(), get_activity_filters_service(), get_activity_logs() (+15 more)

### Community 23 - "ForbiddenException"
Cohesion: 0.07
Nodes (33): get_current_company_admin(), get_effective_role(), _matches_permission(), require_any_permission(), _check_any(), require_permission(), _check_permission(), EntitlementLockedException (+25 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.08
Nodes (42): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+34 more)

### Community 25 - "pytest"
Cohesion: 0.07
Nodes (31): QuotaExceededException, clean_party_name(), handle_conversational_lr_booking(), resolve_or_create_consignee(), resolve_or_create_consigner(), resolve_or_create_location(), validate_indian_gstin(), validate_indian_pincode() (+23 more)

### Community 26 - "main.py"
Cohesion: 0.04
Nodes (21): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_auth_login_and_me() (+13 more)

### Community 27 - "general/service.py"
Cohesion: 0.09
Nodes (57): create_billing_client(), create_consignee(), create_consigner(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type() (+49 more)

### Community 28 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (65): initialize_tenant_schema_and_admin(), _as_utc_dt(), create_manual_fastag_ledger(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _max_dt(), _serialize_fastag_ledger_item(), verify_and_heal_chart_of_accounts() (+57 more)

### Community 29 - "home/service.py"
Cohesion: 0.10
Nodes (37): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+29 more)

### Community 31 - "series_service.py"
Cohesion: 0.10
Nodes (30): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+22 more)

### Community 32 - "control/service.py"
Cohesion: 0.13
Nodes (27): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+19 more)

### Community 33 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 34 - "io"
Cohesion: 0.26
Nodes (17): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+9 more)

### Community 35 - "ai/schemas.py"
Cohesion: 0.08
Nodes (19): build_system_prompt(), format_page_registry_entry(), resolve_navigation_suggestions(), _build_hc_idempotent_response(), _build_job_idempotent_response(), _build_lr_idempotent_response(), get_ai_status(), get_context_suggestions() (+11 more)

### Community 36 - "package.json"
Cohesion: 0.06
Nodes (44): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, framer-motion@^13.4.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10 (+36 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (77): Plan, PlatformAdmin, Tenant, CategoryOverviewStat, MasterLedgerOverviewResponse, get_authorized_navigation_catalog(), call_llm(), confirm_hire_challan_draft() (+69 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (76): get_or_create_party_account(), CompanyBankAccountResponse, VoucherCreate, _assert_voucher_balanced(), calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state() (+68 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.09
Nodes (37): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest (+29 more)

### Community 40 - "fastag_import/schemas.py"
Cohesion: 0.23
Nodes (13): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+5 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (147): Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem, JobRecord, JobsPage() (+139 more)

### Community 42 - "resolve_office_scope"
Cohesion: 0.15
Nodes (30): change_user_password(), create_new_branch(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+22 more)

### Community 43 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (33): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+25 more)

### Community 44 - "fastag_import/service.py"
Cohesion: 0.16
Nodes (20): StatementParseResult, _do(), _do(), _do(), _do(), _do(), _do(), _do() (+12 more)

### Community 45 - ".__init__"
Cohesion: 0.21
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 46 - "misc/service.py"
Cohesion: 0.07
Nodes (71): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+63 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (119): AccountsOverviewPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage() (+111 more)

### Community 49 - "test_issuing_office_system.py"
Cohesion: 0.28
Nodes (12): UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+4 more)

### Community 50 - "transport/schemas.py"
Cohesion: 0.06
Nodes (60): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+52 more)

### Community 51 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (13): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_and_deduct_sim_credit(), check_sim_wallet_balance() (+5 more)

### Community 53 - "fastag-import-workspace.tsx"
Cohesion: 0.20
Nodes (15): FastagImportPage(), FastagImportPageInner(), FastagImportReportsPanel(), ReportsPanelProps, FastagImportWorkspace(), getRowPlateKey(), MAPPING_FIELDS, rowHasNonVehicleQuestion() (+7 more)

### Community 54 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (41): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+33 more)

### Community 55 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 56 - "AsyncSession"
Cohesion: 0.21
Nodes (14): check_series(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), import_default_series_template(), initialize_standard_series(), list_activity_logs() (+6 more)

### Community 57 - "test_preloaded_locations_global.py"
Cohesion: 0.19
Nodes (9): WebhookEvent, _default_locations_seeded(), _insert_missing_default_locations(), normalize_tenant_locations(), process_razorpay_webhook_event(), seed_default_locations(), normalize_tenant_locations_background(), resolve_or_create_job_location() (+1 more)

### Community 58 - "test_own_company_vehicle_full_workflow_and_reports"
Cohesion: 0.30
Nodes (11): CompanyVehicleCreate, DriverCreate, OwnTruckChallanCreate, create_company_vehicle(), create_driver(), test_company_vehicle_automatic_ledger_creation(), test_company_vehicle_master_ledger_listing_and_summary(), test_vehicle_fastag_ledger_auto_sync_and_manual_creation() (+3 more)

### Community 59 - "fastag-ledger/page.tsx"
Cohesion: 0.09
Nodes (21): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, Balances() (+13 more)

### Community 61 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 62 - "get_group_company_ledger"
Cohesion: 0.22
Nodes (6): _assign_billing_clients(), create_group_company(), create_industry(), update_group_company(), GroupCompany, Industry

### Community 63 - "Location"
Cohesion: 0.08
Nodes (41): build_how_to_lr_response(), chat_with_copilot(), get_capabilities_list_markdown(), get_lr_explanation_markdown(), ChatMessage, ChatRequest, anyio_backend(), copilot_env() (+33 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "hire-challan/page.tsx"
Cohesion: 0.05
Nodes (36): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+28 more)

### Community 67 - "ai/router.py"
Cohesion: 0.05
Nodes (33): AIDraft, AIDraftStore, validate_and_update_hc_draft(), validate_and_update_job_draft(), confirm_job_draft(), ConfirmJobDraftRequest, HireChallanCreate, create_hire_challan() (+25 more)

### Community 68 - "accounting.py"
Cohesion: 0.16
Nodes (16): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts(), record_audit() (+8 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "einvoicing/router.py"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "log_user_activity"
Cohesion: 0.22
Nodes (10): create_series_category(), create_series_master(), delete_role(), delete_series_category(), delete_series_master(), set_default_series(), update_admin_settings(), update_series_category() (+2 more)

### Community 73 - "cn"
Cohesion: 0.04
Nodes (79): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef (+71 more)

### Community 74 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 75 - "test_consignee_consigner_location.py"
Cohesion: 0.26
Nodes (9): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, db_session(), test_consignee_location_sync() (+1 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.09
Nodes (25): metadata, RootLayout(), viewport, buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute() (+17 more)

### Community 80 - "auth/dependencies.py"
Cohesion: 0.05
Nodes (41): get_current_office(), get_current_user(), _serialize_auth_user(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis() (+33 more)

### Community 83 - "ai/router.py"
Cohesion: 0.03
Nodes (57): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), is_instructional_job_inquiry() (+49 more)

### Community 84 - "settings/router.py"
Cohesion: 0.16
Nodes (30): create_user(), map_user_to_list_item(), update_user(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+22 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "auth.ts"
Cohesion: 0.03
Nodes (132): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), ActivityLog, ActivityStats (+124 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "get_issuer_account_wallet_summary"
Cohesion: 0.36
Nodes (4): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do()

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "general-purchase/page.tsx"
Cohesion: 0.17
Nodes (9): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+1 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.18
Nodes (4): CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.20
Nodes (12): get_gsp_provider(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn() (+4 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 143 - "react"
Cohesion: 0.03
Nodes (182): Branch, CompanyBankAccount, INDIAN_BANKS, ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, VoucherRecord (+174 more)

### Community 178 - "UnauthorizedException"
Cohesion: 0.25
Nodes (7): login(), logout(), UnauthorizedException, _decode_wa_service_jwt(), _extract_service_token(), verify_wa_service_jwt_only(), verify_wa_service_token()

### Community 181 - "TestFASTagTracking"
Cohesion: 0.06
Nodes (17): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+9 more)

### Community 188 - "master-ledger-workspace.tsx"
Cohesion: 0.10
Nodes (22): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+14 more)

### Community 189 - "handle_conversational_job_booking"
Cohesion: 0.24
Nodes (4): build_job_preview_card(), handle_conversational_job_booking(), parse_job_entities_from_text(), resolve_or_create_job_party()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "test_issuing_office_system.py"
Cohesion: 0.14
Nodes (15): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+7 more)

### Community 193 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.27
Nodes (4): get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 194 - "fastag_import/router.py"
Cohesion: 0.17
Nodes (20): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+12 more)

### Community 195 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 196 - "matcher.py"
Cohesion: 0.31
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 197 - "create_role"
Cohesion: 0.36
Nodes (8): create_role(), update_role(), RoleBase, RoleCreate, RoleResponse, RoleUpdate, create_new_role(), update_existing_role()

### Community 198 - "test_eway_bill_fetch.py"
Cohesion: 0.39
Nodes (5): MarketVehicleCreate, create_market_vehicle(), fetch_live_eway_bill(), format_ewb_date(), test_fetch_live_eway_bill_validation_expiry_cancelled_and_mapping()

### Community 205 - "User"
Cohesion: 0.11
Nodes (43): resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+35 more)

### Community 206 - "LR"
Cohesion: 0.05
Nodes (47): _deserialize_auth_user(), _deser_role(), Entitlement, CompanyVehicle, Consignee, Consigner, Driver, Location (+39 more)

### Community 211 - "tenancy.py"
Cohesion: 0.09
Nodes (17): get_tenant_engine(), _pg_connect_args(), TenantInactiveException, TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code() (+9 more)

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.07
Nodes (43): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note() (+35 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1930 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **97 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `accounts/router.py` to `test_voucher_edit_e2e.py`, `session`, `ensure_record_office_access`, `create_lr`, `fleet/router.py`, `lr_draft_service.py`, `transport_reports/service.py`, `reports/service.py`, `resolve_office_scope`, `profile/service.py`, `accounts/schemas.py`, `auth/router.py`, `transport/router.py`, `tools.py`, `settings/service.py`, `ForbiddenException`, `pytest`, `tenant_db/models.py`, `home/service.py`, `build_user_navigation`, `control/service.py`, `ai/schemas.py`, `Tenant`, `Voucher`, `fastag_import/schemas.py`, `resolve_office_scope`, `test_ai_perfect_tms_enhancements.py`, `fastag_import/service.py`, `test_issuing_office_system.py`, `UnauthorizedException`, `StaffEmailRecipient`, `AsyncSession`, `test_preloaded_locations_global.py`, `handle_conversational_job_booking`, `Location`, `test_issuing_office_system.py`, `fastag_import/router.py`, `ai/router.py`, `accounting.py`, `create_role`, `einvoicing/router.py`, `test_eway_bill_fetch.py`, `log_user_activity`, `discard_active_lr_draft`, `wa_internal_app`, `User`, `LR`, `auth/dependencies.py`, `ai/router.py`, `settings/router.py`, `test_transport_invoice_voucher_e2e.py`, `update_email_settings`, `get_permissions_schema`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 595 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 595 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `apiClient` be split into smaller, more focused modules?**
  _Cohesion score 0.06882536241701666 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `transport/router.py` to `test_voucher_edit_e2e.py`, `session`, `fleet/service.py`, `ensure_record_office_access`, `create_lr`, `fleet/router.py`, `lr_draft_service.py`, `Any`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `resolve_office_scope`, `profile/service.py`, `accounts/schemas.py`, `transport/service.py`, `auth/router.py`, `tools.py`, `settings/service.py`, `ForbiddenException`, `pytest`, `tenant_db/models.py`, `home/service.py`, `build_user_navigation`, `series_service.py`, `control/service.py`, `ai/schemas.py`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/schemas.py`, `resolve_office_scope`, `test_ai_perfect_tms_enhancements.py`, `misc/service.py`, `test_issuing_office_system.py`, `StaffEmailRecipient`, `AsyncSession`, `test_preloaded_locations_global.py`, `handle_conversational_job_booking`, `Location`, `test_issuing_office_system.py`, `test_profile_and_notifications_resilience.py`, `fastag_import/router.py`, `ai/router.py`, `einvoicing/router.py`, `test_eway_bill_fetch.py`, `log_user_activity`, `discard_active_lr_draft`, `test_loading_slip.py`, `test_consignee_consigner_location.py`, `wa_internal_app`, `User`, `LR`, `auth/dependencies.py`, `ai/router.py`, `settings/router.py`, `test_transport_invoice_voucher_e2e.py`, `update_email_settings`, `test_company_nature.py`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 576 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 576 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_voucher_edit_e2e.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0798611111111111 - nodes in this community are weakly interconnected._
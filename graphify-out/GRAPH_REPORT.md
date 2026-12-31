# Graph Report - panther-tms-v2  (2026-12-31)

## Corpus Check
- 502 files · ~892,491 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5963 nodes · 26594 edges · 221 communities (133 shown, 88 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3833 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6325e264`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_perfect_tms_enhancements.py
- accounts/schemas.py
- series_service.py
- uuid
- trip_service.py
- ensure_record_office_access
- Job
- fleet/router.py
- ForbiddenException
- ai/schemas.py
- bank_statement_service.py
- statements/service.py
- accounts/router.py
- statements/router.py
- profile/service.py
- get_or_create_party_account
- GstPanClient
- field_validator
- transport/service.py
- typing
- resolve_office_scope
- update_api_center
- settings/service.py
- get_user_context
- general/schemas.py
- session
- formatCurrency
- general/service.py
- tenant_db/models.py
- home/service.py
- transport/models.py
- lr_draft_service.py
- control/service.py
- balance-sheet/page.tsx
- io
- AsyncSession
- package.json
- Tenant
- Voucher
- fastag-import-workspace.tsx
- fastag_import/schemas.py
- consignment-360/page.tsx
- profile/router.py
- PantherKnowledgeEngine
- fastag_import/service.py
- ensure_record_office_access
- misc/service.py
- PageHeader
- general-invoice/page.tsx
- settings/roles/page.tsx
- transport/schemas.py
- list_vendors
- FreightTigerClient
- api-client.ts
- payment-voucher/page.tsx
- reports/service.py
- AsyncSession
- hc-register/page.tsx
- fleet/schemas.py
- account-dashboard/page.tsx
- log_activity
- create_purchase_bill
- VoucherType
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- .__init__
- test_ai_real_postgres_redis.py
- accounting.py
- Client Component Flow (2)
- derive_financial_year
- Client Component Flow (3)
- general-purchase/page.tsx
- cn
- EmailSetting
- test_consignee_consigner_location.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- activity/page.tsx
- gps-tracking-map.tsx
- einvoicing/router.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- StructuredCard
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
- get_account_by_code
- Docker Compose.Yml Component Flow (8)
- dependencies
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
- toast-provider.tsx
- apiClient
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
- TestFASTagTracking
- hire-challan/page.tsx
- AIDraft
- httpx
- create_contra_voucher
- Any
- reports/router.py
- tailwindcss
- RedisDraftBackend
- query_activity_logs
- LedgerEntry
- list_vendor_ledgers
- fastag_import/router.py
- ArrivalReport
- matcher.py
- ai/router.py
- theme-context.tsx
- get_gst_counter_info
- scripts
- InMemoryDraftBackend
- fastag_expense_service.py
- test_issuing_office_system.py
- test_activity_audit_log_system.py
- test_phase6_exit_criteria.py
- LR
- test_loading_slip.py
- TripAdvanceResponse
- update_email_settings
- pytest
- normalize_financial_year
- get_group_company_ledger
- test_live_api.py
- BillingClient
- process_async_job
- test_phase4_end_to_end_exit_criteria
- e2e_session

## God Nodes (most connected - your core abstractions)
1. `Branch` - 753 edges
2. `User` - 750 edges
3. `Tenant` - 276 edges
4. `apiClient()` - 242 edges
5. `PageHeader()` - 227 edges
6. `resolve_office_scope()` - 213 edges
7. `react` - 208 edges
8. `AppException` - 206 edges
9. `ensure_record_office_access()` - 181 edges
10. `Button` - 181 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `create_payment_voucher()` --calls--> `get_account_by_id()`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/misc/service.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (221 total, 88 thin omitted)

### Community 0 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (31): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+23 more)

### Community 1 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (47): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+39 more)

### Community 2 - "series_service.py"
Cohesion: 0.11
Nodes (29): SeriesMasterCreate, SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data() (+21 more)

### Community 3 - "uuid"
Cohesion: 0.07
Nodes (11): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+3 more)

### Community 4 - "trip_service.py"
Cohesion: 0.14
Nodes (36): LinkedAdvanceSummaryItem, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements() (+28 more)

### Community 5 - "ensure_record_office_access"
Cohesion: 0.11
Nodes (55): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+47 more)

### Community 6 - "Job"
Cohesion: 0.08
Nodes (32): compute_canonical_hash(), _build_job_response(), JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), get_all_hire_challans() (+24 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.08
Nodes (67): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+59 more)

### Community 8 - "ForbiddenException"
Cohesion: 0.19
Nodes (25): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), EntitlementLockedException, ForbiddenException (+17 more)

### Community 9 - "ai/schemas.py"
Cohesion: 0.12
Nodes (16): _build_hc_idempotent_response(), _build_job_idempotent_response(), _build_lr_idempotent_response(), clear_chat_session(), confirm_hire_challan_draft(), confirm_job_draft(), get_ai_status(), get_context_suggestions() (+8 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (29): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+21 more)

### Community 11 - "statements/service.py"
Cohesion: 0.13
Nodes (35): CarryForwardLinePreview, CarryForwardRequest, CarryForwardResponse, FinancialYearConfigUpdateRequest, GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse (+27 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (76): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+68 more)

### Community 13 - "statements/router.py"
Cohesion: 0.23
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 14 - "profile/service.py"
Cohesion: 0.16
Nodes (28): get_gst_pan_client(), FastagWalletTransactionItem, check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa(), get_branches(), get_company_setting() (+20 more)

### Community 15 - "get_or_create_party_account"
Cohesion: 0.08
Nodes (32): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary() (+24 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (8): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate, test_lr_line_remarks_persist_without_invoice_or_ewb()

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (79): AppException, MarketVehicleCreate, _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), check_and_deduct_fastag_credit(), close_lr_workflow() (+71 more)

### Community 19 - "typing"
Cohesion: 0.03
Nodes (75): _deserialize_auth_user(), get_current_office(), get_current_user(), _serialize_auth_user(), build_user_navigation(), get_permissions_schema(), get_me(), login() (+67 more)

### Community 20 - "resolve_office_scope"
Cohesion: 0.04
Nodes (55): resolve_office_scope(), check_series(), get_activity_filters(), get_email_settings(), get_manual_series_ranges(), get_permissions_schema_endpoint(), list_admin_settings(), list_series_masters() (+47 more)

### Community 21 - "update_api_center"
Cohesion: 0.39
Nodes (8): sanitize_ft_base_url(), get_api_center(), update_api_center(), ApiCenterSettingResponse, ApiCenterSettingUpdate, get_api_center_setting(), update_api_center_setting(), test_api_center_wheelseye_schema()

### Community 22 - "settings/service.py"
Cohesion: 0.10
Nodes (29): delete_staff_recipient(), update_staff_recipient(), create_new_role(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category() (+21 more)

### Community 23 - "get_user_context"
Cohesion: 0.16
Nodes (9): resolve_wa_office_ids(), get_driver_own_trips(), get_loading_slips_by_date(), get_lr_count(), get_pending_pods(), get_user_context(), list_tenant_users_for_linking(), list_tenants_for_wa_admin() (+1 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (41): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+33 more)

### Community 25 - "session"
Cohesion: 0.07
Nodes (28): generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+20 more)

### Community 26 - "formatCurrency"
Cohesion: 0.04
Nodes (101): CreditDebitNotesPage(), FastagLedgerPage(), JournalVouchersPage(), ProformaInvoicePage(), FleetDoc, FleetDocumentsPage(), DriverLedgerReportPage(), DriverSettlementPage() (+93 more)

### Community 27 - "general/service.py"
Cohesion: 0.08
Nodes (60): create_billing_client(), create_consignee(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+52 more)

### Community 28 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (61): ensure_fastag_ledger_hierarchy(), verify_and_heal_chart_of_accounts(), _find_group_and_subgroup(), ensure_builtin_profiles(), activate_employee_imprest(), seed_indian_accounting_chart_of_accounts(), seed_tally_chart_of_accounts_for_office(), Account (+53 more)

### Community 29 - "home/service.py"
Cohesion: 0.07
Nodes (50): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+42 more)

### Community 30 - "transport/models.py"
Cohesion: 0.15
Nodes (10): parse_iso_or_utc(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), FastagCooldown, PODCondition, PODVerificationStatus, SIMConsentStatus (+2 more)

### Community 31 - "lr_draft_service.py"
Cohesion: 0.06
Nodes (26): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+18 more)

### Community 32 - "control/service.py"
Cohesion: 0.07
Nodes (40): PlatformAdmin, WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete() (+32 more)

### Community 33 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 34 - "io"
Cohesion: 0.26
Nodes (17): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+9 more)

### Community 35 - "AsyncSession"
Cohesion: 0.11
Nodes (25): TripProfitabilityItem, TripProfitabilityResponse, TyreUpdate, create_document(), create_service(), create_tyre(), delete_document(), delete_tyre() (+17 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "Tenant"
Cohesion: 0.04
Nodes (77): Plan, Tenant, build_system_prompt(), format_page_registry_entry(), get_authorized_navigation_catalog(), resolve_navigation_suggestions(), get_active_lr_draft(), classify_operational_intent() (+69 more)

### Community 38 - "Voucher"
Cohesion: 0.06
Nodes (54): get_or_create_party_account(), CompanyBankAccountResponse, VoucherCreate, calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+46 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.15
Nodes (31): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest, CompanySettingResponse (+23 more)

### Community 40 - "fastag_import/schemas.py"
Cohesion: 0.23
Nodes (13): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+5 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (115): UserActivityLogPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem, JobRecord (+107 more)

### Community 42 - "profile/router.py"
Cohesion: 0.10
Nodes (26): change_user_password(), create_new_branch(), delete_branch_record(), get_company(), get_dl_lookup(), get_email(), get_fastag_wallet(), get_gst_lookup() (+18 more)

### Community 43 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 44 - "fastag_import/service.py"
Cohesion: 0.16
Nodes (19): StatementParseResult, _do(), _do(), _do(), _do(), _do(), _do(), _do() (+11 more)

### Community 45 - "ensure_record_office_access"
Cohesion: 0.12
Nodes (46): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+38 more)

### Community 46 - "misc/service.py"
Cohesion: 0.07
Nodes (65): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+57 more)

### Community 47 - "PageHeader"
Cohesion: 0.03
Nodes (172): Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption (+164 more)

### Community 48 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 49 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 50 - "transport/schemas.py"
Cohesion: 0.06
Nodes (79): _build_otc_response_from_diag(), get_lr_shipment_status_recipients(), _load_otcs(), sync_all_sim_trips(), ArrivalReportResponse, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleCreate (+71 more)

### Community 51 - "list_vendors"
Cohesion: 0.50
Nodes (3): create_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 52 - "FreightTigerClient"
Cohesion: 0.05
Nodes (17): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, add_sim_trip_comment(), check_and_deduct_sim_credit() (+9 more)

### Community 53 - "api-client.ts"
Cohesion: 0.03
Nodes (102): ContraAccountOption, ContraType, LedgerEntry, numberToWords(), VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord (+94 more)

### Community 54 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (29): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+21 more)

### Community 55 - "reports/service.py"
Cohesion: 0.11
Nodes (46): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+38 more)

### Community 56 - "AsyncSession"
Cohesion: 0.16
Nodes (20): create_role(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+12 more)

### Community 57 - "hc-register/page.tsx"
Cohesion: 0.27
Nodes (8): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, OwnerOption

### Community 58 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (46): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+38 more)

### Community 59 - "account-dashboard/page.tsx"
Cohesion: 0.33
Nodes (8): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend()

### Community 60 - "log_activity"
Cohesion: 0.06
Nodes (61): resolve_write_office_id(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response(), _build_shipment_status_email_html() (+53 more)

### Community 61 - "create_purchase_bill"
Cohesion: 0.14
Nodes (19): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, create_payment_voucher(), create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor() (+11 more)

### Community 62 - "VoucherType"
Cohesion: 0.12
Nodes (21): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoidVoucherRequest, create_receipt_against_invoice(), create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), reverse_journal_voucher(), update_transport_invoice() (+13 more)

### Community 63 - "Location"
Cohesion: 0.06
Nodes (41): handle_record_prefill_intent(), ChatMessage, ChatRequest, anyio_backend(), copilot_env(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup() (+33 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - ".__init__"
Cohesion: 0.10
Nodes (12): DuplicateResourceException, InternalServerException, RateLimitException, ResourceNotFoundException, ValidationException, add_sim_trip_comment(), close_sim_trip(), _format_sim_trip() (+4 more)

### Community 67 - "test_ai_real_postgres_redis.py"
Cohesion: 0.10
Nodes (10): AIDraftStore, test_real_postgres_cross_tenant_isolation(), test_real_postgres_hire_challan_financial_precision(), test_real_postgres_job_creation(), test_real_postgres_lr_creation_and_series_numbering(), test_real_postgres_migration_idempotent_and_archival_rollback(), test_real_postgres_rbac_permission_rejection(), test_real_postgres_unique_constraint_enforcement() (+2 more)

### Community 68 - "accounting.py"
Cohesion: 0.15
Nodes (15): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _get_core_ledger_accounts(), recompute_batch_review_counts(), record_audit(), resolve_wallet_account_for_row() (+7 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "derive_financial_year"
Cohesion: 0.16
Nodes (22): derive_financial_year(), list_staff_imprest_ledgers(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_fy_opening_snapshot() (+14 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "general-purchase/page.tsx"
Cohesion: 0.07
Nodes (25): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+17 more)

### Community 73 - "cn"
Cohesion: 0.04
Nodes (78): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, ActiveTab (+70 more)

### Community 74 - "EmailSetting"
Cohesion: 0.31
Nodes (3): update_email(), EmailSettingUpdate, update_email_setting()

### Community 75 - "test_consignee_consigner_location.py"
Cohesion: 0.26
Nodes (9): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsignerBase, ConsignerCreate, ConsignerResponse, db_session(), test_consignee_location_sync() (+1 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "activity/page.tsx"
Cohesion: 0.12
Nodes (16): ActivityLog, ActivityStats, FilterOptions, ShipmentStatusPage(), ShipmentStatusRedirectContent(), ArrivalRegisterPage(), ArrivalRegisterRow, LRStatusDrawer() (+8 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "einvoicing/router.py"
Cohesion: 0.36
Nodes (5): generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 83 - "StructuredCard"
Cohesion: 0.06
Nodes (42): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), discard_active_lr_draft(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+34 more)

### Community 84 - "settings/router.py"
Cohesion: 0.14
Nodes (35): list_roles(), map_user_to_list_item(), test_email_gateway(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+27 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "auth.ts"
Cohesion: 0.03
Nodes (119): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), SeriesCategoryItem, SeriesMasterItem (+111 more)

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
Cohesion: 0.12
Nodes (14): get_account_net_dr_balance(), post_import_batch(), export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do(), FastagIssuerAccountCreate, _build_icici_xlsx() (+6 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "get_account_by_code"
Cohesion: 0.15
Nodes (18): JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), get_account_by_code(), preview_journal_voucher(), journal_session(), test_accrued_income_accounting() (+10 more)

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
Cohesion: 0.29
Nodes (5): update_company(), CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/router.py"
Cohesion: 0.09
Nodes (15): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+7 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 143 - "apiClient"
Cohesion: 0.06
Nodes (115): CompanyBankAccountsPage(), ContraVoucherPage(), GeneralInvoicePage(), PaymentVoucherPage(), ReceiptVoucherPage(), BranchItem, IssuingOfficesPage(), IRNListPage() (+107 more)

### Community 181 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (11): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), fetch_all_wheelseye_vehicles(), get_company_vehicles_set(), get_trip_details_from_db() (+3 more)

### Community 182 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 184 - "AIDraft"
Cohesion: 0.09
Nodes (10): AIDraft, build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft(), format_user_office_label(), HireChallanCreate (+2 more)

### Community 185 - "httpx"
Cohesion: 0.11
Nodes (16): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+8 more)

### Community 186 - "create_contra_voucher"
Cohesion: 0.15
Nodes (11): ContraVoucherCreate, create_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer(), test_contra_voiding_reversal() (+3 more)

### Community 188 - "reports/router.py"
Cohesion: 0.28
Nodes (15): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+7 more)

### Community 189 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 191 - "query_activity_logs"
Cohesion: 0.21
Nodes (10): query_activity_logs(), test_activity_logging_records_exact_details(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility(), test_log_activity_sanitizes_zero_and_invalid_offices(), test_log_activity_with_complex_json_and_model_preservation(), test_lr_creation_activity_with_or_without_current_office(), test_multi_module_mutation_activity_logging() (+2 more)

### Community 192 - "LedgerEntry"
Cohesion: 0.20
Nodes (11): update_contra_voucher(), update_receipt_voucher(), LedgerEntry, test_cannot_edit_void_voucher(), test_session(), test_update_contra_voucher(), test_update_credit_debit_note(), test_update_journal_voucher() (+3 more)

### Community 193 - "list_vendor_ledgers"
Cohesion: 0.16
Nodes (9): ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), list_vendor_ledgers(), list_vendors(), _assert_trial_balance_zero_diff(), test_hire_challan_tds_separate_ledger_entries_indian_as(), test_preexisting_unlinked_creditor_auto_sync(), test_vehicle_owner_and_hire_challan_auto_vendor_provisioning() (+1 more)

### Community 194 - "fastag_import/router.py"
Cohesion: 0.18
Nodes (19): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+11 more)

### Community 195 - "ArrivalReport"
Cohesion: 0.18
Nodes (10): create_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report(), ArrivalReport, test_arrival_lr_options_and_auto_series() (+2 more)

### Community 196 - "matcher.py"
Cohesion: 0.25
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 197 - "ai/router.py"
Cohesion: 0.03
Nodes (62): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), build_job_preview_card(), handle_conversational_job_booking(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent() (+54 more)

### Community 198 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 199 - "get_gst_counter_info"
Cohesion: 0.16
Nodes (10): get_dl_counter(), get_gst_counter(), get_pan_counter(), get_rc_counter(), TaxApiTransactionItem, get_dl_counter_info(), get_gst_counter_info(), get_pan_counter_info() (+2 more)

### Community 200 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (19): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+11 more)

### Community 203 - "test_issuing_office_system.py"
Cohesion: 0.11
Nodes (33): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+25 more)

### Community 204 - "test_activity_audit_log_system.py"
Cohesion: 0.21
Nodes (6): build_readable_details(), get_activity_filters(), get_activity_stats(), UserActivity, audit_db(), test_activity_stats_and_filter_options()

### Community 205 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 206 - "LR"
Cohesion: 0.03
Nodes (71): _deser_role(), Entitlement, confirm_lr_draft(), ConfirmLRDraftRequest, AIOperationIdempotency, Consignee, Consigner, Location (+63 more)

### Community 208 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 209 - "TripAdvanceResponse"
Cohesion: 0.31
Nodes (9): TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, get_trip_advance(), serialize_trip_advance(), settle_trip_advance(), _trip_advance_load_options() (+1 more)

### Community 210 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 211 - "pytest"
Cohesion: 0.07
Nodes (13): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), health_check(), root() (+5 more)

### Community 212 - "normalize_financial_year"
Cohesion: 0.20
Nodes (12): fy_date_bounds(), normalize_financial_year(), DriverSettlementResponse, Config, get_company_vehicle_accounting_summary(), _driver_settlement_load_options(), get_driver_settlement(), list_driver_settlements() (+4 more)

### Community 214 - "get_group_company_ledger"
Cohesion: 0.22
Nodes (6): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), list_group_companies(), update_group_company(), GroupCompany

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "BillingClient"
Cohesion: 0.09
Nodes (37): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), create_receipt_voucher() (+29 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1943 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **88 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `ensure_record_office_access` to `test_ai_perfect_tms_enhancements.py`, `series_service.py`, `Job`, `fleet/router.py`, `ForbiddenException`, `ai/schemas.py`, `bank_statement_service.py`, `accounts/router.py`, `statements/router.py`, `profile/service.py`, `transport/service.py`, `typing`, `resolve_office_scope`, `update_api_center`, `settings/service.py`, `get_user_context`, `session`, `tenant_db/models.py`, `home/service.py`, `lr_draft_service.py`, `control/service.py`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/schemas.py`, `profile/router.py`, `ensure_record_office_access`, `misc/service.py`, `transport/schemas.py`, `reports/service.py`, `AIDraft`, `AsyncSession`, `create_contra_voucher`, `log_activity`, `create_purchase_bill`, `VoucherType`, `reports/router.py`, `query_activity_logs`, `Location`, `fastag_import/router.py`, `.__init__`, `ArrivalReport`, `ai/router.py`, `test_ai_real_postgres_redis.py`, `get_gst_counter_info`, `list_vendor_ledgers`, `LedgerEntry`, `EmailSetting`, `test_issuing_office_system.py`, `test_activity_audit_log_system.py`, `test_consignee_consigner_location.py`, `LR`, `einvoicing/router.py`, `test_loading_slip.py`, `update_email_settings`, `StructuredCard`, `settings/router.py`, `pytest`, `BillingClient`, `e2e_session`, `test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard`, `get_account_by_code`, `test_company_nature.py`, `einvoicing/router.py`?**
  _High betweenness centrality (0.113) - this node is a cross-community bridge._
- **Are the 642 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 642 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_perfect_tms_enhancements.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04336329984135378 - nodes in this community are weakly interconnected._
- **Why does `User` connect `fleet/router.py` to `test_ai_perfect_tms_enhancements.py`, `ensure_record_office_access`, `Job`, `ForbiddenException`, `ai/schemas.py`, `bank_statement_service.py`, `accounts/router.py`, `statements/router.py`, `profile/service.py`, `transport/service.py`, `typing`, `resolve_office_scope`, `update_api_center`, `settings/service.py`, `get_user_context`, `session`, `tenant_db/models.py`, `home/service.py`, `lr_draft_service.py`, `control/service.py`, `Tenant`, `Voucher`, `fastag-import-workspace.tsx`, `fastag_import/schemas.py`, `profile/router.py`, `fastag_import/service.py`, `ensure_record_office_access`, `transport/schemas.py`, `reports/service.py`, `AIDraft`, `AsyncSession`, `log_activity`, `reports/router.py`, `VoucherType`, `query_activity_logs`, `Location`, `list_vendor_ledgers`, `fastag_import/router.py`, `.__init__`, `accounting.py`, `ai/router.py`, `derive_financial_year`, `get_gst_counter_info`, `test_ai_real_postgres_redis.py`, `EmailSetting`, `test_issuing_office_system.py`, `test_activity_audit_log_system.py`, `LR`, `einvoicing/router.py`, `update_email_settings`, `StructuredCard`, `settings/router.py`, `test_regression_issues_1_to_5_wallet_plate_preview_skipped_discard`, `get_account_by_code`, `test_company_nature.py`, `einvoicing/router.py`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 665 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 665 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07993197278911565 - nodes in this community are weakly interconnected._
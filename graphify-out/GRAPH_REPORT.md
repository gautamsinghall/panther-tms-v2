# Graph Report - panther-tms-v2  (2026-11-28)

## Corpus Check
- 450 files · ~734,113 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5038 nodes · 20153 edges · 210 communities (103 shown, 107 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 2432 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1f46c695`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- badge.tsx
- StructuredCard
- sqlalchemy
- job_draft_service.py
- Button
- AsyncSession
- cn
- Fleet & Vehicle Maintenance Operations
- tools.py
- general-purchase/page.tsx
- tenancy.py
- transport/service.py
- User
- AsyncSession
- test_voucher_edit_e2e.py
- test_issuing_office_system.py
- General Consignor & Consignee Masters
- FreightTigerClient
- TestFASTagTracking
- errors.py
- general/router.py
- check_series_status
- chat_with_copilot
- react
- general/schemas.py
- formatCurrency
- bank_statement_service.py
- general-invoice/page.tsx
- ai/provider.py
- home/service.py
- classify_intent_and_entities
- create_general_invoice
- misc/service.py
- transport_reports/service.py
- FASTag Toll & Tracking Service (6)
- settings/router.py
- accounts/service.py
- package.json
- auth/service.py
- FASTag Toll & Tracking Service (7)
- settings/service.py
- getStoredAuth
- control/service.py
- reports/service.py
- get
- AsyncSession
- Job
- test_consignee_consigner_location.py
- test_ai_perfect_tms_enhancements.py
- Branch
- einvoicing/service.py
- tenant_db/models.py
- Client Component Flow
- asyncio
- ai/router.py
- BaseDraftBackend
- CompanyBankAccount
- statements/service.py
- transport/schemas.py
- accounts/schemas.py
- CompanySetting
- RedisDraftBackend
- dependencies
- toast-provider.tsx
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- activity/page.tsx
- BankStatementImport
- LR
- Client Component Flow (2)
- AIDraftStore
- Client Component Flow (3)
- InMemoryDraftBackend
- PageHeader
- hire-challan/page.tsx
- Any
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- upload_and_extract_document
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- PantherKnowledgeEngine
- pytest
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- update_existing_user
- GroupCompany
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- typing
- Docker Compose.Yml Component Flow (7)
- create_purchase_bill
- Docker Compose.Yml Component Flow (8)
- Multi-Tenant Auth & Permissions (9)
- create_series_master
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- update_fastag_trip_endpoint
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
- main.py
- asyncio
- test_issuing_office_system.py
- theme-context.tsx
- scripts
- tailwindcss
- get_email_setting
- email_service.py
- test_phase6_exit_criteria.py
- master_ledger_service.py

## God Nodes (most connected - your core abstractions)
1. `User` - 575 edges
2. `Branch` - 308 edges
3. `Tenant` - 259 edges
4. `apiClient()` - 209 edges
5. `PageHeader()` - 204 edges
6. `react` - 182 edges
7. `Button` - 171 edges
8. `lucide-react` - 157 edges
9. `cn()` - 144 edges
10. `chat_with_copilot()` - 141 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `_format_sim_trip()` --calls--> `detect_telecom_operator()`  [INFERRED]
  backend/app/modules/transport/router.py → backend/app/integrations/freight_tiger/client.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (210 total, 107 thin omitted)

### Community 0 - "badge.tsx"
Cohesion: 0.03
Nodes (66): Branch, CompanyBankAccount, INDIAN_BANKS, AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm (+58 more)

### Community 1 - "StructuredCard"
Cohesion: 0.08
Nodes (32): build_add_vehicle_driver_response(), _build_hc_idempotent_response(), build_how_to_lr_response(), _build_job_idempotent_response(), _build_lr_idempotent_response(), get_lr_explanation_markdown(), get_lr_guide_response(), AIStatusResponse (+24 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.09
Nodes (23): seed_plans_and_entitlements(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), lifespan(), normalize_tenant_locations_background(), seed_demo() (+15 more)

### Community 3 - "job_draft_service.py"
Cohesion: 0.06
Nodes (15): AIDraft, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number(), parse_hc_entities_from_text() (+7 more)

### Community 4 - "Button"
Cohesion: 0.05
Nodes (69): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+61 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (104): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html(), close_sim_trip() (+96 more)

### Community 6 - "cn"
Cohesion: 0.04
Nodes (85): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+77 more)

### Community 7 - "Fleet & Vehicle Maintenance Operations"
Cohesion: 0.05
Nodes (94): create_document(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_trip_expense(), delete_tyre() (+86 more)

### Community 8 - "tools.py"
Cohesion: 0.08
Nodes (24): clean_vehicle_number(), get_active_lr_draft(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), stream_chat_with_copilot(), execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+16 more)

### Community 9 - "general-purchase/page.tsx"
Cohesion: 0.05
Nodes (36): ContraAccountOption, ContraType, LedgerEntry, numberToWords(), VoucherRecord, BillAllocationRecord, CustomerOption, EligibleInvoice (+28 more)

### Community 10 - "tenancy.py"
Cohesion: 0.12
Nodes (12): TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_id_from_request(), invalidate_tenant_cache(), _verify_tenant_active(), get_current_tenant() (+4 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (90): AppException, ArrivalReportCreate, LoadingSlipCreate, add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total(), check_and_deduct_fastag_credit() (+82 more)

### Community 12 - "User"
Cohesion: 0.04
Nodes (68): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+60 more)

### Community 13 - "AsyncSession"
Cohesion: 0.14
Nodes (31): change_user_password(), create_new_branch(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+23 more)

### Community 14 - "test_voucher_edit_e2e.py"
Cohesion: 0.11
Nodes (26): JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), get_account_by_code(), get_journal_adjustment_types_list(), preview_journal_voucher(), journal_session() (+18 more)

### Community 15 - "test_issuing_office_system.py"
Cohesion: 0.13
Nodes (16): delete_branch_record(), build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), log_activity(), query_activity_logs(), test_activity_logging_records_exact_details() (+8 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.09
Nodes (56): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vendor() (+48 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.09
Nodes (8): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_sim_wallet_balance(), TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (14): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagCooldownUpdate, FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info() (+6 more)

### Community 19 - "errors.py"
Cohesion: 0.11
Nodes (13): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, QuotaExceededException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+5 more)

### Community 20 - "general/router.py"
Cohesion: 0.10
Nodes (47): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+39 more)

### Community 21 - "check_series_status"
Cohesion: 0.10
Nodes (24): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+16 more)

### Community 22 - "chat_with_copilot"
Cohesion: 0.05
Nodes (50): _matches_permission(), chat_with_copilot(), handle_record_prefill_intent(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft() (+42 more)

### Community 23 - "react"
Cohesion: 0.04
Nodes (129): BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationItem, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord (+121 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (37): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsignerUpdate, GroupCompanyCreate, GroupCompanyLedgerResponse (+29 more)

### Community 25 - "formatCurrency"
Cohesion: 0.03
Nodes (108): BalanceSheetPage(), LedgerReportPage(), TrialBalancePage(), OpeningBalanceDetailsPage(), OutstandingCreditorsPage(), OutstandingDebtorsPage(), TDSReturnPage(), Consignment360Content() (+100 more)

### Community 26 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (27): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess(), normalize_text() (+19 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "ai/provider.py"
Cohesion: 0.08
Nodes (18): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+10 more)

### Community 29 - "home/service.py"
Cohesion: 0.13
Nodes (30): get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), ActiveTransitMovement, BusinessOverviewData, CorridorVolume (+22 more)

### Community 30 - "classify_intent_and_entities"
Cohesion: 0.09
Nodes (15): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+7 more)

### Community 31 - "create_general_invoice"
Cohesion: 0.14
Nodes (21): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAgainstInvoiceCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), create_receipt_voucher(), test_exempt_general_invoice() (+13 more)

### Community 32 - "misc/service.py"
Cohesion: 0.05
Nodes (109): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+101 more)

### Community 33 - "transport_reports/service.py"
Cohesion: 0.10
Nodes (34): TransportInvoiceCreate, get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled() (+26 more)

### Community 34 - "FASTag Toll & Tracking Service (6)"
Cohesion: 0.11
Nodes (33): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, CompanySettingResponse, DLLookupResponse (+25 more)

### Community 35 - "settings/router.py"
Cohesion: 0.15
Nodes (30): list_roles(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+22 more)

### Community 36 - "accounts/service.py"
Cohesion: 0.06
Nodes (54): CreditDebitNoteCreate, VoucherCreate, check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_credit_debit_note(), create_payment_against_purchase(), create_receipt_against_invoice() (+46 more)

### Community 37 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 38 - "auth/service.py"
Cohesion: 0.10
Nodes (30): build_user_navigation(), get_me(), get_user_navigation(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+22 more)

### Community 39 - "FASTag Toll & Tracking Service (7)"
Cohesion: 0.17
Nodes (31): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_gst_pan_client(), ApiCenterSettingResponse, TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), create_branch() (+23 more)

### Community 40 - "settings/service.py"
Cohesion: 0.24
Nodes (9): update_staff_recipient(), StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _ensure_email_tables_exist(), _format_recipient_response(), list_staff_recipients(), update_staff_recipient() (+1 more)

### Community 41 - "getStoredAuth"
Cohesion: 0.03
Nodes (101): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchData, CompanySettingData, HireChallanOption (+93 more)

### Community 42 - "control/service.py"
Cohesion: 0.10
Nodes (31): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+23 more)

### Community 43 - "reports/service.py"
Cohesion: 0.09
Nodes (51): download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+43 more)

### Community 44 - "get"
Cohesion: 0.11
Nodes (14): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_manual_series_ranges(), get_permissions_schema_endpoint(), list_activity_logs(), list_staff_recipients() (+6 more)

### Community 45 - "AsyncSession"
Cohesion: 0.13
Nodes (26): create_role(), create_series_category(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient() (+18 more)

### Community 46 - "Job"
Cohesion: 0.11
Nodes (23): _build_job_response(), JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), get_all_jobs(), update_job() (+15 more)

### Community 47 - "test_consignee_consigner_location.py"
Cohesion: 0.12
Nodes (14): update_consignee(), ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate, ConsignerBase, ConsignerCreate, ConsignerResponse (+6 more)

### Community 48 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (43): build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), is_instructional_inquiry() (+35 more)

### Community 49 - "Branch"
Cohesion: 0.05
Nodes (72): Entitlement, Plan, PlatformAdmin, Tenant, confirm_hire_challan_draft(), confirm_job_draft(), ConfirmHireChallanDraftRequest, ConfirmJobDraftRequest (+64 more)

### Community 50 - "einvoicing/service.py"
Cohesion: 0.08
Nodes (20): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns() (+12 more)

### Community 51 - "tenant_db/models.py"
Cohesion: 0.11
Nodes (13): FastagCooldown, GroupNature, HireChallanStatus, LRStatus, PODCondition, PODRecord, PODVerificationStatus, SIMConsentStatus (+5 more)

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "asyncio"
Cohesion: 0.15
Nodes (11): ContraVoucherCreate, create_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer(), test_contra_voiding_reversal() (+3 more)

### Community 54 - "ai/router.py"
Cohesion: 0.03
Nodes (55): is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent() (+47 more)

### Community 56 - "CompanyBankAccount"
Cohesion: 0.15
Nodes (16): CompanyBankAccountCreate, CompanyBankAccountResponse, calculate_bank_account_balance(), create_company_bank_account(), get_company_bank_account(), get_default_bank_account_for_office(), list_company_bank_accounts(), lookup_ifsc() (+8 more)

### Community 57 - "statements/service.py"
Cohesion: 0.24
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "transport/schemas.py"
Cohesion: 0.04
Nodes (59): ArrivalReportBase, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleCreate, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult (+51 more)

### Community 59 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (43): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+35 more)

### Community 60 - "CompanySetting"
Cohesion: 0.13
Nodes (10): update_company(), BranchUpdate, CompanySettingUpdate, EmailSettingResponse, EmailSettingUpdate, get_email_setting(), update_company_setting(), update_email_setting() (+2 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "activity/page.tsx"
Cohesion: 0.12
Nodes (20): ActivityLog, ActivityStats, FilterOptions, UserActivityLogPage(), FastagTrackingPage(), FastagTripSummary, LRSummary, computePathDistanceKm() (+12 more)

### Community 67 - "BankStatementImport"
Cohesion: 0.15
Nodes (8): get_skipped_entries_report(), get_bank_statement_import(), get_skipped_entries_report_endpoint(), import_bank_statement_file(), list_bank_statement_imports(), map_import_response(), void_bank_statement_import_endpoint(), BankStatementImport

### Community 68 - "LR"
Cohesion: 0.04
Nodes (59): validate_and_update_job_draft(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date() (+51 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 73 - "PageHeader"
Cohesion: 0.05
Nodes (131): CompanyBankAccountsPage(), ContraVoucherPage(), CreditDebitNotesPage(), GeneralInvoicePage(), JournalVouchersPage(), MasterLedgerPage(), PaymentVoucherPage(), ProformaInvoicePage() (+123 more)

### Community 74 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "upload_and_extract_document"
Cohesion: 0.18
Nodes (4): clear_chat_session(), get_ai_tenant_db(), log_blocked_rbac_attempt(), upload_and_extract_document()

### Community 83 - "PantherKnowledgeEngine"
Cohesion: 0.12
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 84 - "pytest"
Cohesion: 0.03
Nodes (49): confirm_lr_draft(), ConfirmLRDraftRequest, AIOperationIdempotency, UserActivity, test_accounts_double_entry_reconciliation_and_void(), anyio_backend(), test_cross_tenant_isolation_on_draft_confirmation(), test_draft_modification_invalidates_confirmation_token() (+41 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "update_existing_user"
Cohesion: 0.27
Nodes (9): update_series_category(), update_series_master(), update_user(), SeriesCategoryUpdate, SeriesMasterUpdate, UserUpdate, update_existing_user(), update_series_category() (+1 more)

### Community 88 - "GroupCompany"
Cohesion: 0.28
Nodes (6): update_group_company(), _assign_billing_clients(), create_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "typing"
Cohesion: 0.12
Nodes (21): get_current_company_admin(), get_current_office(), get_current_user(), require_permission(), _check_permission(), EntitlementLockedException, ForbiddenException, require_accounts_permission() (+13 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "create_purchase_bill"
Cohesion: 0.12
Nodes (22): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_payment_voucher(), create_purchase_bill() (+14 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "create_series_master"
Cohesion: 0.25
Nodes (8): create_series_master(), list_series_categories(), list_series_masters(), SeriesMasterCreate, ensure_series_table_schema(), create_series_master(), get_all_series_categories(), get_all_series_masters()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 183 - "main.py"
Cohesion: 0.11
Nodes (8): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 187 - "test_issuing_office_system.py"
Cohesion: 0.21
Nodes (16): get_all_lrs(), UserOfficeAssignment, audit_db(), test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence() (+8 more)

### Community 188 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 195 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 196 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 198 - "get_email_setting"
Cohesion: 0.22
Nodes (5): get_email_settings(), update_email_settings(), EmailSettingUpdate, get_email_setting(), update_email_setting()

### Community 200 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 204 - "test_phase6_exit_criteria.py"
Cohesion: 0.20
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 210 - "master_ledger_service.py"
Cohesion: 0.06
Nodes (47): ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary(), get_or_create_party_account() (+39 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1707 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **107 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `StructuredCard`, `job_draft_service.py`, `Fleet & Vehicle Maintenance Operations`, `tools.py`, `User`, `AsyncSession`, `test_voucher_edit_e2e.py`, `test_issuing_office_system.py`, `general/router.py`, `chat_with_copilot`, `bank_statement_service.py`, `ai/provider.py`, `home/service.py`, `misc/service.py`, `transport_reports/service.py`, `settings/router.py`, `accounts/service.py`, `auth/service.py`, `FASTag Toll & Tracking Service (7)`, `settings/service.py`, `control/service.py`, `reports/service.py`, `get`, `AsyncSession`, `Job`, `test_consignee_consigner_location.py`, `test_ai_perfect_tms_enhancements.py`, `Branch`, `tenant_db/models.py`, `ai/router.py`, `CompanyBankAccount`, `test_issuing_office_system.py`, `CompanySetting`, `BankStatementImport`, `LR`, `get_email_setting`, `email_service.py`, `upload_and_extract_document`, `master_ledger_service.py`, `pytest`, `update_existing_user`, `GroupCompany`, `typing`, `create_series_master`, `update_fastag_trip_endpoint`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 426 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `get_current_company_admin()`) actually correct?**
  _`User` has 426 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `badge.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.029605263157894735 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `StructuredCard`, `job_draft_service.py`, `AsyncSession`, `tools.py`, `transport/service.py`, `User`, `test_voucher_edit_e2e.py`, `test_issuing_office_system.py`, `general/router.py`, `check_series_status`, `chat_with_copilot`, `bank_statement_service.py`, `home/service.py`, `create_general_invoice`, `transport_reports/service.py`, `FASTag Toll & Tracking Service (6)`, `settings/router.py`, `accounts/service.py`, `auth/service.py`, `FASTag Toll & Tracking Service (7)`, `settings/service.py`, `control/service.py`, `reports/service.py`, `get`, `AsyncSession`, `Job`, `test_consignee_consigner_location.py`, `test_ai_perfect_tms_enhancements.py`, `tenant_db/models.py`, `asyncio`, `ai/router.py`, `CompanyBankAccount`, `test_issuing_office_system.py`, `CompanySetting`, `LR`, `upload_and_extract_document`, `master_ledger_service.py`, `pytest`, `update_existing_user`, `typing`, `create_purchase_bill`, `create_series_master`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 233 inferred relationships involving `Branch` (e.g. with `get_current_office()` and `get_user_office_context()`) actually correct?**
  _`Branch` has 233 INFERRED edges - model-reasoned connections that need verification._
- **Should `StructuredCard` be split into smaller, more focused modules?**
  _Cohesion score 0.07982583454281568 - nodes in this community are weakly interconnected._
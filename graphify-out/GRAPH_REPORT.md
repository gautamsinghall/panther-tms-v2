# Graph Report - panther-tms-v2  (2026-12-10)

## Corpus Check
- 457 files · ~797,160 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5390 nodes · 22729 edges · 228 communities (101 shown, 127 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 2388 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `485b25f2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- master-ledger/page.tsx
- Tenant
- control/service.py
- ai/router.py
- trip_service.py
- AsyncSession
- utils.ts
- fleet/router.py
- settings/router.py
- Button
- Location
- transport/service.py
- resolve_office_scope
- test_ai_real_postgres_redis.py
- profile/service.py
- Account
- PantherKnowledgeEngine
- FreightTigerClient
- TestFASTagTracking
- auth/router.py
- AppException
- bank_statement_service.py
- cn
- PageHeader
- general/schemas.py
- jobs/page.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- ChatMessage
- Job
- ensure_record_office_access
- FastAPI
- StructuredCard
- create_purchase_bill
- Plan
- series_service.py
- Voucher
- profile/schemas.py
- accounts/schemas.py
- getStoredAuth
- test_gps_tracking.py
- reports/service.py
- classify_intent_and_entities
- test_ai_phase4_job_and_challan.py
- tools.py
- tenant_db/models.py
- settings/router.py
- package.json
- create_contra_voucher
- Client Component Flow
- misc/schemas.py
- test_sim_tracking_wallet.py
- toast-provider.tsx
- statements/service.py
- dependencies.py
- lr-booking/page.tsx
- CompanyBankAccount
- session
- dependencies
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- get_consignee
- Client Component Flow (2)
- list_vendors
- Client Component Flow (3)
- get_group_company_ledger
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- AIDraftStore
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- build_system_prompt
- field_validator
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- BaseDraftBackend
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- pytest
- Docker Compose.Yml Component Flow (8)
- InMemoryDraftBackend
- Multi-Tenant Auth & Permissions (9)
- errors.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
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
- theme-context.tsx
- initialize_tenant_schema_and_admin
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
- RedisDraftBackend
- AsyncSession
- settings/roles/page.tsx
- Any
- get_hc_register
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- seed_tally_chart_of_accounts_for_office
- get_permissions_schema
- normalize_val
- list_unassigned_billing_clients
- test_live_api.py
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 651 edges
2. `Branch` - 426 edges
3. `Tenant` - 240 edges
4. `apiClient()` - 220 edges
5. `PageHeader()` - 209 edges
6. `react` - 191 edges
7. `resolve_office_scope()` - 186 edges
8. `Button` - 177 edges
9. `lucide-react` - 161 edges
10. `ensure_record_office_access()` - 156 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `get_current_user()` --uses--> `Role`  [INFERRED]
  backend/app/auth/dependencies.py → backend/app/tenant_db/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (228 total, 127 thin omitted)

### Community 0 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 1 - "Tenant"
Cohesion: 0.04
Nodes (60): Tenant, detect_language(), get_authorized_navigation_catalog(), resolve_navigation_suggestions(), is_instructional_inquiry(), call_llm(), is_provider_configured(), detect_language_with_history() (+52 more)

### Community 2 - "control/service.py"
Cohesion: 0.07
Nodes (42): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+34 more)

### Community 3 - "ai/router.py"
Cohesion: 0.04
Nodes (49): get_user_assigned_office_ids(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), extract_claim_tokens(), find_ungrounded_claims() (+41 more)

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (48): get_driver_ledger_detail(), list_driver_ledgers(), LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+40 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (110): generate_job_import_template(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html() (+102 more)

### Community 6 - "utils.ts"
Cohesion: 0.04
Nodes (74): ApiCenterData, FastagWalletData, FastagWalletTxn, ApiCenterData, GPSTrackingApiPage(), ApiCenterData, GSTApiPage(), TaxCounterData (+66 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.08
Nodes (54): create_document(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_fastag_expense() (+46 more)

### Community 8 - "settings/router.py"
Cohesion: 0.12
Nodes (31): check_series(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+23 more)

### Community 9 - "Button"
Cohesion: 0.03
Nodes (152): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+144 more)

### Community 10 - "Location"
Cohesion: 0.07
Nodes (30): CompanyVehicle, Consignee, Consigner, Location, MarketVehicle, Role, RolePermission, setup_test_tms_db() (+22 more)

### Community 11 - "transport/service.py"
Cohesion: 0.03
Nodes (125): ArrivalReportCreate, CompanyVehicleUpdate, DriverBase, DriverCreate, DriverResponse, DriverUpdate, EWayBillBase, EWayBillCreate (+117 more)

### Community 12 - "resolve_office_scope"
Cohesion: 0.05
Nodes (80): check_entitlement_limit(), resolve_office_scope(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+72 more)

### Community 13 - "test_ai_real_postgres_redis.py"
Cohesion: 0.02
Nodes (53): health_check(), normalize_tenant_locations_background(), root(), AIDraft, compute_canonical_hash(), validate_and_update_job_draft(), _call_groq(), _call_nvidia() (+45 more)

### Community 14 - "profile/service.py"
Cohesion: 0.11
Nodes (37): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+29 more)

### Community 15 - "Account"
Cohesion: 0.08
Nodes (33): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary(), get_staff_imprest_ledger_detail() (+25 more)

### Community 16 - "PantherKnowledgeEngine"
Cohesion: 0.12
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (14): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagCooldownUpdate, FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info() (+6 more)

### Community 19 - "auth/router.py"
Cohesion: 0.10
Nodes (30): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+22 more)

### Community 20 - "AppException"
Cohesion: 0.06
Nodes (40): AppException, create_new_role(), create_new_user(), create_series_category(), create_series_master(), create_staff_recipient(), delete_existing_role(), delete_series_category() (+32 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (28): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+20 more)

### Community 22 - "cn"
Cohesion: 0.03
Nodes (97): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, PANApiPage(), TaxCounterData, TaxTransactionItem (+89 more)

### Community 23 - "PageHeader"
Cohesion: 0.05
Nodes (95): BranchItem, IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, IRNListPage(), EmployeeImprestPage(), EmployeeMasterPage() (+87 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (40): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+32 more)

### Community 25 - "jobs/page.tsx"
Cohesion: 0.03
Nodes (105): FastagTrackingPage(), FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage (+97 more)

### Community 26 - "general/service.py"
Cohesion: 0.10
Nodes (52): create_billing_client(), create_consignee(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+44 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.06
Nodes (61): FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceUpdate, TripAdvanceBase, TripAdvanceCreate, TripAdvanceLineInput (+53 more)

### Community 29 - "home/service.py"
Cohesion: 0.07
Nodes (46): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+38 more)

### Community 30 - "ChatMessage"
Cohesion: 0.06
Nodes (44): anonymize_system_context(), chat_with_copilot(), get_blocked_delete_message(), _log_ai_turn(), ChatMessage, ChatRequest, anyio_backend(), copilot_env() (+36 more)

### Community 31 - "Job"
Cohesion: 0.09
Nodes (33): _build_job_response(), JobBase, JobCreate, JobResponse, JobUpdate, LRCreate, LRUpdate, create_job() (+25 more)

### Community 32 - "ensure_record_office_access"
Cohesion: 0.13
Nodes (40): ensure_record_office_access(), resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+32 more)

### Community 33 - "FastAPI"
Cohesion: 0.13
Nodes (23): JournalEntryLineCreate, JournalVoucherCreate, create_journal_voucher(), get_account_by_code(), get_journal_adjustment_types_list(), test_accrued_income_accounting(), test_adjustment_types_list(), test_cash_bank_restricted_by_default() (+15 more)

### Community 34 - "StructuredCard"
Cohesion: 0.13
Nodes (22): build_add_vehicle_driver_response(), build_how_to_lr_response(), get_lr_explanation_markdown(), NavigationSuggestion, StructuredCard, addConsigneePrompt(), driverBalance(), format_currency() (+14 more)

### Community 35 - "create_purchase_bill"
Cohesion: 0.13
Nodes (20): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, create_payment_voucher(), create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor() (+12 more)

### Community 36 - "Plan"
Cohesion: 0.04
Nodes (56): Entitlement, Plan, PlatformAdmin, clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text() (+48 more)

### Community 37 - "series_service.py"
Cohesion: 0.15
Nodes (15): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+7 more)

### Community 38 - "Voucher"
Cohesion: 0.06
Nodes (57): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment() (+49 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.09
Nodes (31): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest, CompanySettingResponse (+23 more)

### Community 40 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (46): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+38 more)

### Community 41 - "getStoredAuth"
Cohesion: 0.02
Nodes (146): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchData, CompanySettingData, LedgerEntry (+138 more)

### Community 42 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (20): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+12 more)

### Community 43 - "reports/service.py"
Cohesion: 0.08
Nodes (54): download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+46 more)

### Community 44 - "classify_intent_and_entities"
Cohesion: 0.05
Nodes (25): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+17 more)

### Community 45 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.04
Nodes (40): QuotaExceededException, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number(), parse_hc_entities_from_text(), validate_and_update_hc_draft(), build_job_preview_card() (+32 more)

### Community 47 - "tools.py"
Cohesion: 0.07
Nodes (36): clean_vehicle_number(), stream_chat_with_copilot(), event_generator(), execute_accounting_tool(), execute_branch_tool(), execute_client_tool(), execute_consigner_consignee_tool(), execute_document_tool() (+28 more)

### Community 48 - "tenant_db/models.py"
Cohesion: 0.06
Nodes (41): ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_or_create_party_account(), list_company_vehicle_ledgers(), seed_indian_accounting_chart_of_accounts(), ArrivalReportUpdate, get_all_hire_challans(), BillingClient (+33 more)

### Community 49 - "settings/router.py"
Cohesion: 0.10
Nodes (42): create_role(), list_roles(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+34 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "create_contra_voucher"
Cohesion: 0.15
Nodes (11): ContraVoucherCreate, create_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit(), test_cash_to_cash_internal_transfer(), test_contra_voiding_reversal() (+3 more)

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "misc/schemas.py"
Cohesion: 0.12
Nodes (24): AccountBase, AccountCreate, AccountResponse, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, EmployeeImprestActivationRequest, EmployeeMasterBase (+16 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.12
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "dependencies.py"
Cohesion: 0.12
Nodes (29): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission() (+21 more)

### Community 59 - "lr-booking/page.tsx"
Cohesion: 0.12
Nodes (19): LRRecord, SelectOption, SeriesRangeItem, STANDARD_VEHICLE_TYPES, ShipmentStatusPage(), ShipmentStatusRedirectContent(), LinkedJobData, LinkedJobSummaryCard() (+11 more)

### Community 60 - "CompanyBankAccount"
Cohesion: 0.24
Nodes (13): CompanyBankAccountCreate, CompanyBankAccountResponse, create_company_bank_account(), get_company_bank_account(), list_company_bank_accounts(), lookup_ifsc(), mask_account_number(), set_default_bank_account() (+5 more)

### Community 61 - "session"
Cohesion: 0.07
Nodes (31): list_consignees(), list_consigners(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date() (+23 more)

### Community 62 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.10
Nodes (45): AccountUpdate, ChargeHeadUpdate, EmployeeMasterUpdate, GroupInPrimaryUpdate, PrimaryGroupUpdate, SubgroupInGroupUpdate, TaxCategoryUpdate, activate_employee_imprest() (+37 more)

### Community 68 - "get_consignee"
Cohesion: 0.38
Nodes (5): ConsignerBase, ConsignerCreate, ConsignerResponse, test_consignee_location_sync(), test_consigner_location_sync()

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "get_group_company_ledger"
Cohesion: 0.24
Nodes (5): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), update_group_company(), GroupCompany

### Community 73 - "react"
Cohesion: 0.04
Nodes (112): VoucherRecord, EInvoiceRecord, TaxpayerDetails, EmployeeRecord, defaultInitialValues, EmployeeRecord, BillingClientRef, GroupCompanyLedgerResponse (+104 more)

### Community 74 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 75 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 83 - "build_system_prompt"
Cohesion: 0.15
Nodes (10): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), build_page_help_response(), get_greeting_response(), get_page_awareness_response(), test_prompt_injection_neutralization() (+2 more)

### Community 84 - "field_validator"
Cohesion: 0.11
Nodes (5): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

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

### Community 95 - "pytest"
Cohesion: 0.10
Nodes (30): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+22 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.07
Nodes (20): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+12 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.08
Nodes (20): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns() (+12 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 143 - "initialize_tenant_schema_and_admin"
Cohesion: 0.18
Nodes (7): initialize_tenant_schema_and_admin(), _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 182 - "AsyncSession"
Cohesion: 0.15
Nodes (31): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+23 more)

### Community 190 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 200 - "get_hc_register"
Cohesion: 0.35
Nodes (8): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.08
Nodes (36): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+28 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 211 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 231 - "User"
Cohesion: 0.10
Nodes (60): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+52 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1846 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **127 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `Tenant`, `control/service.py`, `ai/router.py`, `fleet/router.py`, `settings/router.py`, `Location`, `transport/service.py`, `resolve_office_scope`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `initialize_tenant_schema_and_admin`, `Account`, `auth/router.py`, `AppException`, `bank_statement_service.py`, `home/service.py`, `ChatMessage`, `Job`, `ensure_record_office_access`, `FastAPI`, `StructuredCard`, `Plan`, `Voucher`, `reports/service.py`, `classify_intent_and_entities`, `test_ai_phase4_job_and_challan.py`, `tools.py`, `tenant_db/models.py`, `settings/router.py`, `AsyncSession`, `dependencies.py`, `session`, `get_hc_register`, `transport_reports/service.py`, `get_permissions_schema`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Are the 332 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 332 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `master-ledger/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `resolve_office_scope` to `Tenant`, `control/service.py`, `ai/router.py`, `AsyncSession`, `fleet/router.py`, `Location`, `transport/service.py`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `initialize_tenant_schema_and_admin`, `Account`, `auth/router.py`, `AppException`, `bank_statement_service.py`, `home/service.py`, `ChatMessage`, `Job`, `ensure_record_office_access`, `FastAPI`, `StructuredCard`, `create_purchase_bill`, `Plan`, `series_service.py`, `Voucher`, `profile/schemas.py`, `reports/service.py`, `classify_intent_and_entities`, `test_ai_phase4_job_and_challan.py`, `tools.py`, `tenant_db/models.py`, `settings/router.py`, `create_contra_voucher`, `AsyncSession`, `dependencies.py`, `CompanyBankAccount`, `session`, `get_hc_register`, `transport_reports/service.py`, `pytest`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 332 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 332 INFERRED edges - model-reasoned connections that need verification._
- **Should `Tenant` be split into smaller, more focused modules?**
  _Cohesion score 0.04290091930541369 - nodes in this community are weakly interconnected._
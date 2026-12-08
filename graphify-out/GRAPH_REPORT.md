# Graph Report - panther-tms-v2  (2026-12-08)

## Corpus Check
- 470 files · ~803,242 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5369 nodes · 22818 edges · 212 communities (100 shown, 112 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 2729 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ffea542d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Badge
- Tenant
- sqlalchemy
- test_ai_real_postgres_redis.py
- trip_service.py
- AsyncSession
- Button
- fleet/router.py
- field_validator
- payment-voucher/page.tsx
- cn
- transport/service.py
- Branch
- main.py
- profile/service.py
- log_activity
- General Consignor & Consignee Masters
- FreightTigerClient
- TestFASTagTracking
- errors.py
- general/router.py
- bank_statement_service.py
- branches/page.tsx
- PageHeader
- general/schemas.py
- formatCurrency
- ensure_record_office_access
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- chat_with_copilot
- Voucher
- misc/service.py
- GSPProviderInterface
- fleet/service.py
- settings/router.py
- ai/router.py
- SeriesMaster
- hire-challan/page.tsx
- profile/schemas.py
- settings/service.py
- general-purchase/page.tsx
- control/service.py
- reports/service.py
- typing
- einvoicing/router.py
- Tenant
- Account
- AsyncSession
- package.json
- build_system_prompt
- Client Component Flow
- sanitize_chat_history_for_external_llm
- _propagate_child_issuing_office_id
- Any
- toast-provider.tsx
- statements/service.py
- test_gps_tracking.py
- accounts/schemas.py
- einvoicing/service.py
- session
- dependencies
- signup/page.tsx
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- test_transport_invoice_voucher_e2e.py
- TripAdvanceResponse
- Client Component Flow (2)
- pydantic
- Client Component Flow (3)
- process_async_job
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- tenant_db/models.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- test_ai_perfect_tms_enhancements.py
- get_gps_history
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- test_ai_phase3_lr_creation.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- create_purchase_bill
- Docker Compose.Yml Component Flow (8)
- Multi-Tenant Auth & Permissions (9)
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- daybook/page.tsx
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
- AsyncSession
- clsx
- framer-motion
- email_service.py
- fastag_expense_service.py
- transport_reports/service.py
- test_live_api.py
- auth/router.py
- reports/router.py
- get_trip_details_from_db
- update_email_settings

## God Nodes (most connected - your core abstractions)
1. `User` - 652 edges
2. `Branch` - 543 edges
3. `Tenant` - 261 edges
4. `apiClient()` - 216 edges
5. `PageHeader()` - 207 edges
6. `react` - 190 edges
7. `Button` - 175 edges
8. `lucide-react` - 161 edges
9. `ensure_record_office_access()` - 156 edges
10. `cn()` - 153 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `lookup_rc()` --calls--> `get_rc_client()`  [INFERRED]
  backend/app/modules/profile/service.py → backend/app/integrations/rc_verification/client.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (212 total, 112 thin omitted)

### Community 0 - "Badge"
Cohesion: 0.04
Nodes (50): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, AccountItem (+42 more)

### Community 1 - "Tenant"
Cohesion: 0.05
Nodes (54): clean_vehicle_number(), stream_chat_with_copilot(), event_generator(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+46 more)

### Community 2 - "sqlalchemy"
Cohesion: 0.08
Nodes (27): PlatformAdmin, Tenant, seed_plans_and_entitlements(), resolve_freight_tiger_token(), close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker() (+19 more)

### Community 3 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (60): Entitlement, QuotaExceededException, AIDraft, AIDraftStore, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), normalize_vehicle_number() (+52 more)

### Community 4 - "trip_service.py"
Cohesion: 0.18
Nodes (26): TripAdvanceUpdate, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements(), _build_and_validate_advance_lines(), _compute_expense_totals_from_payload(), create_trip_advance() (+18 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (150): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html() (+142 more)

### Community 6 - "Button"
Cohesion: 0.05
Nodes (58): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+50 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.14
Nodes (41): create_document(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_fastag_expense() (+33 more)

### Community 8 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.04
Nodes (39): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+31 more)

### Community 10 - "cn"
Cohesion: 0.04
Nodes (75): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+67 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (83): allocate_or_validate_voucher_number(), extract_sequence_number(), get_all_used_numbers_for_doc(), ArrivalReportCreate, add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total() (+75 more)

### Community 12 - "Branch"
Cohesion: 0.04
Nodes (83): check_entitlement_limit(), is_admin_user(), resolve_office_scope(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+75 more)

### Community 13 - "main.py"
Cohesion: 0.03
Nodes (32): CacheControlMiddleware, health_check(), preflight_handler(), root(), _call_groq(), _call_nvidia(), _call_openai(), _is_valid_key() (+24 more)

### Community 14 - "profile/service.py"
Cohesion: 0.15
Nodes (37): get_gst_pan_client(), test_gst(), test_pan(), GSTLookupResponse, GSTTestRequest, GSTTestResponse, PANLookupResponse, PANTestRequest (+29 more)

### Community 15 - "log_activity"
Cohesion: 0.10
Nodes (10): create_new_user(), update_existing_user(), build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), UserOfficeAssignment, _load_user() (+2 more)

### Community 16 - "General Consignor & Consignee Masters"
Cohesion: 0.07
Nodes (66): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+58 more)

### Community 17 - "FreightTigerClient"
Cohesion: 0.07
Nodes (9): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_sim_wallet_balance(), TestSimOperatorAndRealData, TestSIMTrackingFreightTiger (+1 more)

### Community 18 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (16): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagCooldownUpdate, FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info() (+8 more)

### Community 19 - "errors.py"
Cohesion: 0.11
Nodes (13): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+5 more)

### Community 20 - "general/router.py"
Cohesion: 0.08
Nodes (60): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+52 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (30): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+22 more)

### Community 22 - "branches/page.tsx"
Cohesion: 0.18
Nodes (12): BranchItem, IssuingOfficesPage(), ProfileBranchRedirect(), CountrySelect(), GstinInput(), StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT (+4 more)

### Community 23 - "PageHeader"
Cohesion: 0.05
Nodes (115): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage() (+107 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (44): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+36 more)

### Community 25 - "formatCurrency"
Cohesion: 0.02
Nodes (177): loadPurchaseRegister(), FastagTrackingPage(), FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary (+169 more)

### Community 26 - "ensure_record_office_access"
Cohesion: 0.13
Nodes (41): ensure_record_office_access(), resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+33 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.05
Nodes (38): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+30 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (45): FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, LinkedAdvanceSummaryItem, RepairServiceBase, RepairServiceResponse, Config, TripAdvanceBase (+37 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (31): get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), ActiveTransitMovement, BusinessOverviewData, CorridorVolume (+23 more)

### Community 30 - "chat_with_copilot"
Cohesion: 0.05
Nodes (52): chat_with_copilot(), get_active_lr_draft(), handle_record_prefill_intent(), ChatMessage, ChatRequest, anyio_backend(), copilot_env(), test_active_draft_destination_slot_filling() (+44 more)

### Community 31 - "Voucher"
Cohesion: 0.05
Nodes (87): CompanyBankAccountResponse, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, VoucherCreate (+79 more)

### Community 32 - "misc/service.py"
Cohesion: 0.07
Nodes (68): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+60 more)

### Community 34 - "fleet/service.py"
Cohesion: 0.13
Nodes (25): RepairServiceCreate, RepairServiceUpdate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate, VehicleHealthUpdate, create_document(), create_service() (+17 more)

### Community 35 - "settings/router.py"
Cohesion: 0.12
Nodes (39): get_permissions_schema(), get_permissions_schema_endpoint(), list_roles(), map_user_to_list_item(), update_role(), update_user(), ActivityFiltersResponse, ActivityOfficeOption (+31 more)

### Community 36 - "ai/router.py"
Cohesion: 0.03
Nodes (55): get_user_assigned_office_ids(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), is_valid_indian_vehicle(), extract_claim_tokens() (+47 more)

### Community 37 - "SeriesMaster"
Cohesion: 0.15
Nodes (15): _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), ensure_series_table_schema(), format_series_number(), get_manual_series_ranges(), get_real_voucher_usage(), initialize_all_standard_series() (+7 more)

### Community 38 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.09
Nodes (31): change_user_password(), test_dl(), test_ewb(), test_rc(), ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate (+23 more)

### Community 40 - "settings/service.py"
Cohesion: 0.12
Nodes (27): create_role(), create_series_category(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient(), update_series_category(), update_staff_recipient() (+19 more)

### Community 41 - "general-purchase/page.tsx"
Cohesion: 0.03
Nodes (78): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+70 more)

### Community 42 - "control/service.py"
Cohesion: 0.09
Nodes (33): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+25 more)

### Community 43 - "reports/service.py"
Cohesion: 0.11
Nodes (35): BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse, ExportJobCreate (+27 more)

### Community 44 - "typing"
Cohesion: 0.09
Nodes (13): get_current_user(), TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_id_from_request(), invalidate_tenant_cache(), _verify_tenant_active(), get_current_tenant() (+5 more)

### Community 45 - "einvoicing/router.py"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 47 - "Tenant"
Cohesion: 0.05
Nodes (54): Plan, detect_language(), get_authorized_navigation_catalog(), resolve_navigation_suggestions(), call_llm(), is_provider_configured(), detect_language_with_history(), sanitize_ai_output() (+46 more)

### Community 48 - "Account"
Cohesion: 0.05
Nodes (62): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_fastag_ledger_schema(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+54 more)

### Community 49 - "AsyncSession"
Cohesion: 0.10
Nodes (25): check_series(), create_series_master(), create_staff_recipient(), create_user(), get_activity_filters(), get_activity_stats(), get_manual_series_ranges(), import_default_series_template() (+17 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "build_system_prompt"
Cohesion: 0.15
Nodes (10): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), build_page_help_response(), get_greeting_response(), get_page_awareness_response(), test_prompt_injection_neutralization() (+2 more)

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.18
Nodes (6): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 55 - "Any"
Cohesion: 0.06
Nodes (6): BaseDraftBackend, compute_canonical_hash(), InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 56 - "toast-provider.tsx"
Cohesion: 0.22
Nodes (10): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+2 more)

### Community 57 - "statements/service.py"
Cohesion: 0.16
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (22): sanitize_ft_base_url(), test_wheelseye(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+14 more)

### Community 59 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (60): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+52 more)

### Community 60 - "einvoicing/service.py"
Cohesion: 0.33
Nodes (8): get_gsp_provider(), cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn(), get_irn_list(), get_taxpayer_details(), EInvoiceRecord, EInvoiceStatus

### Community 61 - "session"
Cohesion: 0.05
Nodes (37): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+29 more)

### Community 62 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3, react@^18.3.1 (+9 more)

### Community 63 - "signup/page.tsx"
Cohesion: 0.18
Nodes (15): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+7 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.10
Nodes (21): ContraVoucherCreate, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), get_lr_by_id(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal() (+13 more)

### Community 68 - "TripAdvanceResponse"
Cohesion: 0.29
Nodes (10): TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripAdvanceSettle, get_trip_advance(), list_trip_advances(), serialize_trip_advance() (+2 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "pydantic"
Cohesion: 0.43
Nodes (4): CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 73 - "react"
Cohesion: 0.03
Nodes (164): ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, EInvoiceRecord (+156 more)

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

### Community 80 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (79): get_all_jobs(), get_all_lrs(), update_lr(), backfill_historical_company_isolation(), ensure_company_isolation_schema(), ensure_office_settings_and_coa(), run_migration(), AdminSetting (+71 more)

### Community 83 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (32): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, _dynamic_navigation_chunks() (+24 more)

### Community 84 - "get_gps_history"
Cohesion: 0.50
Nodes (3): GPSHistorySummary, GPSTimelineItem, get_gps_history()

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.03
Nodes (63): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_location_name() (+55 more)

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

### Community 95 - "create_purchase_bill"
Cohesion: 0.08
Nodes (31): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), e2e_session() (+23 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 182 - "AsyncSession"
Cohesion: 0.15
Nodes (26): create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+18 more)

### Community 200 - "email_service.py"
Cohesion: 0.19
Nodes (4): send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.19
Nodes (21): AppException, _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+13 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.09
Nodes (40): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+32 more)

### Community 211 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 212 - "auth/router.py"
Cohesion: 0.10
Nodes (29): build_user_navigation(), get_me(), get_user_navigation(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary (+21 more)

### Community 231 - "reports/router.py"
Cohesion: 0.09
Nodes (36): get_current_company_admin(), get_current_office(), get_effective_role(), _matches_permission(), require_permission(), _check_permission(), ForbiddenException, require_accounts_permission() (+28 more)

### Community 243 - "update_email_settings"
Cohesion: 0.18
Nodes (6): get_email_settings(), update_email_settings(), update_series_master(), EmailSettingUpdate, get_email_setting(), update_email_setting()

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1825 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **112 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `fleet/router.py` to `Tenant`, `test_ai_real_postgres_redis.py`, `AsyncSession`, `transport/service.py`, `Branch`, `profile/service.py`, `log_activity`, `general/router.py`, `bank_statement_service.py`, `ensure_record_office_access`, `home/service.py`, `chat_with_copilot`, `Voucher`, `settings/router.py`, `ai/router.py`, `SeriesMaster`, `settings/service.py`, `control/service.py`, `typing`, `einvoicing/router.py`, `Tenant`, `Account`, `AsyncSession`, `AsyncSession`, `accounts/schemas.py`, `session`, `test_transport_invoice_voucher_e2e.py`, `transport_reports/service.py`, `tenant_db/models.py`, `test_ai_perfect_tms_enhancements.py`, `auth/router.py`, `test_ai_phase3_lr_creation.py`, `create_purchase_bill`, `reports/router.py`, `update_email_settings`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 499 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 499 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Badge` be split into smaller, more focused modules?**
  _Cohesion score 0.03836317135549872 - nodes in this community are weakly interconnected._
- **Why does `User` connect `AsyncSession` to `Tenant`, `test_ai_real_postgres_redis.py`, `fleet/router.py`, `Branch`, `profile/service.py`, `log_activity`, `general/router.py`, `bank_statement_service.py`, `ensure_record_office_access`, `home/service.py`, `chat_with_copilot`, `Voucher`, `settings/router.py`, `ai/router.py`, `profile/schemas.py`, `settings/service.py`, `control/service.py`, `typing`, `einvoicing/router.py`, `Tenant`, `Account`, `AsyncSession`, `AsyncSession`, `test_gps_tracking.py`, `accounts/schemas.py`, `session`, `transport_reports/service.py`, `tenant_db/models.py`, `test_ai_perfect_tms_enhancements.py`, `auth/router.py`, `test_ai_phase3_lr_creation.py`, `reports/router.py`, `update_email_settings`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 452 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `get_current_office()`) actually correct?**
  _`Branch` has 452 INFERRED edges - model-reasoned connections that need verification._
- **Should `Tenant` be split into smaller, more focused modules?**
  _Cohesion score 0.04812593703148426 - nodes in this community are weakly interconnected._
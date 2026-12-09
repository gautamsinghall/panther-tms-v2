# Graph Report - panther-tms-v2  (2026-12-09)

## Corpus Check
- 473 files · ~813,091 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5449 nodes · 22744 edges · 209 communities (99 shown, 110 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 1651 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `062618da`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Badge
- session.py
- control/service.py
- ai/router.py
- trip_service.py
- AsyncSession
- Button
- fleet/router.py
- settings/router.py
- payment-voucher/page.tsx
- signup/page.tsx
- transport/service.py
- resolve_office_scope
- pytest
- profile/service.py
- asyncio
- PantherKnowledgeEngine
- FreightTigerClient
- TestFASTagTracking
- auth/router.py
- settings/service.py
- bank_statement_service.py
- utils.ts
- PageHeader
- general/schemas.py
- formatCurrency
- general/service.py
- normal-purchase/page.tsx
- fleet/schemas.py
- home/service.py
- ChatMessage
- test_transport_invoice_voucher_e2e.py
- ensure_record_office_access
- trip-advance/page.tsx
- fleet/service.py
- Branch
- hire-challan/page.tsx
- accounts/service.py
- profile/schemas.py
- accounts/schemas.py
- general-purchase/page.tsx
- test_gps_tracking.py
- reports/service.py
- classify_intent_and_entities
- test_ai_real_postgres_redis.py
- chat_with_copilot
- tenant_db/models.py
- settings/router.py
- package.json
- Client Component Flow
- lr-register/page.tsx
- _propagate_child_issuing_office_id
- test_sim_tracking_wallet.py
- toast-provider.tsx
- statements/service.py
- dependencies.py
- asyncio
- create_role
- session
- dependencies
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- get_consignee
- Client Component Flow (2)
- list_vendors
- Client Component Flow (3)
- GroupCompany
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- update_existing_user
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- test_ai_perfect_tms_enhancements.py
- field_validator
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- pytest
- Docker Compose.Yml Component Flow (8)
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
- Any
- AsyncSession
- email_service.py
- fastag_expense_service.py
- transport_reports/service.py
- main.py
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 650 edges
2. `Branch` - 308 edges
3. `Tenant` - 261 edges
4. `apiClient()` - 219 edges
5. `PageHeader()` - 207 edges
6. `react` - 190 edges
7. `resolve_office_scope()` - 187 edges
8. `Button` - 175 edges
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
- `create_receipt_voucher()` --calls--> `get_account_by_id()`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/misc/service.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (209 total, 110 thin omitted)

### Community 0 - "Badge"
Cohesion: 0.03
Nodes (60): Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption (+52 more)

### Community 1 - "session.py"
Cohesion: 0.11
Nodes (14): TenantInactiveException, TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code() (+6 more)

### Community 2 - "control/service.py"
Cohesion: 0.11
Nodes (33): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+25 more)

### Community 3 - "ai/router.py"
Cohesion: 0.04
Nodes (53): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), build_job_preview_card() (+45 more)

### Community 4 - "trip_service.py"
Cohesion: 0.12
Nodes (40): LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripExpenseResponse, Config, _allocate_trip_number(), _apply_advance_settlements(), _build_and_validate_advance_lines() (+32 more)

### Community 5 - "AsyncSession"
Cohesion: 0.03
Nodes (147): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response(), _build_shipment_status_email_html() (+139 more)

### Community 6 - "Button"
Cohesion: 0.04
Nodes (76): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+68 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.09
Nodes (50): create_document(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document(), delete_fastag_expense() (+42 more)

### Community 8 - "settings/router.py"
Cohesion: 0.14
Nodes (28): get_permissions_schema(), check_series(), create_series_category(), create_series_master(), create_staff_recipient(), delete_role(), delete_series_category(), delete_series_master() (+20 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 10 - "signup/page.tsx"
Cohesion: 0.18
Nodes (14): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+6 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (92): ArrivalReportCreate, CompanyVehicleUpdate, LoadingSlipCreate, add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total(), check_and_deduct_fastag_credit() (+84 more)

### Community 12 - "resolve_office_scope"
Cohesion: 0.04
Nodes (79): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+71 more)

### Community 13 - "pytest"
Cohesion: 0.02
Nodes (60): clean_party_name(), extract_booking_entities_via_llm(), is_grounded_in_text(), is_valid_indian_vehicle(), is_valid_location_name(), is_valid_party_name(), parse_lr_entities_from_text(), resolve_or_create_consignee() (+52 more)

### Community 14 - "profile/service.py"
Cohesion: 0.13
Nodes (36): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), get_branches() (+28 more)

### Community 15 - "asyncio"
Cohesion: 0.09
Nodes (21): close_all_connections(), get_control_db(), get_tenant_engine(), get_tenant_session_maker(), get_all_tenant_db_names(), rollback_migration(), run_migration(), run_migration() (+13 more)

### Community 16 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 18 - "TestFASTagTracking"
Cohesion: 0.08
Nodes (11): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagWalletTransactionItem, FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse (+3 more)

### Community 19 - "auth/router.py"
Cohesion: 0.10
Nodes (29): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+21 more)

### Community 20 - "settings/service.py"
Cohesion: 0.09
Nodes (27): SeriesMasterCreate, StaffRecipientCreate, StaffRecipientUpdate, ensure_series_table_schema(), create_series_master(), create_staff_recipient(), delete_series_category(), delete_series_master() (+19 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (32): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+24 more)

### Community 22 - "utils.ts"
Cohesion: 0.04
Nodes (95): BranchItem, IssuingOfficesPage(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ProfileBranchRedirect() (+87 more)

### Community 23 - "PageHeader"
Cohesion: 0.05
Nodes (104): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, CreditDebitNotesPage() (+96 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (40): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate (+32 more)

### Community 25 - "formatCurrency"
Cohesion: 0.03
Nodes (157): loadPurchaseRegister(), SeriesCategoryItem, SeriesMasterItem, SeriesMasterPage(), STANDARD_VOUCHERS, FastagTrackingPage(), FastagTripSummary, LRSummary (+149 more)

### Community 26 - "general/service.py"
Cohesion: 0.10
Nodes (49): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), delete_billing_client() (+41 more)

### Community 27 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (30): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+22 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (47): FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput, FastagExpenseUpdate, RepairServiceBase, RepairServiceCreate, RepairServiceUpdate, TripAdvanceBase (+39 more)

### Community 29 - "home/service.py"
Cohesion: 0.09
Nodes (43): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+35 more)

### Community 30 - "ChatMessage"
Cohesion: 0.06
Nodes (43): handle_record_prefill_intent(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved() (+35 more)

### Community 31 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.20
Nodes (12): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), get_lr_by_id(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm() (+4 more)

### Community 32 - "ensure_record_office_access"
Cohesion: 0.13
Nodes (40): ensure_record_office_access(), resolve_write_office_id(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group() (+32 more)

### Community 33 - "trip-advance/page.tsx"
Cohesion: 0.09
Nodes (28): DrCrRow, INSTRUMENT_OPTIONS, PAYMENT_TYPE_OPTIONS, TRANSACTION_TYPE_OPTIONS, FastagExpenseViewModal(), FastagExpenseViewModalProps, TripAdvanceViewModalProps, TripExpenseViewModalProps (+20 more)

### Community 34 - "fleet/service.py"
Cohesion: 0.10
Nodes (23): create_document(), create_service(), create_tyre(), delete_document(), delete_tyre(), _generate_advance_number(), _generate_expense_number(), _generate_job_card_number() (+15 more)

### Community 36 - "Branch"
Cohesion: 0.04
Nodes (86): Plan, Tenant, handle_conversational_lr_booking(), is_cancel_intent(), is_instructional_inquiry(), is_lr_booking_intent(), confirm_lr_draft(), get_ai_tenant_db() (+78 more)

### Community 37 - "hire-challan/page.tsx"
Cohesion: 0.07
Nodes (27): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+19 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.03
Nodes (117): CompanyBankAccountResponse, ContraVoucherCreate, CreditDebitNoteCreate, JournalEntryLineCreate, JournalVoucherCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate (+109 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.13
Nodes (32): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest (+24 more)

### Community 40 - "accounts/schemas.py"
Cohesion: 0.05
Nodes (75): _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary() (+67 more)

### Community 41 - "general-purchase/page.tsx"
Cohesion: 0.03
Nodes (71): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+63 more)

### Community 42 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (18): WheelsEyeTestRequest, WheelsEyeTestResponse, test_wheelseye_connection(), GPSConfigResponse, GPSFleetCounts, GPSTripInfo, GPSVehicleItem, extract_location_text() (+10 more)

### Community 43 - "reports/service.py"
Cohesion: 0.08
Nodes (54): download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+46 more)

### Community 44 - "classify_intent_and_entities"
Cohesion: 0.10
Nodes (14): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_job_guide_response() (+6 more)

### Community 45 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (66): Entitlement, PlatformAdmin, WebhookEvent, QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val() (+58 more)

### Community 47 - "chat_with_copilot"
Cohesion: 0.04
Nodes (69): get_user_assigned_office_ids(), clean_vehicle_number(), build_add_vehicle_driver_response(), build_how_to_lr_response(), chat_with_copilot(), _check_restricted_module_before_rag(), clear_chat_session(), discard_active_lr_draft() (+61 more)

### Community 48 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (87): create_manual_fastag_ledger(), ensure_fastag_ledger_hierarchy(), ensure_fastag_ledger_schema(), list_duties_and_taxes_ledgers(), list_vehicle_fastag_ledgers(), _serialize_fastag_ledger_item(), update_manual_fastag_ledger(), verify_and_heal_chart_of_accounts() (+79 more)

### Community 49 - "settings/router.py"
Cohesion: 0.10
Nodes (29): EmployeeImprestActivationRequest, create_user(), map_user_to_list_item(), update_admin_settings(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption (+21 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "lr-register/page.tsx"
Cohesion: 0.23
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+2 more)

### Community 55 - "test_sim_tracking_wallet.py"
Cohesion: 0.11
Nodes (8): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, SimWalletResponse, get_api_center_setting(), update_api_center_setting(), check_sim_wallet_balance(), TestSIMTrackingWallet

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.14
Nodes (23): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+15 more)

### Community 58 - "dependencies.py"
Cohesion: 0.09
Nodes (34): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission() (+26 more)

### Community 59 - "asyncio"
Cohesion: 0.24
Nodes (11): test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution(), test_office_specific_numbering_series() (+3 more)

### Community 60 - "create_role"
Cohesion: 0.27
Nodes (11): create_role(), list_roles(), update_role(), PermissionItem, RoleBase, RoleCreate, RoleResponse, RoleUpdate (+3 more)

### Community 61 - "session"
Cohesion: 0.04
Nodes (48): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+40 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (72): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+64 more)

### Community 68 - "get_consignee"
Cohesion: 0.27
Nodes (8): ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync(), test_consigner_location_sync()

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "list_vendors"
Cohesion: 0.31
Nodes (8): create_vendor(), delete_vendor(), _ensure_vendor_columns(), get_vendor(), list_vendors(), update_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "GroupCompany"
Cohesion: 0.32
Nodes (5): _assign_billing_clients(), create_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 73 - "react"
Cohesion: 0.04
Nodes (141): BillingClientItem, LedgerEntry, VoucherRecord, EInvoiceRecord, TaxpayerDetails, EmployeeRecord, defaultInitialValues, EmployeeRecord (+133 more)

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

### Community 80 - "update_existing_user"
Cohesion: 0.21
Nodes (10): update_email_settings(), update_series_category(), update_series_master(), update_user(), SeriesCategoryUpdate, SeriesMasterUpdate, UserUpdate, update_existing_user() (+2 more)

### Community 83 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (32): build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), extract_claim_tokens() (+24 more)

### Community 84 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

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
Cohesion: 0.12
Nodes (21): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), test_get_eligible_invoices_for_note(), e2e_session(), test_exempt_general_invoice() (+13 more)

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.13
Nodes (11): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler() (+3 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.09
Nodes (15): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+7 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 181 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 182 - "AsyncSession"
Cohesion: 0.11
Nodes (39): resolve_office_scope(), change_user_password(), create_new_branch(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+31 more)

### Community 200 - "email_service.py"
Cohesion: 0.15
Nodes (7): test_email_gateway(), EmailTestRequest, EmailTestResponse, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (22): AppException, _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag() (+14 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.12
Nodes (22): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+14 more)

### Community 211 - "main.py"
Cohesion: 0.11
Nodes (8): CacheControlMiddleware, health_check(), preflight_handler(), root(), test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 231 - "User"
Cohesion: 0.09
Nodes (66): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+58 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1858 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **110 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `control/service.py`, `ai/router.py`, `AsyncSession`, `fleet/router.py`, `settings/router.py`, `resolve_office_scope`, `pytest`, `profile/service.py`, `auth/router.py`, `settings/service.py`, `bank_statement_service.py`, `home/service.py`, `ChatMessage`, `ensure_record_office_access`, `Branch`, `accounts/service.py`, `profile/schemas.py`, `accounts/schemas.py`, `reports/service.py`, `test_ai_real_postgres_redis.py`, `chat_with_copilot`, `tenant_db/models.py`, `settings/router.py`, `AsyncSession`, `dependencies.py`, `asyncio`, `create_role`, `session`, `email_service.py`, `update_existing_user`, `test_ai_perfect_tms_enhancements.py`, `einvoicing/service.py`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 227 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 227 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Badge` be split into smaller, more focused modules?**
  _Cohesion score 0.031918096958747366 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `control/service.py`, `ai/router.py`, `AsyncSession`, `fleet/router.py`, `settings/router.py`, `transport/service.py`, `resolve_office_scope`, `pytest`, `profile/service.py`, `auth/router.py`, `settings/service.py`, `bank_statement_service.py`, `home/service.py`, `ChatMessage`, `test_transport_invoice_voucher_e2e.py`, `ensure_record_office_access`, `accounts/service.py`, `profile/schemas.py`, `accounts/schemas.py`, `reports/service.py`, `test_ai_real_postgres_redis.py`, `chat_with_copilot`, `tenant_db/models.py`, `AsyncSession`, `dependencies.py`, `asyncio`, `session`, `test_ai_perfect_tms_enhancements.py`, `pytest`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 210 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 210 INFERRED edges - model-reasoned connections that need verification._
- **Should `session.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11088709677419355 - nodes in this community are weakly interconnected._
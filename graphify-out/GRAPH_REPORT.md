# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 469 files · ~840,283 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5607 nodes · 24061 edges · 222 communities (108 shown, 114 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2068 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ba759062`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- pytest
- lr_draft_service.py
- Branch
- reports/service.py
- trip_service.py
- AsyncSession
- tools.py
- fleet/router.py
- cn
- LR
- session.py
- transport/service.py
- accounts/router.py
- resolve_office_scope
- get_company_setting
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/schemas.py
- auth/router.py
- test_ai_perfect_tms_enhancements.py
- Vendor
- apiClient
- hire-challan/page.tsx
- general/schemas.py
- daybook/page.tsx
- general/service.py
- accounts/schemas.py
- fleet/schemas.py
- home/service.py
- dependencies.py
- control/service.py
- email_service.py
- AsyncSession
- Tenant
- typing
- series_service.py
- accounts/service.py
- profile/schemas.py
- payment-voucher/page.tsx
- apiClient
- ForbiddenException
- TestFASTagTracking
- test_transport_invoice_voucher_e2e.py
- fastag-ledger/page.tsx
- test_issuing_office_system.py
- master-ledger/page.tsx
- PantherKnowledgeEngine
- settings/router.py
- package.json
- GSPProviderInterface
- FreightTigerClient
- TestSIMTrackingWallet
- einvoicing/router.py
- ai/router.py
- resolve_freight_tiger_token
- test_ai_real_postgres_redis.py
- fleet/service.py
- settings/roles/page.tsx
- lr-status-drawer.tsx
- journal-voucher/page.tsx
- transport-invoice/page.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_live_api.py
- settings/service.py
- Client Component Flow (2)
- Client Component Flow (3)
- auth.ts
- Button
- list_vendors
- Account
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- test_profile_and_notifications_resilience.py
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- CacheControlMiddleware
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- errors.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- FastAPI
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
- Panther Logo.Jpg Component Flow
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- Any
- theme-context.tsx
- trial-balance/page.tsx
- session
- toast-provider.tsx
- resolve_office_scope
- scripts
- tailwindcss
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- get_voucher_by_id
- get_consignee
- test_gps_tracking.py
- list_unassigned_billing_clients
- test_purchase_register_voucher_e2e.py
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 677 edges
2. `Branch` - 322 edges
3. `Tenant` - 250 edges
4. `apiClient()` - 234 edges
5. `PageHeader()` - 219 edges
6. `resolve_office_scope()` - 203 edges
7. `react` - 198 edges
8. `Button` - 187 edges
9. `AppException` - 172 edges
10. `lucide-react` - 168 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `compute_canonical_hash()` --uses--> `JobCreate`  [INFERRED]
  backend/app/modules/ai/draft_store.py → backend/app/modules/transport/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (222 total, 114 thin omitted)

### Community 0 - "pytest"
Cohesion: 0.04
Nodes (54): handle_conversational_lr_booking(), confirm_lr_draft(), ConfirmLRDraftRequest, JobCreate, JobUpdate, LRCreate, create_job(), create_lr() (+46 more)

### Community 1 - "lr_draft_service.py"
Cohesion: 0.04
Nodes (39): resolve_or_create_job_location(), clean_party_name(), extract_booking_entities_via_llm(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle(), is_valid_location_name() (+31 more)

### Community 2 - "Branch"
Cohesion: 0.04
Nodes (69): verify_and_heal_chart_of_accounts(), seed_indian_accounting_chart_of_accounts(), get_all_hire_challans(), Account, AdminSetting, BillingClient, ChargeHead, CompanySetting (+61 more)

### Community 3 - "reports/service.py"
Cohesion: 0.07
Nodes (48): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+40 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (57): AppException, DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config (+49 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (108): list_staff_recipients(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response() (+100 more)

### Community 6 - "tools.py"
Cohesion: 0.05
Nodes (53): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), clear_chat_session(), discard_active_lr_draft(), get_active_lr_draft(), get_job_guide_response(), stream_chat_with_copilot(), upload_and_extract_document() (+45 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.11
Nodes (54): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+46 more)

### Community 8 - "cn"
Cohesion: 0.04
Nodes (76): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+68 more)

### Community 9 - "LR"
Cohesion: 0.06
Nodes (36): _deserialize_auth_user(), _deser_role(), PlatformAdmin, search_lrs(), CompanyVehicle, Consignee, Consigner, Location (+28 more)

### Community 10 - "session.py"
Cohesion: 0.10
Nodes (14): TenantInactiveException, TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache() (+6 more)

### Community 11 - "transport/service.py"
Cohesion: 0.03
Nodes (101): ArrivalReportCreate, LoadingSlipCreate, VehicleOwnerCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total() (+93 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (86): check_entitlement_limit(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+78 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.13
Nodes (32): change_user_password(), create_new_branch(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+24 more)

### Community 14 - "get_company_setting"
Cohesion: 0.14
Nodes (32): get_gst_pan_client(), seed_tally_chart_of_accounts_for_office(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch() (+24 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.07
Nodes (47): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+39 more)

### Community 16 - "GstPanClient"
Cohesion: 0.18
Nodes (5): get_adaequare_client(), GstPanClient, test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/schemas.py"
Cohesion: 0.07
Nodes (50): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse, DriverUpdate (+42 more)

### Community 19 - "auth/router.py"
Cohesion: 0.10
Nodes (29): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+21 more)

### Community 20 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.05
Nodes (26): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+18 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (31): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+23 more)

### Community 22 - "apiClient"
Cohesion: 0.05
Nodes (134): CompanyBankAccountsPage(), ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, CreditDebitNotesPage() (+126 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (37): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsignerUpdate, GroupCompanyCreate, GroupCompanyLedgerResponse (+29 more)

### Community 25 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 26 - "general/service.py"
Cohesion: 0.09
Nodes (51): _assign_billing_clients(), create_billing_client(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+43 more)

### Community 27 - "accounts/schemas.py"
Cohesion: 0.09
Nodes (43): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BulkConfirmRequest, CategoryOverviewStat (+35 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (49): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate (+41 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "dependencies.py"
Cohesion: 0.12
Nodes (23): get_current_company_admin(), get_current_office(), get_current_user(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get() (+15 more)

### Community 32 - "control/service.py"
Cohesion: 0.07
Nodes (42): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+34 more)

### Community 34 - "AsyncSession"
Cohesion: 0.13
Nodes (32): delete_branch_record(), check_series(), create_series_category(), create_series_master(), create_staff_recipient(), delete_role(), delete_series_category(), delete_series_master() (+24 more)

### Community 35 - "Tenant"
Cohesion: 0.05
Nodes (68): Entitlement, Plan, Tenant, clean_vehicle_number(), get_authorized_navigation_catalog(), classify_operational_intent(), execute_hire_challan_tool(), execute_lr_tool() (+60 more)

### Community 36 - "typing"
Cohesion: 0.09
Nodes (11): CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, json_serial(), WorkerSettings, test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane() (+3 more)

### Community 37 - "series_service.py"
Cohesion: 0.13
Nodes (21): SeriesMasterUpdate, allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc() (+13 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.04
Nodes (84): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment() (+76 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.09
Nodes (30): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest, CompanySettingResponse (+22 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.11
Nodes (16): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+8 more)

### Community 41 - "apiClient"
Cohesion: 0.02
Nodes (152): OutstandingCreditorsPage(), FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage (+144 more)

### Community 42 - "ForbiddenException"
Cohesion: 0.31
Nodes (13): get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), ForbiddenException, require_accounts_permission(), _check() (+5 more)

### Community 43 - "TestFASTagTracking"
Cohesion: 0.10
Nodes (10): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+2 more)

### Community 44 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.21
Nodes (12): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), LRStatus, e2e_session(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm() (+4 more)

### Community 45 - "fastag-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, AccountGroup() (+7 more)

### Community 46 - "test_issuing_office_system.py"
Cohesion: 0.23
Nodes (15): _expand_voucher_type_filter(), get_vouchers(), UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence() (+7 more)

### Community 47 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.10
Nodes (42): get_permissions_schema(), create_role(), create_user(), list_roles(), map_user_to_list_item(), update_role(), ActivityFiltersResponse, ActivityOfficeOption (+34 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.11
Nodes (7): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, TestSimOperatorAndRealData, TestSIMTrackingFreightTiger

### Community 53 - "TestSIMTrackingWallet"
Cohesion: 0.15
Nodes (4): SimWalletResponse, SimWalletTransactionItem, get_sim_wallet_info(), TestSIMTrackingWallet

### Community 54 - "einvoicing/router.py"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 55 - "ai/router.py"
Cohesion: 0.03
Nodes (68): is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), build_system_prompt(), format_page_registry_entry(), get_page_registry_entry() (+60 more)

### Community 56 - "resolve_freight_tiger_token"
Cohesion: 0.22
Nodes (10): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+2 more)

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.02
Nodes (60): QuotaExceededException, AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent() (+52 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.08
Nodes (34): fy_date_bounds(), normalize_financial_year(), RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate (+26 more)

### Community 59 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 60 - "lr-status-drawer.tsx"
Cohesion: 0.25
Nodes (6): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 61 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 62 - "transport-invoice/page.tsx"
Cohesion: 0.20
Nodes (8): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord

### Community 63 - "ChatMessage"
Cohesion: 0.06
Nodes (48): chat_with_copilot(), get_blocked_delete_message(), get_lr_guide_response(), handle_record_prefill_intent(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling() (+40 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (108): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+100 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.10
Nodes (23): create_series_category(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), _format_recipient_response(), get_activity_filters_service(), get_activity_logs() (+15 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.17
Nodes (7): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient, RCTestRequest, RCTestResponse, test_rc_connection()

### Community 72 - "auth.ts"
Cohesion: 0.02
Nodes (154): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES (+146 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (88): MasterLedgerPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage() (+80 more)

### Community 74 - "list_vendors"
Cohesion: 0.29
Nodes (6): create_vendor(), delete_vendor(), list_vendors(), update_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 75 - "Account"
Cohesion: 0.09
Nodes (55): derive_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_fy_opening_snapshot(), get_opening_balance_details() (+47 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.14
Nodes (17): SeriesMasterCreate, create_series_master(), delete_series_master(), build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), test_activity_logging_records_exact_details() (+9 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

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

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.12
Nodes (12): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+4 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "FastAPI"
Cohesion: 0.30
Nodes (8): get_gsp_provider(), cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn(), get_irn_list(), get_taxpayer_details(), EInvoiceRecord, EInvoiceStatus

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "react"
Cohesion: 0.03
Nodes (173): Branch, CompanyBankAccount, INDIAN_BANKS, BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory (+165 more)

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 194 - "session"
Cohesion: 0.07
Nodes (28): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header() (+20 more)

### Community 196 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 198 - "resolve_office_scope"
Cohesion: 0.15
Nodes (32): resolve_office_scope(), cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook() (+24 more)

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.20
Nodes (19): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+11 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 216 - "get_voucher_by_id"
Cohesion: 0.13
Nodes (21): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), get_billing_clients_with_due_bills(), test_exempt_general_invoice(), test_general_invoice_reporting_and_gst_statements() (+13 more)

### Community 221 - "get_consignee"
Cohesion: 0.19
Nodes (13): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate, ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee() (+5 more)

### Community 222 - "test_gps_tracking.py"
Cohesion: 0.17
Nodes (12): GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_gps_fleet() (+4 more)

### Community 228 - "test_purchase_register_voucher_e2e.py"
Cohesion: 0.08
Nodes (33): CreditDebitNoteCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_credit_debit_note() (+25 more)

### Community 231 - "User"
Cohesion: 0.11
Nodes (62): ensure_record_office_access(), resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+54 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1879 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **114 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `pytest`, `lr_draft_service.py`, `Branch`, `AsyncSession`, `tools.py`, `fleet/router.py`, `LR`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `dependencies.py`, `control/service.py`, `Tenant`, `accounts/service.py`, `ForbiddenException`, `test_issuing_office_system.py`, `settings/router.py`, `einvoicing/router.py`, `ai/router.py`, `test_ai_real_postgres_redis.py`, `ChatMessage`, `misc/service.py`, `session`, `settings/service.py`, `resolve_office_scope`, `Account`, `transport_reports/service.py`, `query_activity_logs`, `test_purchase_register_voucher_e2e.py`, `User`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Are the 225 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 225 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.04487072560467056 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `tools.py` to `pytest`, `lr_draft_service.py`, `Branch`, `reports/service.py`, `AsyncSession`, `fleet/router.py`, `LR`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `accounts/schemas.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `dependencies.py`, `control/service.py`, `Tenant`, `series_service.py`, `accounts/service.py`, `profile/schemas.py`, `ForbiddenException`, `test_transport_invoice_voucher_e2e.py`, `test_issuing_office_system.py`, `settings/router.py`, `einvoicing/router.py`, `ai/router.py`, `test_ai_real_postgres_redis.py`, `ChatMessage`, `misc/service.py`, `session`, `settings/service.py`, `resolve_office_scope`, `transport_reports/service.py`, `query_activity_logs`, `test_profile_and_notifications_resilience.py`, `get_voucher_by_id`, `get_consignee`, `test_purchase_register_voucher_e2e.py`, `User`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Are the 222 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 222 INFERRED edges - model-reasoned connections that need verification._
- **Should `lr_draft_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04061624649859944 - nodes in this community are weakly interconnected._
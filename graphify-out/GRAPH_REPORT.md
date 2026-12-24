# Graph Report - panther-tms-v2  (2026-12-24)

## Corpus Check
- 474 files · ~852,008 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5615 nodes · 24897 edges · 206 communities (117 shown, 89 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 3767 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `352831be`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- transport/models.py
- AsyncSession
- tenant_db/models.py
- reports/service.py
- trip_service.py
- general/service.py
- Tenant
- fleet/router.py
- TestFASTagTracking
- Location
- bank_statement_service.py
- transport/service.py
- accounts/router.py
- resolve_office_scope
- get_company_setting
- test_clean_hq_provisioning_and_no_null_rows
- GstPanClient
- field_validator
- transport/schemas.py
- auth/router.py
- rag.py
- Branch
- apiClient
- hire-challan/page.tsx
- general/schemas.py
- SeriesMaster
- get
- Account
- fleet/schemas.py
- home/service.py
- create_purchase_bill
- transport-invoice/page.tsx
- control/service.py
- email_service.py
- ArrivalReport
- classify_operational_intent
- main.py
- re
- accounts/service.py
- profile/schemas.py
- payment-voucher/page.tsx
- transport-invoice/page.tsx
- knowledge.py
- master-ledger/page.tsx
- settings/roles/page.tsx
- formatCurrency
- journal-voucher/page.tsx
- Button
- typing
- settings/router.py
- package.json
- settings/service.py
- FreightTigerClient
- resolve_freight_tiger_token
- errors.py
- test_auth.py
- numberToWords
- Consigner
- fleet/service.py
- User
- Branch
- fastapi
- lr-status-drawer.tsx
- chat_with_copilot
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- seed.py
- clean_vehicle_number
- Client Component Flow (2)
- TransportInvoiceCreate
- Client Component Flow (3)
- auth.ts
- Button
- sanitize_chat_history_for_external_llm
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- AIDraftStore
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- ai/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- normal-purchase/page.tsx
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- BaseDraftBackend
- Docker Compose.Yml Component Flow (7)
- InMemoryDraftBackend
- Docker Compose.Yml Component Flow (8)
- dependencies
- Multi-Tenant Auth & Permissions (9)
- test_tenancy.py
- CompanySetting
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- _guard_ai_security_policy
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
- test_company_bank_accounts_comprehensive_lifecycle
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
- call_llm
- output_guards.py
- Any
- test_ai_job_creation_removal.py
- TaxCategory
- einvoicing/router.py
- register_error_handlers
- update_email_settings
- get_current_tenant
- RedisDraftBackend
- theme-context.tsx
- create_branch
- test_phase5_end_to_end_exit_criteria
- LR
- e2e_session
- toast-provider.tsx
- normalize_val
- scripts
- tailwindcss
- fastag_expense_service.py
- transport_reports/service.py
- CompanySettingUpdate
- test_live_api.py
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `Branch` - 703 edges
2. `User` - 699 edges
3. `Tenant` - 259 edges
4. `apiClient()` - 236 edges
5. `PageHeader()` - 221 edges
6. `resolve_office_scope()` - 204 edges
7. `react` - 200 edges
8. `Button` - 187 edges
9. `AppException` - 183 edges
10. `ensure_record_office_access()` - 169 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `test_packing_job_series_branch_isolation_no_lr_and_vehicle_types()` --uses--> `SeriesMasterCreate`  [INFERRED]
  backend/tests/test_packing_job_workflow.py → backend/app/modules/settings/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (206 total, 89 thin omitted)

### Community 0 - "transport/models.py"
Cohesion: 0.07
Nodes (17): get_tenant_session_maker(), check_and_deduct_sim_credit(), check_sim_wallet_balance(), parse_iso_or_utc(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), update_sim_trip() (+9 more)

### Community 1 - "AsyncSession"
Cohesion: 0.18
Nodes (19): create_series_category(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master(), import_default_series_template(), initialize_standard_series() (+11 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.05
Nodes (46): ensure_fastag_ledger_hierarchy(), parse_hc_entities_from_text(), extract_vehicle_number(), seed_indian_accounting_chart_of_accounts(), HireChallanCreate, create_hire_challan(), get_all_hire_challans(), AdminSetting (+38 more)

### Community 3 - "reports/service.py"
Cohesion: 0.05
Nodes (103): derive_financial_year(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+95 more)

### Community 4 - "trip_service.py"
Cohesion: 0.11
Nodes (52): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+44 more)

### Community 5 - "general/service.py"
Cohesion: 0.06
Nodes (68): ConsigneeCreate, _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+60 more)

### Community 6 - "Tenant"
Cohesion: 0.02
Nodes (134): Plan, PlatformAdmin, Tenant, build_hc_preview_card(), handle_conversational_hc_booking(), build_job_preview_card(), handle_conversational_job_booking(), get_authorized_navigation_catalog() (+126 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.09
Nodes (55): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), _csv_response(), delete_document() (+47 more)

### Community 8 - "TestFASTagTracking"
Cohesion: 0.09
Nodes (11): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagConfigResponse, FastagTrackingMetrics, FastagTrackResponse, FastagTripCreate (+3 more)

### Community 9 - "Location"
Cohesion: 0.06
Nodes (24): parse_job_entities_from_text(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), clean_party_name(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_party_name() (+16 more)

### Community 10 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (32): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+24 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (75): AppException, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), check_and_deduct_fastag_credit(), close_lr_workflow() (+67 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (78): check_entitlement_limit(), resolve_office_scope(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+70 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.07
Nodes (52): get_current_company_admin(), get_current_office(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission(), cached_tenant_call() (+44 more)

### Community 14 - "get_company_setting"
Cohesion: 0.16
Nodes (28): get_gst_pan_client(), get_rc_client(), TaxApiCounterResponse, TaxApiTransactionItem, check_and_deduct_tax_credit(), delete_branch(), get_company_setting(), get_dl_counter_info() (+20 more)

### Community 15 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (15): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate, _calculate_loading_slip_total() (+7 more)

### Community 18 - "transport/schemas.py"
Cohesion: 0.06
Nodes (60): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleCreate, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+52 more)

### Community 19 - "auth/router.py"
Cohesion: 0.17
Nodes (17): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+9 more)

### Community 20 - "rag.py"
Cohesion: 0.07
Nodes (14): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_bilingual_glossary_enrichment(), test_frontend_pages_knowledge_chunks() (+6 more)

### Community 21 - "Branch"
Cohesion: 0.08
Nodes (89): ensure_record_office_access(), resolve_write_office_id(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type() (+81 more)

### Community 22 - "apiClient"
Cohesion: 0.05
Nodes (148): CompanyBankAccountsPage(), ContraVoucherPage(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), AccountsOverviewPage(), PaymentVoucherPage() (+140 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (48): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeResponse, ConsigneeUpdate (+40 more)

### Community 25 - "SeriesMaster"
Cohesion: 0.04
Nodes (60): list_consignees(), list_consigners(), list_locations(), allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status() (+52 more)

### Community 26 - "get"
Cohesion: 0.12
Nodes (12): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_manual_series_ranges(), get_permissions_schema_endpoint(), list_activity_logs(), list_admin_settings() (+4 more)

### Community 27 - "Account"
Cohesion: 0.07
Nodes (39): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail() (+31 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (48): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagEligibleHCResponse, FastagExpenseBase (+40 more)

### Community 29 - "home/service.py"
Cohesion: 0.12
Nodes (31): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+23 more)

### Community 30 - "create_purchase_bill"
Cohesion: 0.11
Nodes (23): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_purchase_credit_note_records_additional_supplier_charge(), test_purchase_debit_note_reverses_itc_and_reduces_vendor_payable() (+15 more)

### Community 31 - "transport-invoice/page.tsx"
Cohesion: 0.10
Nodes (22): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+14 more)

### Community 32 - "control/service.py"
Cohesion: 0.11
Nodes (31): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+23 more)

### Community 33 - "email_service.py"
Cohesion: 0.15
Nodes (6): get_email_settings(), get_email_setting(), send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 34 - "ArrivalReport"
Cohesion: 0.21
Nodes (11): ArrivalReportCreate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report(), ArrivalReport (+3 more)

### Community 35 - "classify_operational_intent"
Cohesion: 0.08
Nodes (19): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), classify_operational_intent(), extract_transport_entities() (+11 more)

### Community 36 - "main.py"
Cohesion: 0.03
Nodes (29): CacheControlMiddleware, health_check(), preflight_handler(), root(), _call_groq(), _call_nvidia(), _call_openai(), sanitize_ai_response() (+21 more)

### Community 37 - "re"
Cohesion: 0.06
Nodes (21): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+13 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.07
Nodes (54): VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_credit_debit_note(), create_payment_against_purchase() (+46 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.11
Nodes (39): change_user_password(), update_user_account(), ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse (+31 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.06
Nodes (27): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+19 more)

### Community 41 - "transport-invoice/page.tsx"
Cohesion: 0.02
Nodes (147): ActivityLog, ActivityStats, FilterOptions, UserActivityLogPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary (+139 more)

### Community 42 - "knowledge.py"
Cohesion: 0.12
Nodes (13): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+5 more)

### Community 43 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 44 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 45 - "formatCurrency"
Cohesion: 0.03
Nodes (50): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend() (+42 more)

### Community 46 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 47 - "Button"
Cohesion: 0.05
Nodes (72): MasterLedgerPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage() (+64 more)

### Community 48 - "typing"
Cohesion: 0.06
Nodes (32): _deserialize_auth_user(), get_current_user(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set() (+24 more)

### Community 49 - "settings/router.py"
Cohesion: 0.13
Nodes (36): create_role(), list_roles(), map_user_to_list_item(), test_email_gateway(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption (+28 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "settings/service.py"
Cohesion: 0.12
Nodes (24): delete_staff_recipient(), update_staff_recipient(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient(), _format_recipient_response(), get_activity_filters_service() (+16 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.10
Nodes (9): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, close_sim_trip(), create_sim_trip(), TestSimOperatorAndRealData (+1 more)

### Community 53 - "resolve_freight_tiger_token"
Cohesion: 0.36
Nodes (5): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, get_api_center_setting(), update_api_center_setting()

### Community 54 - "errors.py"
Cohesion: 0.11
Nodes (10): DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, TenantInactiveException, TenantNotFoundException, ValidationException, get_tenant_by_company_code() (+2 more)

### Community 55 - "test_auth.py"
Cohesion: 0.24
Nodes (11): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), test_demo_admin_auto_reactivation_on_login(), test_jwt_token_payload_and_tenant_isolation(), test_non_demo_user_inactive_raises_error() (+3 more)

### Community 57 - "Consigner"
Cohesion: 0.04
Nodes (59): _deser_role(), Entitlement, AIDraft, normalize_vehicle_number(), validate_and_update_hc_draft(), confirm_job_draft(), ConfirmHireChallanDraftRequest, ConfirmJobDraftRequest (+51 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.07
Nodes (40): fy_date_bounds(), normalize_financial_year(), create_tyre(), update_document(), update_tyre(), RepairServiceCreate, RepairServiceUpdate, TyreCreate (+32 more)

### Community 59 - "User"
Cohesion: 0.09
Nodes (38): discard_active_lr_draft(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+30 more)

### Community 60 - "Branch"
Cohesion: 0.04
Nodes (114): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+106 more)

### Community 61 - "fastapi"
Cohesion: 0.08
Nodes (34): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, create_contra_voucher(), create_journal_voucher(), get_account_by_code(), e2e_session(), test_bank_to_bank_transfer_with_charges() (+26 more)

### Community 62 - "lr-status-drawer.tsx"
Cohesion: 0.27
Nodes (7): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawer(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

### Community 63 - "chat_with_copilot"
Cohesion: 0.09
Nodes (35): chat_with_copilot(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft(), test_driver_advance_balance_lookup(), test_existing_offtopic_refusals_preserved() (+27 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (77): _load_accs(), update_account(), update_charge_head(), update_group_in_primary(), update_primary_group(), update_subgroup(), update_tax_category(), AccountBase (+69 more)

### Community 67 - "seed.py"
Cohesion: 0.24
Nodes (8): seed_plans_and_entitlements(), close_all_connections(), get_tenant_engine(), _pg_connect_args(), lifespan(), normalize_tenant_locations_background(), seed_demo(), test_tenant_engine_isolation()

### Community 68 - "clean_vehicle_number"
Cohesion: 0.13
Nodes (12): clean_vehicle_number(), GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db() (+4 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "TransportInvoiceCreate"
Cohesion: 0.23
Nodes (10): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_unbilled_and_invoice_register_reports() (+2 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.16
Nodes (8): flatten_rc_payload(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope(), test_verify_rc_respects_explicit_failure_and_electric_norms()

### Community 72 - "auth.ts"
Cohesion: 0.03
Nodes (91): LoginPage(), PlanOption, PLANS, SignupPage(), DashboardLayout(), WorkspaceCanvas(), AICardTargetInput, AIPrintTarget (+83 more)

### Community 73 - "Button"
Cohesion: 0.04
Nodes (82): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, GPSConfig, GPSTrackingPage(), TimelineItem (+74 more)

### Community 75 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.12
Nodes (8): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.12
Nodes (18): create_series_master(), SeriesMasterCreate, create_series_master(), delete_series_master(), build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs() (+10 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 83 - "ai/router.py"
Cohesion: 0.06
Nodes (33): is_cancel_intent(), is_valid_indian_vehicle(), build_add_vehicle_driver_response(), build_how_to_lr_response(), _build_job_idempotent_response(), classify_copilot_message_intent(), detect_delete_record_request(), get_ai_status() (+25 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (52): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+44 more)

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

### Community 99 - "test_tenancy.py"
Cohesion: 0.25
Nodes (6): generate_tenant_id(), get_tenant_id_from_request(), sanitize_company_code(), test_generate_tenant_id(), test_get_tenant_id_from_headers(), test_sanitize_company_code()

### Community 100 - "CompanySetting"
Cohesion: 0.16
Nodes (6): seed_tally_chart_of_accounts_for_office(), _ensure_office_settings_and_coa(), get_email_setting(), update_email_setting(), CompanySetting, EmailSetting

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "_guard_ai_security_policy"
Cohesion: 0.19
Nodes (6): get_user_assigned_office_ids(), _check_restricted_module_before_rag(), _filter_history_for_office(), get_ai_tenant_db(), _guard_ai_security_policy(), log_blocked_rbac_attempt()

### Community 104 - "einvoicing/service.py"
Cohesion: 0.09
Nodes (16): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest (+8 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "test_company_bank_accounts_comprehensive_lifecycle"
Cohesion: 0.30
Nodes (10): CompanyBankAccountCreate, CompanyBankAccountResponse, create_company_bank_account(), get_company_bank_account(), lookup_ifsc(), set_default_bank_account(), toggle_bank_account_status(), update_company_bank_account() (+2 more)

### Community 143 - "react"
Cohesion: 0.03
Nodes (150): Branch, CompanyBankAccount, INDIAN_BANKS, ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, CompanyVehicleOption (+142 more)

### Community 181 - "call_llm"
Cohesion: 0.18
Nodes (6): extract_booking_entities_via_llm(), is_grounded_in_text(), call_llm(), is_provider_configured(), _is_valid_key(), test_missing_provider_configuration()

### Community 182 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 184 - "test_ai_job_creation_removal.py"
Cohesion: 0.24
Nodes (7): get_job_guide_response(), getHowTo(), test_get_job_guide_response(), test_is_user_permitted_with_detached_or_mock_objects(), test_job_creation_routed_to_how_to_guide(), test_lr_creation_routed_to_how_to_guide(), test_typed_tools_get_how_to_job()

### Community 185 - "TaxCategory"
Cohesion: 0.18
Nodes (4): TaxCategory, e2e_session(), e2e_session(), test_session()

### Community 186 - "einvoicing/router.py"
Cohesion: 0.39
Nodes (4): generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 187 - "register_error_handlers"
Cohesion: 0.36
Nodes (6): _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler()

### Community 188 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 192 - "create_branch"
Cohesion: 0.40
Nodes (6): create_new_branch(), update_branch_details(), BranchUpdate, create_branch(), get_branches(), update_branch()

### Community 194 - "LR"
Cohesion: 0.09
Nodes (31): compute_canonical_hash(), _build_job_response(), JobCreate, JobUpdate, LRCreate, create_job(), create_lr(), get_all_jobs() (+23 more)

### Community 196 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.19
Nodes (19): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+11 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.10
Nodes (34): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+26 more)

### Community 205 - "CompanySettingUpdate"
Cohesion: 0.29
Nodes (3): CompanySettingUpdate, EmailSettingResponse, EmailSettingUpdate

### Community 215 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.06
Nodes (67): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+59 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1849 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **89 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `Branch` to `AsyncSession`, `tenant_db/models.py`, `reports/service.py`, `general/service.py`, `Tenant`, `fleet/router.py`, `Location`, `bank_statement_service.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `test_company_bank_accounts_comprehensive_lifecycle`, `get_company_setting`, `test_clean_hq_provisioning_and_no_null_rows`, `field_validator`, `auth/router.py`, `rag.py`, `SeriesMaster`, `get`, `home/service.py`, `create_purchase_bill`, `control/service.py`, `email_service.py`, `ArrivalReport`, `TaxCategory`, `accounts/service.py`, `profile/schemas.py`, `knowledge.py`, `typing`, `settings/router.py`, `settings/service.py`, `Consigner`, `einvoicing/router.py`, `User`, `fleet/service.py`, `fastapi`, `update_email_settings`, `chat_with_copilot`, `create_branch`, `Branch`, `misc/service.py`, `LR`, `e2e_session`, `TransportInvoiceCreate`, `transport_reports/service.py`, `query_activity_logs`, `ai/router.py`, `get_voucher_by_id`, `CompanySetting`, `_guard_ai_security_policy`, `einvoicing/service.py`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 606 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 606 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `transport/models.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0664451827242525 - nodes in this community are weakly interconnected._
- **Why does `User` connect `User` to `AsyncSession`, `tenant_db/models.py`, `reports/service.py`, `general/service.py`, `Tenant`, `fleet/router.py`, `Location`, `bank_statement_service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `test_clean_hq_provisioning_and_no_null_rows`, `auth/router.py`, `rag.py`, `Branch`, `SeriesMaster`, `get`, `create_purchase_bill`, `control/service.py`, `email_service.py`, `accounts/service.py`, `profile/schemas.py`, `knowledge.py`, `typing`, `settings/router.py`, `settings/service.py`, `test_auth.py`, `Consigner`, `einvoicing/router.py`, `fleet/service.py`, `update_email_settings`, `fastapi`, `Branch`, `chat_with_copilot`, `create_branch`, `misc/service.py`, `LR`, `sanitize_chat_history_for_external_llm`, `transport_reports/service.py`, `query_activity_logs`, `ai/router.py`, `CompanySetting`, `_guard_ai_security_policy`, `einvoicing/service.py`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 631 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 631 INFERRED edges - model-reasoned connections that need verification._
- **Should `tenant_db/models.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05297539149888143 - nodes in this community are weakly interconnected._
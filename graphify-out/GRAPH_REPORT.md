# Graph Report - panther-tms-v2  (2026-12-19)

## Corpus Check
- 464 files · ~821,046 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5517 nodes · 23673 edges · 237 communities (112 shown, 125 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 2874 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b97ff6d8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- master-ledger/page.tsx
- main.py
- control/service.py
- re
- trip_service.py
- AsyncSession
- AsyncSession
- fleet/router.py
- settings/router.py
- Button
- test_activity_audit_log_system.py
- transport/service.py
- resolve_office_scope
- test_ai_real_postgres_redis.py
- profile/service.py
- Account
- PantherKnowledgeEngine
- FreightTigerClient
- transport/schemas.py
- auth/router.py
- settings/service.py
- bank_statement_service.py
- PageHeader
- apiClient
- general/schemas.py
- jobs/page.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- ChatMessage
- Job
- ensure_record_office_access
- test_branch_job_import.py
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
- Tenant
- tenant_db/models.py
- settings/router.py
- package.json
- create_contra_voucher
- Client Component Flow
- cache.py
- transport/models.py
- toast-provider.tsx
- statements/service.py
- dependencies.py
- normalize_financial_year
- reports/router.py
- session
- dependencies
- test_consignee_consigner_location.py
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_auth.py
- Client Component Flow (2)
- list_vendors
- Client Component Flow (3)
- log_user_activity
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- gps-tracking-map.tsx
- StaffEmailRecipient
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- ai/router.py
- field_validator
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- UserOfficeAssignment
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- pytest
- Docker Compose.Yml Component Flow (8)
- normal-purchase/page.tsx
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
- daybook/page.tsx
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
- FASTagProviderClient
- test_profile_and_notifications_resilience.py
- BranchUpdate
- email_service.py
- update_series_master
- fastag_expense_service.py
- transport_reports/service.py
- cn
- seed_tally_chart_of_accounts_for_office
- resolve_freight_tiger_token
- fastag-ledger/page.tsx
- check_and_deduct_tax_credit
- test_live_api.py
- _sum_expense_buckets_6
- create_user
- framer-motion
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 671 edges
2. `Branch` - 548 edges
3. `Tenant` - 240 edges
4. `apiClient()` - 231 edges
5. `PageHeader()` - 217 edges
6. `react` - 196 edges
7. `resolve_office_scope()` - 195 edges
8. `Button` - 183 edges
9. `lucide-react` - 166 edges
10. `ensure_record_office_access()` - 165 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `seed_default_locations()` --uses--> `Branch`  [INFERRED]
  backend/app/control/service.py → backend/app/tenant_db/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (237 total, 125 thin omitted)

### Community 0 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 1 - "main.py"
Cohesion: 0.10
Nodes (19): TenantProvisionRequest, complete_signup(), provision_tenant(), seed_plans_and_entitlements(), close_all_connections(), get_tenant_engine(), get_tenant_session_maker(), generate_tenant_id() (+11 more)

### Community 2 - "control/service.py"
Cohesion: 0.11
Nodes (27): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+19 more)

### Community 3 - "re"
Cohesion: 0.05
Nodes (36): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids() (+28 more)

### Community 4 - "trip_service.py"
Cohesion: 0.12
Nodes (43): derive_financial_year(), DriverSettlementPreviewResponse, LinkedAdvanceSummaryItem, TripAdvanceLineResponse, Config, TripAdvanceResponse, Config, TripExpenseResponse (+35 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (108): add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response(), _build_shipment_status_email_html() (+100 more)

### Community 6 - "AsyncSession"
Cohesion: 0.09
Nodes (23): create_document(), create_service(), create_tyre(), delete_document(), delete_tyre(), _generate_advance_number(), _generate_expense_number(), _generate_job_card_number() (+15 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.09
Nodes (63): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+55 more)

### Community 8 - "settings/router.py"
Cohesion: 0.16
Nodes (21): get_permissions_schema(), check_series(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), get_permissions_schema_endpoint(), import_default_series_template() (+13 more)

### Community 9 - "Button"
Cohesion: 0.03
Nodes (125): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+117 more)

### Community 10 - "test_activity_audit_log_system.py"
Cohesion: 0.13
Nodes (14): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+6 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (83): AppException, ArrivalReportCreate, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total(), cancel_own_truck_challan() (+75 more)

### Community 12 - "resolve_office_scope"
Cohesion: 0.04
Nodes (78): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+70 more)

### Community 13 - "test_ai_real_postgres_redis.py"
Cohesion: 0.02
Nodes (62): PlatformAdmin, WebhookEvent, get_tenant_by_id(), invalidate_tenant_cache(), _verify_tenant_active(), resolve_location_coordinates(), AIDraft, AIDraftStore (+54 more)

### Community 14 - "profile/service.py"
Cohesion: 0.10
Nodes (27): CompanySettingUpdate, DLLookupResponse, RCLookupResponse, TaxApiCounterResponse, TaxApiTransactionItem, create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+19 more)

### Community 15 - "Account"
Cohesion: 0.06
Nodes (43): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail() (+35 more)

### Community 16 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 17 - "FreightTigerClient"
Cohesion: 0.11
Nodes (4): detect_telecom_operator(), FreightTigerClient, close_sim_trip(), TestSIMTrackingFreightTiger

### Community 18 - "transport/schemas.py"
Cohesion: 0.05
Nodes (63): haversine_distance_km(), ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+55 more)

### Community 19 - "auth/router.py"
Cohesion: 0.16
Nodes (17): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+9 more)

### Community 20 - "settings/service.py"
Cohesion: 0.13
Nodes (19): test_email_gateway(), EmailTestRequest, delete_existing_role(), delete_series_category(), delete_series_master(), get_activity_filters_service(), get_activity_logs(), get_activity_stats_service() (+11 more)

### Community 21 - "bank_statement_service.py"
Cohesion: 0.07
Nodes (31): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+23 more)

### Community 22 - "PageHeader"
Cohesion: 0.03
Nodes (93): MasterLedgerPage(), AccountsOverviewPage(), ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage() (+85 more)

### Community 23 - "apiClient"
Cohesion: 0.06
Nodes (91): ProformaInvoicePage(), IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, IRNListPage(), EmployeeImprestPage(), EmployeeMasterPage() (+83 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (37): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsignerUpdate, GroupCompanyCreate, GroupCompanyLedgerResponse (+29 more)

### Community 25 - "jobs/page.tsx"
Cohesion: 0.02
Nodes (128): FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem (+120 more)

### Community 26 - "general/service.py"
Cohesion: 0.08
Nodes (56): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+48 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.09
Nodes (49): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, FastagExpenseBase, FastagExpenseLineInput, RepairServiceBase (+41 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "ChatMessage"
Cohesion: 0.04
Nodes (60): chat_with_copilot(), handle_record_prefill_intent(), ChatMessage, ChatRequest, MarketVehicle, RolePermission, anyio_backend(), copilot_env() (+52 more)

### Community 31 - "Job"
Cohesion: 0.08
Nodes (36): _build_job_response(), CompanyVehicleCreate, DriverCreate, JobCreate, JobResponse, JobUpdate, LRCreate, create_company_vehicle() (+28 more)

### Community 32 - "ensure_record_office_access"
Cohesion: 0.10
Nodes (49): ensure_record_office_access(), activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup() (+41 more)

### Community 33 - "test_branch_job_import.py"
Cohesion: 0.18
Nodes (13): list_billing_clients(), list_consignees(), list_consigners(), list_locations(), import_jobs_from_excel(), _normalize_header(), create_sample_excel(), test_db() (+5 more)

### Community 34 - "StructuredCard"
Cohesion: 0.11
Nodes (24): build_add_vehicle_driver_response(), build_how_to_lr_response(), get_lr_explanation_markdown(), get_lr_guide_response(), get_safe_general_or_refusal_response(), NavigationSuggestion, StructuredCard, addConsigneePrompt() (+16 more)

### Community 35 - "create_purchase_bill"
Cohesion: 0.10
Nodes (24): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor() (+16 more)

### Community 36 - "Plan"
Cohesion: 0.04
Nodes (55): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+47 more)

### Community 37 - "series_service.py"
Cohesion: 0.13
Nodes (19): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+11 more)

### Community 38 - "Voucher"
Cohesion: 0.05
Nodes (73): CompanyBankAccountCreate, CompanyBankAccountResponse, ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill() (+65 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.13
Nodes (38): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse (+30 more)

### Community 40 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (57): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+49 more)

### Community 41 - "getStoredAuth"
Cohesion: 0.02
Nodes (147): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchRecord, LedgerEntry, LRRecord (+139 more)

### Community 42 - "test_gps_tracking.py"
Cohesion: 0.11
Nodes (17): GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle() (+9 more)

### Community 43 - "reports/service.py"
Cohesion: 0.08
Nodes (43): BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DaybookEntry, DaybookResponse, ExportJobCreate (+35 more)

### Community 44 - "classify_intent_and_entities"
Cohesion: 0.05
Nodes (28): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+20 more)

### Community 45 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.05
Nodes (30): QuotaExceededException, build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), build_job_preview_card(), handle_conversational_job_booking(), is_job_cancel_intent(), parse_job_entities_from_text() (+22 more)

### Community 47 - "Tenant"
Cohesion: 0.04
Nodes (75): get_user_assigned_office_ids(), Entitlement, Plan, Tenant, clean_vehicle_number(), get_authorized_navigation_catalog(), clear_chat_session(), get_ai_tenant_db() (+67 more)

### Community 48 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (67): seed_indian_accounting_chart_of_accounts(), get_all_hire_challans(), get_all_loading_slips(), AdminSetting, ArrivalReport, BillingClient, CompanyVehicle, Consignee (+59 more)

### Community 49 - "settings/router.py"
Cohesion: 0.12
Nodes (27): EmployeeImprestActivationRequest, create_role(), update_role(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingsBulkUpdate (+19 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "create_contra_voucher"
Cohesion: 0.11
Nodes (20): ContraVoucherCreate, create_contra_voucher(), get_account_by_code(), update_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit() (+12 more)

### Community 52 - "Client Component Flow"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 53 - "cache.py"
Cohesion: 0.15
Nodes (13): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+5 more)

### Community 55 - "transport/models.py"
Cohesion: 0.08
Nodes (17): check_and_deduct_sim_credit(), check_sim_wallet_balance(), create_sim_trip(), parse_iso_or_utc(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), verify_pod_record() (+9 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.22
Nodes (10): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+2 more)

### Community 57 - "statements/service.py"
Cohesion: 0.16
Nodes (21): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+13 more)

### Community 58 - "dependencies.py"
Cohesion: 0.08
Nodes (41): get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_permission(), _check_permission() (+33 more)

### Community 59 - "normalize_financial_year"
Cohesion: 0.15
Nodes (14): fy_date_bounds(), normalize_financial_year(), DriverSettlementResponse, Config, get_company_vehicle_accounting_summary(), get_driver_ledger_report(), get_trip_profitability_report(), _driver_settlement_load_options() (+6 more)

### Community 60 - "reports/router.py"
Cohesion: 0.30
Nodes (14): download_export_file(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+6 more)

### Community 61 - "session"
Cohesion: 0.10
Nodes (17): generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location(), test_resolve_location_autocreate_when_missing(), test_resolve_location_city_state_pincode() (+9 more)

### Community 62 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+11 more)

### Community 63 - "test_consignee_consigner_location.py"
Cohesion: 0.16
Nodes (10): ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate, ConsignerBase, ConsignerCreate, ConsignerResponse, db_session() (+2 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.07
Nodes (61): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, EmployeeMasterBase (+53 more)

### Community 68 - "test_auth.py"
Cohesion: 0.23
Nodes (12): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), update_existing_user(), test_demo_admin_auto_reactivation_on_login(), test_jwt_token_payload_and_tenant_isolation() (+4 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "list_vendors"
Cohesion: 0.50
Nodes (3): create_vendor(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "log_user_activity"
Cohesion: 0.18
Nodes (14): create_series_category(), create_series_master(), delete_role(), delete_series_category(), delete_series_master(), set_default_series(), update_admin_settings(), AdminSettingItem (+6 more)

### Community 73 - "react"
Cohesion: 0.04
Nodes (159): VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, EInvoiceRecord, TaxpayerDetails, EmployeeRecord (+151 more)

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
Cohesion: 0.18
Nodes (16): GPSConfig, GPSTrackingPage(), TimelineItem, buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute() (+8 more)

### Community 80 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 83 - "ai/router.py"
Cohesion: 0.05
Nodes (36): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii() (+28 more)

### Community 84 - "field_validator"
Cohesion: 0.10
Nodes (7): ArrivalReportBase, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "UserOfficeAssignment"
Cohesion: 0.25
Nodes (11): UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+3 more)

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

### Community 97 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.09
Nodes (15): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+7 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.10
Nodes (15): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+7 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 143 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 181 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 182 - "AsyncSession"
Cohesion: 0.11
Nodes (40): resolve_office_scope(), change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup() (+32 more)

### Community 191 - "test_profile_and_notifications_resilience.py"
Cohesion: 0.27
Nodes (4): get_fastag_wallet_info(), FastagWalletTransaction, test_fastag_wallet_strictly_isolates_by_office(), test_notifications_isolates_section_error_without_500()

### Community 192 - "BranchUpdate"
Cohesion: 0.29
Nodes (3): BranchUpdate, EmailSettingResponse, EmailSettingUpdate

### Community 200 - "update_series_master"
Cohesion: 0.28
Nodes (7): update_email_settings(), update_series_category(), update_series_master(), SeriesCategoryUpdate, SeriesMasterUpdate, update_series_category(), update_series_master()

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (21): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+13 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.11
Nodes (22): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, PendingHCRow, UnbilledLRRow (+14 more)

### Community 204 - "cn"
Cohesion: 0.05
Nodes (65): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+57 more)

### Community 206 - "resolve_freight_tiger_token"
Cohesion: 0.36
Nodes (5): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, get_api_center_setting(), update_api_center_setting()

### Community 207 - "fastag-ledger/page.tsx"
Cohesion: 0.25
Nodes (7): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem

### Community 208 - "check_and_deduct_tax_credit"
Cohesion: 0.33
Nodes (6): GSTLookupResponse, PANLookupResponse, check_and_deduct_tax_credit(), _get_tax_credentials(), lookup_gst(), lookup_pan()

### Community 211 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 229 - "create_user"
Cohesion: 1.00
Nodes (3): create_user(), UserCreate, create_new_user()

### Community 231 - "User"
Cohesion: 0.15
Nodes (50): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+42 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1879 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **125 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `control/service.py`, `re`, `AsyncSession`, `fleet/router.py`, `settings/router.py`, `test_activity_audit_log_system.py`, `resolve_office_scope`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `Account`, `auth/router.py`, `settings/service.py`, `bank_statement_service.py`, `ChatMessage`, `Job`, `ensure_record_office_access`, `test_branch_job_import.py`, `StructuredCard`, `create_purchase_bill`, `Plan`, `Voucher`, `profile/schemas.py`, `accounts/schemas.py`, `classify_intent_and_entities`, `test_ai_phase4_job_and_challan.py`, `Tenant`, `tenant_db/models.py`, `settings/router.py`, `cache.py`, `AsyncSession`, `dependencies.py`, `reports/router.py`, `session`, `test_auth.py`, `log_user_activity`, `update_series_master`, `StaffEmailRecipient`, `ai/router.py`, `UserOfficeAssignment`, `create_user`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 474 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 474 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `master-ledger/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `fleet/router.py` to `control/service.py`, `re`, `AsyncSession`, `settings/router.py`, `test_activity_audit_log_system.py`, `transport/service.py`, `resolve_office_scope`, `test_ai_real_postgres_redis.py`, `profile/service.py`, `Account`, `auth/router.py`, `settings/service.py`, `bank_statement_service.py`, `ChatMessage`, `Job`, `ensure_record_office_access`, `test_branch_job_import.py`, `StructuredCard`, `create_purchase_bill`, `Plan`, `series_service.py`, `Voucher`, `profile/schemas.py`, `accounts/schemas.py`, `reports/service.py`, `classify_intent_and_entities`, `test_ai_phase4_job_and_challan.py`, `Tenant`, `tenant_db/models.py`, `create_contra_voucher`, `cache.py`, `AsyncSession`, `dependencies.py`, `reports/router.py`, `session`, `test_consignee_consigner_location.py`, `test_profile_and_notifications_resilience.py`, `test_auth.py`, `log_user_activity`, `update_series_master`, `StaffEmailRecipient`, `ai/router.py`, `UserOfficeAssignment`, `pytest`, `create_user`, `User`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 453 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 453 INFERRED edges - model-reasoned connections that need verification._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09815078236130868 - nodes in this community are weakly interconnected._
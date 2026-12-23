# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 468 files · ~838,417 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5588 nodes · 24041 edges · 222 communities (122 shown, 100 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 2243 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3107e6b4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Branch
- Voucher
- tenant_db/models.py
- field_validator
- trip_service.py
- AsyncSession
- tools.py
- fleet/router.py
- cn
- payment-voucher/page.tsx
- test_purchase_register_voucher_e2e.py
- transport/service.py
- accounts/router.py
- resolve_office_scope
- profile/service.py
- accounts/schemas.py
- GstPanClient
- FreightTigerClient
- transport/schemas.py
- auth/router.py
- test_ai_copilot.py
- Vendor
- PageHeader
- hire-challan/page.tsx
- general/schemas.py
- daybook/page.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- ForbiddenException
- control/service.py
- email_service.py
- AsyncSession
- config.py
- build_system_prompt
- series_service.py
- accounts/service.py
- profile/schemas.py
- httpx
- apiClient
- sync_sim_trip
- reports/service.py
- typing
- lr-register/page.tsx
- clean_vehicle_number
- get_voucher_by_id
- PantherKnowledgeEngine
- settings/router.py
- package.json
- VoucherType
- reports/router.py
- test_ai_real_postgres_redis.py
- ArrivalReport
- ai/router.py
- Any
- test_gps_tracking.py
- fleet/service.py
- test_journal_voucher_e2e.py
- signup/page.tsx
- session
- normal-purchase/page.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_live_api.py
- settings/service.py
- Client Component Flow (2)
- log_user_activity
- Client Component Flow (3)
- general-purchase/page.tsx
- react
- hc-register/page.tsx
- statements/service.py
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- handle_conversational_job_booking
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- tenancy.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- update_consignee
- TestSIMTrackingWallet
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- Docker Compose.Yml Component Flow (7)
- TaxCategory
- Docker Compose.Yml Component Flow (8)
- dependencies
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
- Panther Logo.Jpg Component Flow
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- Any
- profile/router.py
- update_email_settings
- test_loading_slip.py
- CompanySetting
- test_profile_and_notifications_resilience.py
- GroupCompany
- create_series_master
- CacheControlMiddleware
- track_fastag_vehicle
- theme-context.tsx
- _load_user
- trial-balance/page.tsx
- credit-debit-notes/page.tsx
- lr-status-drawer.tsx
- toast-provider.tsx
- clear_chat_session
- discard_active_lr_draft
- scripts
- tailwindcss
- get_permissions_schema
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- create_user
- e2e_session
- test_transport_invoice_voucher_e2e.py
- hier_session
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 683 edges
2. `Branch` - 347 edges
3. `Tenant` - 253 edges
4. `apiClient()` - 234 edges
5. `PageHeader()` - 219 edges
6. `resolve_office_scope()` - 203 edges
7. `react` - 198 edges
8. `Button` - 187 edges
9. `AppException` - 173 edges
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
- `real_postgres_engines()` --uses--> `Entitlement`  [INFERRED]
  backend/tests/test_ai_real_postgres_redis.py → backend/app/control/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (222 total, 100 thin omitted)

### Community 0 - "Branch"
Cohesion: 0.04
Nodes (82): Entitlement, Plan, PlatformAdmin, Tenant, QuotaExceededException, get_authorized_navigation_catalog(), handle_conversational_lr_booking(), confirm_lr_draft() (+74 more)

### Community 1 - "Voucher"
Cohesion: 0.05
Nodes (75): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail() (+67 more)

### Community 2 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (99): _deserialize_auth_user(), _deser_role(), initialize_tenant_schema_and_admin(), generate_job_import_template(), generate_lr_import_template(), import_lrs_from_excel(), _normalize_lr_header(), _resolve_or_create_location() (+91 more)

### Community 3 - "field_validator"
Cohesion: 0.10
Nodes (8): ArrivalReportBase, LoadingSlipBase, LoadingSlipResponse, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRResponse, LRUpdate

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (58): fy_date_bounds(), normalize_financial_year(), DriverSettlementPreviewResponse, DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config (+50 more)

### Community 5 - "AsyncSession"
Cohesion: 0.05
Nodes (108): ensure_record_office_access(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response() (+100 more)

### Community 6 - "tools.py"
Cohesion: 0.06
Nodes (47): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+39 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.12
Nodes (52): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), _csv_response(), delete_document() (+44 more)

### Community 8 - "cn"
Cohesion: 0.04
Nodes (85): BranchOption, CompanyDetailsPage(), loadData(), CompanySettingData, ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+77 more)

### Community 9 - "payment-voucher/page.tsx"
Cohesion: 0.06
Nodes (27): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+19 more)

### Community 10 - "test_purchase_register_voucher_e2e.py"
Cohesion: 0.13
Nodes (19): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor(), test_hire_challan_transporter_settlement() (+11 more)

### Community 11 - "transport/service.py"
Cohesion: 0.09
Nodes (46): AppException, _allocate_otc_number(), cancel_own_truck_challan(), close_lr_workflow(), close_own_truck_challan(), create_driver(), create_eway_bill(), create_manual_fastag_trip() (+38 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (84): check_entitlement_limit(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint() (+76 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.22
Nodes (17): resolve_office_scope(), cached_tenant_call(), get_manual_series_ranges(), carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits() (+9 more)

### Community 14 - "profile/service.py"
Cohesion: 0.13
Nodes (36): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+28 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (45): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+37 more)

### Community 16 - "GstPanClient"
Cohesion: 0.18
Nodes (5): get_adaequare_client(), GstPanClient, test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "FreightTigerClient"
Cohesion: 0.13
Nodes (3): detect_telecom_operator(), FreightTigerClient, TestSIMTrackingFreightTiger

### Community 18 - "transport/schemas.py"
Cohesion: 0.05
Nodes (70): FASTagProviderClient, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase (+62 more)

### Community 19 - "auth/router.py"
Cohesion: 0.10
Nodes (28): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+20 more)

### Community 20 - "test_ai_copilot.py"
Cohesion: 0.04
Nodes (30): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+22 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (30): answer_line_question(), bulk_confirm_ready_lines(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess(), normalize_text() (+22 more)

### Community 22 - "PageHeader"
Cohesion: 0.03
Nodes (147): CompanyBankAccountsPage(), ContraVoucherPage(), numberToWords(), CreditDebitNotesPage(), FastagLedgerPage(), GeneralInvoicePage(), JournalVouchersPage(), MasterLedgerPage() (+139 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (43): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse, ConsigneeUpdate (+35 more)

### Community 25 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 26 - "general/service.py"
Cohesion: 0.09
Nodes (49): create_billing_client(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vendor(), delete_billing_client() (+41 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.15
Nodes (11): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+3 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (51): post_company_vehicle_accounting(), CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+43 more)

### Community 29 - "home/service.py"
Cohesion: 0.15
Nodes (25): ActiveTransitMovement, BusinessOverviewData, CorridorVolume, ExpenseCategoryShare, ExpiringDocumentAlert, FinancialAnalysisData, FleetOperationsData, FleetStatusCount (+17 more)

### Community 30 - "ForbiddenException"
Cohesion: 0.25
Nodes (18): get_current_company_admin(), get_effective_role(), is_admin_user(), _matches_permission(), _check_permission(), ForbiddenException, list_vouchers(), require_accounts_permission() (+10 more)

### Community 32 - "control/service.py"
Cohesion: 0.06
Nodes (44): WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate() (+36 more)

### Community 33 - "email_service.py"
Cohesion: 0.17
Nodes (6): test_email_gateway(), EmailTestRequest, send_test_email_service(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 34 - "AsyncSession"
Cohesion: 0.18
Nodes (15): check_series(), create_staff_recipient(), get_activity_filters(), get_activity_stats(), get_email_settings(), import_default_series_template(), initialize_standard_series(), list_activity_logs() (+7 more)

### Community 35 - "config.py"
Cohesion: 0.13
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 36 - "build_system_prompt"
Cohesion: 0.11
Nodes (13): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+5 more)

### Community 37 - "series_service.py"
Cohesion: 0.12
Nodes (19): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+11 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (43): VoucherCreate, calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_payment_against_purchase(), create_payment_voucher() (+35 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.10
Nodes (36): ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse (+28 more)

### Community 40 - "httpx"
Cohesion: 0.04
Nodes (23): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+15 more)

### Community 41 - "apiClient"
Cohesion: 0.02
Nodes (179): UserAccountPage(), UserProfileData, loadPurchaseRegister(), loadSettings(), SeriesMasterPage(), UsersPage(), Consignment360Content(), Consignment360Data (+171 more)

### Community 42 - "sync_sim_trip"
Cohesion: 0.10
Nodes (12): add_sim_trip_comment(), close_sim_trip(), get_latest_tracking_pings(), get_sim_trip_by_id(), get_sim_trip_by_uid(), parse_iso_or_utc(), record_tracking_ping(), simulate_sim_consent() (+4 more)

### Community 43 - "reports/service.py"
Cohesion: 0.10
Nodes (43): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth, DaybookEntry (+35 more)

### Community 44 - "typing"
Cohesion: 0.11
Nodes (23): get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get() (+15 more)

### Community 45 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 46 - "clean_vehicle_number"
Cohesion: 0.12
Nodes (12): clean_vehicle_number(), GPSFleetCounts, GPSTripInfo, GPSVehicleItem, fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_fleet() (+4 more)

### Community 47 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (34): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+26 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.16
Nodes (29): create_role(), map_user_to_list_item(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem, AdminSettingResponse (+21 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "VoucherType"
Cohesion: 0.10
Nodes (18): confirm_and_post_line(), ContraVoucherCreate, create_contra_voucher(), update_contra_voucher(), e2e_session(), test_bank_to_bank_transfer_with_charges(), test_bank_to_cash_withdrawal(), test_cash_to_bank_deposit() (+10 more)

### Community 52 - "reports/router.py"
Cohesion: 0.17
Nodes (19): download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss() (+11 more)

### Community 53 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (65): AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text() (+57 more)

### Community 54 - "ArrivalReport"
Cohesion: 0.18
Nodes (11): ArrivalReportCreate, create_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report(), ArrivalReport (+3 more)

### Community 55 - "ai/router.py"
Cohesion: 0.02
Nodes (76): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), parse_job_entities_from_text(), clean_party_name() (+68 more)

### Community 56 - "Any"
Cohesion: 0.18
Nodes (11): _build_search_variants(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+3 more)

### Community 57 - "test_gps_tracking.py"
Cohesion: 0.17
Nodes (10): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, get_api_center_setting(), update_api_center_setting(), extract_location_text(), test_extract_location_text(), test_format_wheelseye_stopped_market_vehicle() (+2 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.10
Nodes (31): create_tyre(), CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate (+23 more)

### Community 59 - "test_journal_voucher_e2e.py"
Cohesion: 0.13
Nodes (20): JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_journal_voucher(), get_account_by_code(), preview_journal_voucher(), update_journal_voucher(), journal_session() (+12 more)

### Community 60 - "signup/page.tsx"
Cohesion: 0.18
Nodes (15): LoginPage(), PlanOption, PLANS, SignupPage(), VideoBackdrop(), VideoBackdropProps, AuthNavbar(), AuthNavbarProps (+7 more)

### Community 61 - "session"
Cohesion: 0.10
Nodes (17): list_consignees(), list_consigners(), _load_accs(), import_jobs_from_excel(), _normalize_header(), _parse_date(), create_sample_excel(), test_db() (+9 more)

### Community 62 - "normal-purchase/page.tsx"
Cohesion: 0.15
Nodes (10): BillAllocationItem, BranchData, CompanySettingData, HireChallanOption, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption (+2 more)

### Community 63 - "ChatMessage"
Cohesion: 0.05
Nodes (52): build_how_to_lr_response(), chat_with_copilot(), get_active_lr_draft(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), get_capabilities_list_markdown(), get_lr_explanation_markdown(), get_lr_guide_response() (+44 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (106): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+98 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "settings/service.py"
Cohesion: 0.12
Nodes (24): delete_staff_recipient(), update_staff_recipient(), StaffRecipientUpdate, create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_series_master(), delete_staff_recipient() (+16 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "log_user_activity"
Cohesion: 0.18
Nodes (15): delete_role(), delete_series_category(), delete_series_master(), update_admin_settings(), update_role(), update_series_category(), update_series_master(), update_user() (+7 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "general-purchase/page.tsx"
Cohesion: 0.04
Nodes (74): BillAllocationItem, BranchData, CompanySettingData, LedgerEntry, LineItemForm, TaxCategoryOption, VendorOption, VoucherItemRecord (+66 more)

### Community 73 - "react"
Cohesion: 0.03
Nodes (123): Branch, CompanyBankAccount, INDIAN_BANKS, CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption (+115 more)

### Community 74 - "hc-register/page.tsx"
Cohesion: 0.21
Nodes (10): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, MONTH_NAMES (+2 more)

### Community 75 - "statements/service.py"
Cohesion: 0.08
Nodes (58): derive_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_fy_opening_snapshot(), get_opening_balance_details() (+50 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.13
Nodes (17): BillingClientResponse, build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), log_activity(), query_activity_logs(), audit_db() (+9 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "handle_conversational_job_booking"
Cohesion: 0.21
Nodes (5): build_job_preview_card(), handle_conversational_job_booking(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft()

### Community 83 - "tenancy.py"
Cohesion: 0.13
Nodes (10): TenantNotFoundException, get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code(), _verify_tenant_active() (+2 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "update_consignee"
Cohesion: 0.23
Nodes (10): update_consignee(), update_consigner(), create_consignee(), create_consigner(), get_consignee(), get_consigner(), update_consignee(), update_consigner() (+2 more)

### Community 88 - "TestSIMTrackingWallet"
Cohesion: 0.12
Nodes (5): check_and_deduct_sim_credit(), check_sim_wallet_balance(), create_sim_trip(), SimWalletTransaction, TestSIMTrackingWallet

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

### Community 95 - "TaxCategory"
Cohesion: 0.20
Nodes (4): TaxCategory, e2e_session(), e2e_session(), test_session()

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
Cohesion: 0.11
Nodes (13): _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+5 more)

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

### Community 143 - "apiClient"
Cohesion: 0.05
Nodes (142): ContraAccountOption, ContraType, LedgerEntry, VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationItem (+134 more)

### Community 181 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 182 - "profile/router.py"
Cohesion: 0.13
Nodes (31): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+23 more)

### Community 183 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 184 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 185 - "CompanySetting"
Cohesion: 0.29
Nodes (3): BranchUpdate, CompanySettingUpdate, EmailSettingUpdate

### Community 187 - "GroupCompany"
Cohesion: 0.27
Nodes (7): update_group_company(), _assign_billing_clients(), create_group_company(), get_group_company(), list_group_companies(), update_group_company(), GroupCompany

### Community 188 - "create_series_master"
Cohesion: 0.40
Nodes (6): create_series_category(), create_series_master(), SeriesCategoryCreate, SeriesMasterCreate, create_series_category(), create_series_master()

### Community 190 - "track_fastag_vehicle"
Cohesion: 0.09
Nodes (7): haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), auto_sync_all_in_transit_fastag(), check_and_deduct_fastag_credit(), track_fastag_vehicle(), FastagWalletTransaction

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 192 - "_load_user"
Cohesion: 0.20
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), override_get_admin(), override_get_db(), test_parth_ai_security_company_rbac_and_injection()

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 194 - "credit-debit-notes/page.tsx"
Cohesion: 0.22
Nodes (7): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord

### Community 195 - "lr-status-drawer.tsx"
Cohesion: 0.25
Nodes (6): ShipmentStatusPage(), ShipmentStatusRedirectContent(), LRStatusDrawerProps, RecipientsData, StaffRecipientItem, StatusHistoryItem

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
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.09
Nodes (42): get_vouchers(), get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled() (+34 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "create_user"
Cohesion: 1.00
Nodes (3): create_user(), UserCreate, create_new_user()

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.19
Nodes (12): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_receipt_against_invoice(), create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm() (+4 more)

### Community 231 - "User"
Cohesion: 0.13
Nodes (46): create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method() (+38 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1861 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **100 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `AsyncSession` to `Branch`, `Voucher`, `tenant_db/models.py`, `tools.py`, `fleet/router.py`, `accounts/router.py`, `resolve_office_scope`, `profile/service.py`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `fleet/schemas.py`, `ForbiddenException`, `control/service.py`, `email_service.py`, `AsyncSession`, `accounts/service.py`, `httpx`, `typing`, `get_voucher_by_id`, `settings/router.py`, `VoucherType`, `reports/router.py`, `test_ai_real_postgres_redis.py`, `profile/router.py`, `ai/router.py`, `update_email_settings`, `fleet/service.py`, `test_journal_voucher_e2e.py`, `GroupCompany`, `create_series_master`, `session`, `ChatMessage`, `_load_user`, `misc/service.py`, `settings/service.py`, `clear_chat_session`, `discard_active_lr_draft`, `log_user_activity`, `get_permissions_schema`, `statements/service.py`, `transport_reports/service.py`, `create_user`, `query_activity_logs`, `handle_conversational_job_booking`, `update_consignee`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Are the 275 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 275 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Branch` be split into smaller, more focused modules?**
  _Cohesion score 0.04053691275167785 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `Voucher`, `tenant_db/models.py`, `AsyncSession`, `tools.py`, `fleet/router.py`, `test_purchase_register_voucher_e2e.py`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `profile/service.py`, `auth/router.py`, `test_ai_copilot.py`, `Vendor`, `ForbiddenException`, `control/service.py`, `email_service.py`, `AsyncSession`, `series_service.py`, `accounts/service.py`, `profile/schemas.py`, `reports/service.py`, `typing`, `get_voucher_by_id`, `settings/router.py`, `VoucherType`, `reports/router.py`, `test_ai_real_postgres_redis.py`, `profile/router.py`, `ai/router.py`, `update_email_settings`, `test_loading_slip.py`, `test_profile_and_notifications_resilience.py`, `test_journal_voucher_e2e.py`, `create_series_master`, `session`, `ChatMessage`, `_load_user`, `misc/service.py`, `settings/service.py`, `clear_chat_session`, `discard_active_lr_draft`, `log_user_activity`, `transport_reports/service.py`, `statements/service.py`, `create_user`, `query_activity_logs`, `handle_conversational_job_booking`, `e2e_session`, `test_transport_invoice_voucher_e2e.py`, `hier_session`, `TaxCategory`, `User`, `einvoicing/service.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 253 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 253 INFERRED edges - model-reasoned connections that need verification._
- **Should `Voucher` be split into smaller, more focused modules?**
  _Cohesion score 0.046572725101504654 - nodes in this community are weakly interconnected._
# Graph Report - panther-tms-v2  (2026-12-23)

## Corpus Check
- 471 files · ~845,808 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5631 nodes · 24425 edges · 231 communities (113 shown, 118 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 2721 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3a528772`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_phase3_lr_creation.py
- lr_draft_service.py
- Branch
- reports/service.py
- trip_service.py
- ensure_record_office_access
- tools.py
- fleet/router.py
- gstin-input.tsx
- Consigner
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
- PageHeader
- hire-challan/page.tsx
- general/schemas.py
- DaybookReportPage
- log_activity
- accounts/schemas.py
- fleet/schemas.py
- home/service.py
- dependencies.py
- control/service.py
- email_service.py
- AsyncSession
- Tenant
- einvoicing/schemas.py
- series_service.py
- accounts/service.py
- profile/schemas.py
- payment-voucher/page.tsx
- apiClient
- dependencies.py
- TestFASTagTracking
- test_transport_invoice_voucher_e2e.py
- fastag-ledger/page.tsx
- test_issuing_office_system.py
- api-client.ts
- PantherKnowledgeEngine
- settings/router.py
- package.json
- GSPProviderInterface
- FreightTigerClient
- TestSIMTrackingWallet
- einvoicing/router.py
- output_guards.py
- resolve_freight_tiger_token
- test_ai_real_postgres_redis.py
- fleet/service.py
- settings/roles/page.tsx
- Branch
- tasks.py
- lr-booking/page.tsx
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- httpx
- settings/service.py
- Client Component Flow (2)
- Client Component Flow (3)
- auth.ts
- Button
- Job
- Account
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- test_fastag_wallet_strictly_isolates_by_office
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- test_ai_phase4_job_and_challan.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- normal-purchase/page.tsx
- ArrivalReport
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
- lucide-react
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
- general-invoice/page.tsx
- lr-register/page.tsx
- Any
- theme-context.tsx
- tracking/fastag/page.tsx
- trial-balance/page.tsx
- session
- toast-provider.tsx
- cached_tenant_call
- scripts
- tailwindcss
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- BranchUpdate
- sanitize_chat_history_for_external_llm
- get_voucher_by_id
- clean_vehicle_number
- get_permissions_schema
- discard_active_lr_draft
- create_series_category
- create_user
- SpecialReportPage

## God Nodes (most connected - your core abstractions)
1. `User` - 682 edges
2. `Branch` - 471 edges
3. `Tenant` - 250 edges
4. `apiClient()` - 236 edges
5. `PageHeader()` - 221 edges
6. `resolve_office_scope()` - 204 edges
7. `react` - 199 edges
8. `Button` - 187 edges
9. `AppException` - 175 edges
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
- `test_packing_job_series_branch_isolation_no_lr_and_vehicle_types()` --indirect_call--> `session()`  [INFERRED]
  backend/tests/test_packing_job_workflow.py → backend/tests/test_vendor_scan_issues.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (231 total, 118 thin omitted)

### Community 0 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.08
Nodes (25): handle_conversational_lr_booking(), is_cancel_intent(), _build_lr_idempotent_response(), confirm_lr_draft(), ConfirmLRDraftRequest, test_atomic_database_idempotency_record_created(), test_concurrent_confirmation_distributed_lock(), test_conversational_lr_creation_hinglish() (+17 more)

### Community 1 - "lr_draft_service.py"
Cohesion: 0.03
Nodes (57): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), is_instructional_job_inquiry(), is_job_booking_intent(), clean_party_name() (+49 more)

### Community 2 - "Branch"
Cohesion: 0.04
Nodes (56): create_manual_fastag_ledger(), ensure_fastag_ledger_hierarchy(), _extract_vendor_voucher_tds(), list_driver_ledgers(), _serialize_fastag_ledger_item(), verify_and_heal_chart_of_accounts(), TripExpenseLineInput, seed_indian_accounting_chart_of_accounts() (+48 more)

### Community 3 - "reports/service.py"
Cohesion: 0.07
Nodes (54): list_billing_client_ledgers(), list_company_bank_account_ledgers(), list_duties_and_taxes_ledgers(), trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse (+46 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (54): derive_financial_year(), DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip (+46 more)

### Community 5 - "ensure_record_office_access"
Cohesion: 0.17
Nodes (12): ensure_record_office_access(), update_arrival_report(), update_company_vehicle(), update_driver(), update_fastag_trip_endpoint(), update_hire_challan(), update_job(), update_loading_slip() (+4 more)

### Community 6 - "tools.py"
Cohesion: 0.05
Nodes (52): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), _filter_history_for_office(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool() (+44 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.11
Nodes (54): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+46 more)

### Community 8 - "gstin-input.tsx"
Cohesion: 0.26
Nodes (9): DlInput(), DlInputProps, DLLookupResult, FetchButton(), FetchButtonProps, GstinInputProps, GSTLookupResult, PanInput() (+1 more)

### Community 9 - "Consigner"
Cohesion: 0.06
Nodes (30): CompanyVehicle, Consignee, Consigner, LR, MarketVehicle, RolePermission, TripExpenseLine, VehicleHealthRecord (+22 more)

### Community 10 - "session.py"
Cohesion: 0.09
Nodes (16): get_tenant_info(), list_plans(), TenantInactiveException, TenantNotFoundException, generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_by_id_or_code() (+8 more)

### Community 11 - "transport/service.py"
Cohesion: 0.04
Nodes (96): AppException, add_sim_trip_comment(), _allocate_otc_number(), auto_sync_all_in_transit_fastag(), _build_search_variants(), _calculate_loading_slip_total(), cancel_own_truck_challan(), check_and_deduct_fastag_credit() (+88 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (83): check_entitlement_limit(), is_admin_user(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+75 more)

### Community 13 - "resolve_office_scope"
Cohesion: 0.13
Nodes (31): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+23 more)

### Community 14 - "get_company_setting"
Cohesion: 0.11
Nodes (39): get_gst_pan_client(), seed_tally_chart_of_accounts_for_office(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch() (+31 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (31): _ensure_all_company_vehicle_fastag_ledgers(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary() (+23 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.11
Nodes (5): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/schemas.py"
Cohesion: 0.04
Nodes (115): add_sim_trip_comment(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response(), _build_otc_response_from_diag(), _build_shipment_status_email_html() (+107 more)

### Community 19 - "auth/router.py"
Cohesion: 0.09
Nodes (28): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+20 more)

### Community 20 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (30): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, get_page_registry_entry() (+22 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (32): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+24 more)

### Community 22 - "PageHeader"
Cohesion: 0.05
Nodes (126): GeneralInvoicePage(), BranchItem, IssuingOfficesPage(), EInvoiceRecord, IRNListPage(), EmployeeImprestPage(), defaultInitialValues, EmployeeMasterPage() (+118 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.07
Nodes (45): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeResponse, ConsignerBase (+37 more)

### Community 26 - "log_activity"
Cohesion: 0.04
Nodes (134): resolve_or_create_job_location(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+126 more)

### Community 27 - "accounts/schemas.py"
Cohesion: 0.05
Nodes (62): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+54 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.07
Nodes (47): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+39 more)

### Community 29 - "home/service.py"
Cohesion: 0.13
Nodes (32): _cached_home_call(), get_business_overview(), get_financial_analysis(), get_fleet_operations(), get_own_fleet(), get_real_notifications(), _home_scope(), ActiveTransitMovement (+24 more)

### Community 30 - "dependencies.py"
Cohesion: 0.12
Nodes (15): get_current_user(), _serialize_auth_user(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis() (+7 more)

### Community 32 - "control/service.py"
Cohesion: 0.07
Nodes (40): WebhookEvent, create_subscription(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest, CreateSubscriptionResponse (+32 more)

### Community 33 - "email_service.py"
Cohesion: 0.13
Nodes (6): get_email_setting(), send_test_email_service(), update_email_setting(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 34 - "AsyncSession"
Cohesion: 0.14
Nodes (25): check_series(), create_series_master(), create_staff_recipient(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient(), get_activity_filters() (+17 more)

### Community 35 - "Tenant"
Cohesion: 0.04
Nodes (72): Entitlement, Plan, PlatformAdmin, Tenant, build_system_prompt(), detect_language(), format_page_registry_entry(), get_authorized_navigation_catalog() (+64 more)

### Community 36 - "einvoicing/schemas.py"
Cohesion: 0.43
Nodes (5): get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse

### Community 37 - "series_service.py"
Cohesion: 0.12
Nodes (24): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+16 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.04
Nodes (96): CompanyBankAccountResponse, ContraVoucherCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest (+88 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.10
Nodes (34): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest, CompanySettingResponse, DLLookupResponse (+26 more)

### Community 40 - "payment-voucher/page.tsx"
Cohesion: 0.05
Nodes (32): AccountOption, AllocationRow, BillAllocationItem, BranchOption, CompanyBankAccount, CompanySettingData, DriverOption, HireChallanOption (+24 more)

### Community 41 - "apiClient"
Cohesion: 0.02
Nodes (144): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+136 more)

### Community 42 - "dependencies.py"
Cohesion: 0.13
Nodes (19): get_current_company_admin(), get_current_office(), get_effective_role(), _matches_permission(), require_permission(), _check_permission(), EntitlementLockedException, ForbiddenException (+11 more)

### Community 43 - "TestFASTagTracking"
Cohesion: 0.10
Nodes (5): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), TestFASTagTracking

### Community 44 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.25
Nodes (10): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_unbilled_and_invoice_register_reports() (+2 more)

### Community 45 - "fastag-ledger/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 46 - "test_issuing_office_system.py"
Cohesion: 0.27
Nodes (13): UserOfficeAssignment, test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+5 more)

### Community 47 - "api-client.ts"
Cohesion: 0.04
Nodes (56): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, BillingClientLedgerItem (+48 more)

### Community 48 - "PantherKnowledgeEngine"
Cohesion: 0.13
Nodes (6): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 49 - "settings/router.py"
Cohesion: 0.11
Nodes (38): create_role(), list_roles(), map_user_to_list_item(), update_role(), update_user(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse (+30 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.12
Nodes (3): detect_telecom_operator(), FreightTigerClient, TestSIMTrackingFreightTiger

### Community 53 - "TestSIMTrackingWallet"
Cohesion: 0.15
Nodes (3): check_sim_wallet_balance(), SimWalletTransaction, TestSIMTrackingWallet

### Community 54 - "einvoicing/router.py"
Cohesion: 0.43
Nodes (4): generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 55 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 56 - "resolve_freight_tiger_token"
Cohesion: 0.29
Nodes (7): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, get_api_center_setting(), update_api_center_setting(), test_api_center_wheelseye_schema()

### Community 57 - "test_ai_real_postgres_redis.py"
Cohesion: 0.03
Nodes (31): _deserialize_auth_user(), _deser_role(), AIDraft, AIDraftStore, Role, test_accounts_double_entry_reconciliation_and_void(), anyio_backend(), assert_strict_isolation_guards() (+23 more)

### Community 58 - "fleet/service.py"
Cohesion: 0.07
Nodes (36): fy_date_bounds(), normalize_financial_year(), RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate, VehicleDocumentCreate, VehicleDocumentUpdate (+28 more)

### Community 59 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 60 - "Branch"
Cohesion: 0.05
Nodes (70): resolve_office_scope(), carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor() (+62 more)

### Community 62 - "lr-booking/page.tsx"
Cohesion: 0.07
Nodes (37): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord (+29 more)

### Community 63 - "ChatMessage"
Cohesion: 0.05
Nodes (50): chat_with_copilot(), detect_language_with_history(), get_blocked_delete_message(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft() (+42 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (108): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+100 more)

### Community 67 - "httpx"
Cohesion: 0.07
Nodes (21): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response(), _stream_groq(), stream_llm() (+13 more)

### Community 68 - "settings/service.py"
Cohesion: 0.11
Nodes (24): update_series_category(), update_staff_recipient(), SeriesCategoryUpdate, StaffRecipientUpdate, create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient() (+16 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.22
Nodes (4): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient

### Community 72 - "auth.ts"
Cohesion: 0.03
Nodes (115): LoginPage(), PlanOption, PLANS, SignupPage(), GeneralOverviewPage(), DashboardLayout(), WorkspaceCanvas(), MiscOverviewPage() (+107 more)

### Community 73 - "Button"
Cohesion: 0.03
Nodes (120): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+112 more)

### Community 74 - "Job"
Cohesion: 0.08
Nodes (39): compute_canonical_hash(), _build_job_response(), HireChallanCreate, JobCreate, JobUpdate, LRCreate, LRUpdate, create_hire_challan() (+31 more)

### Community 75 - "Account"
Cohesion: 0.08
Nodes (56): bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_opening_balance_details(), get_or_create_fy_config(), import_opening_balances() (+48 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "query_activity_logs"
Cohesion: 0.17
Nodes (14): SeriesMasterCreate, build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin() (+6 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 83 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.05
Nodes (39): build_hc_preview_card(), handle_conversational_hc_booking(), validate_and_update_hc_draft(), build_job_preview_card(), handle_conversational_job_booking(), is_job_cancel_intent(), parse_job_entities_from_text(), resolve_or_create_job_party() (+31 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (39): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+31 more)

### Community 88 - "ArrivalReport"
Cohesion: 0.18
Nodes (12): ArrivalReportCreate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), sync_arrival_report_accounting_vouchers(), update_arrival_report() (+4 more)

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
Nodes (12): _cors_headers_for_request(), DuplicateResourceException, InternalServerException, QuotaExceededException, RateLimitException, register_error_handlers(), app_exception_handler(), general_exception_handler() (+4 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "FastAPI"
Cohesion: 0.19
Nodes (10): get_gsp_provider(), GSPProviderInterface, cancel_irn(), cancel_irn(), generate_irn_for_voucher(), get_einvoice_by_irn(), get_irn_list(), get_taxpayer_details() (+2 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "lucide-react"
Cohesion: 0.03
Nodes (117): BillingClientItem, LedgerEntry, VoucherRecord, CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, EInvoiceResponse, VoucherRecord (+109 more)

### Community 181 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 185 - "lr-register/page.tsx"
Cohesion: 0.11
Nodes (19): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, MONTH_NAMES, TABLE_COLUMNS (+11 more)

### Community 190 - "Any"
Cohesion: 0.06
Nodes (5): BaseDraftBackend, InMemoryDraftBackend, json_serial(), normalize_val(), RedisDraftBackend

### Community 191 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 192 - "tracking/fastag/page.tsx"
Cohesion: 0.21
Nodes (12): FastagTrackingPage(), FastagTripSummary, LRSummary, computePathDistanceKm(), FastagMap(), FastagMapProps, geocodeCache, getHaversineDistanceKm() (+4 more)

### Community 193 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 194 - "session"
Cohesion: 0.08
Nodes (27): generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+19 more)

### Community 196 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 198 - "cached_tenant_call"
Cohesion: 0.27
Nodes (15): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+7 more)

### Community 199 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 200 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.15
Nodes (23): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+15 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (29): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+21 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 215 - "sanitize_chat_history_for_external_llm"
Cohesion: 0.12
Nodes (8): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), test_privacy_boundary_pii_sanitization()

### Community 216 - "get_voucher_by_id"
Cohesion: 0.09
Nodes (30): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), get_billing_clients_with_due_bills(), get_eligible_invoices_for_note() (+22 more)

### Community 222 - "clean_vehicle_number"
Cohesion: 0.14
Nodes (11): clean_vehicle_number(), GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle(), get_company_vehicles_set(), get_gps_fleet(), get_trip_details_from_db() (+3 more)

### Community 226 - "create_series_category"
Cohesion: 1.00
Nodes (3): create_series_category(), SeriesCategoryCreate, create_series_category()

### Community 227 - "create_user"
Cohesion: 1.00
Nodes (3): create_user(), UserCreate, create_new_user()

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1885 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **118 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `accounts/router.py` to `test_ai_phase3_lr_creation.py`, `lr_draft_service.py`, `Branch`, `reports/service.py`, `ensure_record_office_access`, `tools.py`, `fleet/router.py`, `Consigner`, `resolve_office_scope`, `get_company_setting`, `accounts/schemas.py`, `transport/schemas.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `log_activity`, `accounts/schemas.py`, `home/service.py`, `dependencies.py`, `control/service.py`, `AsyncSession`, `Tenant`, `accounts/service.py`, `dependencies.py`, `test_issuing_office_system.py`, `settings/router.py`, `einvoicing/router.py`, `test_ai_real_postgres_redis.py`, `Branch`, `ChatMessage`, `misc/service.py`, `session`, `settings/service.py`, `cached_tenant_call`, `Job`, `Account`, `transport_reports/service.py`, `query_activity_logs`, `test_ai_phase4_job_and_challan.py`, `sanitize_chat_history_for_external_llm`, `get_permissions_schema`, `discard_active_lr_draft`, `create_series_category`, `create_user`, `FastAPI`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Are the 375 inferred relationships involving `User` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`User` has 375 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_ai_phase3_lr_creation.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0783744557329463 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `Branch` to `test_ai_phase3_lr_creation.py`, `lr_draft_service.py`, `Branch`, `reports/service.py`, `ensure_record_office_access`, `tools.py`, `fleet/router.py`, `Consigner`, `transport/service.py`, `accounts/router.py`, `resolve_office_scope`, `get_company_setting`, `accounts/schemas.py`, `transport/schemas.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `log_activity`, `accounts/schemas.py`, `home/service.py`, `dependencies.py`, `control/service.py`, `Tenant`, `series_service.py`, `accounts/service.py`, `profile/schemas.py`, `dependencies.py`, `test_transport_invoice_voucher_e2e.py`, `test_issuing_office_system.py`, `settings/router.py`, `einvoicing/router.py`, `test_ai_real_postgres_redis.py`, `ChatMessage`, `misc/service.py`, `session`, `settings/service.py`, `Job`, `Account`, `transport_reports/service.py`, `query_activity_logs`, `test_fastag_wallet_strictly_isolates_by_office`, `test_ai_phase4_job_and_challan.py`, `ArrivalReport`, `get_voucher_by_id`, `discard_active_lr_draft`, `FastAPI`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 369 inferred relationships involving `Branch` (e.g. with `get_me()` and `get_user_navigation()`) actually correct?**
  _`Branch` has 369 INFERRED edges - model-reasoned connections that need verification._
- **Should `lr_draft_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.034924845269672856 - nodes in this community are weakly interconnected._
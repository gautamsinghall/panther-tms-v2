# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 509 files · ~901,248 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5991 nodes · 26821 edges · 198 communities (109 shown, 89 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3696 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e84252c6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- test_own_company_vehicle_full_workflow_and_reports
- SeriesMaster
- ai/router.py
- trip_service.py
- test_preloaded_locations_global.py
- settings/service.py
- misc/service.py
- test_ai_phase3_lr_creation.py
- Tenant
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- User
- profile/service.py
- TestFASTagTracking
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- transport/router.py
- accounts/schemas.py
- ForbiddenException
- typing
- general/schemas.py
- formatCurrency
- internal_wa/router.py
- general/service.py
- tenant_db/models.py
- home/service.py
- fleet/service.py
- test_own_company_vehicle_full_workflow_and_reports
- create_purchase_bill
- transport/schemas.py
- LedgerEntry
- fleet/schemas.py
- package.json
- fleet/router.py
- accounts/service.py
- fastag-import-workspace.tsx
- rag.py
- consignment-360/page.tsx
- fastag_expense_service.py
- AsyncSession
- _run_safe
- Job
- test_company_bank_accounts_comprehensive_lifecycle
- Button
- normal-purchase/page.tsx
- get_user_context
- ensure_record_office_access
- statements/service.py
- FreightTigerClient
- einvoicing/service.py
- transport-invoice/page.tsx
- EmailSetting
- delete_fastag_trip_endpoint
- .__init__
- log_user_activity
- parser.py
- e2e_session
- fastag_import/service.py
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- typing
- build_user_navigation
- accounting.py
- Client Component Flow (2)
- fastag_import/schemas.py
- Client Component Flow (3)
- test_ai_phase4_job_and_challan.py
- cn
- settings/roles/page.tsx
- test_clean_hq_provisioning_and_no_null_rows
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- hire-challan/page.tsx
- gps-tracking-map.tsx
- apiClient
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- lr-register/page.tsx
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- email_service.py
- state-select.tsx
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- update_email_settings
- Docker Compose.Yml Component Flow (8)
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- get_permissions_schema
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- create_series_category
- test_ai_perfect_tms_enhancements.py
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
- journal-voucher/page.tsx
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
- hc-register/page.tsx
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- reports.py
- route-lanes-selector.tsx
- Voucher
- test_live_api.py
- Any
- test_activity_audit_log_system.py
- matcher.py
- AsyncSession
- get_voucher_by_id

## God Nodes (most connected - your core abstractions)
1. `User` - 753 edges
2. `Branch` - 707 edges
3. `Tenant` - 285 edges
4. `apiClient()` - 243 edges
5. `PageHeader()` - 228 edges
6. `resolve_office_scope()` - 218 edges
7. `react` - 212 edges
8. `AppException` - 207 edges
9. `Button` - 185 edges
10. `ensure_record_office_access()` - 174 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `test_general_invoice_void_protection_and_reversal()` --uses--> `ReceiptAgainstInvoiceCreate`  [INFERRED]
  backend/tests/test_general_invoice_voucher_e2e.py → backend/app/modules/accounts/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (198 total, 89 thin omitted)

### Community 0 - "react"
Cohesion: 0.03
Nodes (101): BillingClientItem, LedgerEntry, VoucherRecord, BillAllocationDetail, DaybookEntry, DaybookResponse, LedgerEntryDetail, VoucherDetail (+93 more)

### Community 1 - "test_own_company_vehicle_full_workflow_and_reports"
Cohesion: 0.18
Nodes (17): CompanyVehicleCreate, DriverCreate, OwnTruckChallanCloseRequest, OwnTruckChallanCreate, _allocate_otc_number(), close_lr_workflow(), close_own_truck_challan(), create_company_vehicle() (+9 more)

### Community 2 - "SeriesMaster"
Cohesion: 0.03
Nodes (77): _csv_response(), list_consignees(), list_consigners(), list_locations(), allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token() (+69 more)

### Community 3 - "ai/router.py"
Cohesion: 0.03
Nodes (105): get_user_assigned_office_ids(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_job_cancel_intent(), is_lr_booking_intent() (+97 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (53): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+45 more)

### Community 5 - "test_preloaded_locations_global.py"
Cohesion: 0.43
Nodes (4): resolve_or_create_job_location(), search_locations(), list_locations_page(), test_preloaded_locations_constant_across_branches_and_normalized()

### Community 6 - "settings/service.py"
Cohesion: 0.09
Nodes (28): delete_role(), delete_series_category(), delete_staff_recipient(), update_staff_recipient(), create_staff_recipient(), delete_existing_role(), delete_series_category(), delete_staff_recipient() (+20 more)

### Community 7 - "misc/service.py"
Cohesion: 0.05
Nodes (114): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+106 more)

### Community 8 - "test_ai_phase3_lr_creation.py"
Cohesion: 0.04
Nodes (48): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_valid_location_name(), is_valid_party_name() (+40 more)

### Community 9 - "Tenant"
Cohesion: 0.05
Nodes (60): Entitlement, Plan, Tenant, get_authorized_navigation_catalog(), call_llm(), classify_operational_intent(), execute_lr_tool(), execute_tracking_tool() (+52 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.10
Nodes (40): ArrivalRegisterRow, HireChallanRegisterRow, InvoiceRegisterRow, LRClientWiseRecord, LRClientWiseRow, LRRegisterRow, OTCRegisterRow, PendingHCRow (+32 more)

### Community 11 - "reports/service.py"
Cohesion: 0.06
Nodes (77): get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status(), get_profit_and_loss(), get_purchase_register() (+69 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.04
Nodes (67): check_entitlement_limit(), create_ath_payment(), create_bth_payment(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint(), create_general_invoice_payment(), create_invoice_payment() (+59 more)

### Community 13 - "User"
Cohesion: 0.07
Nodes (74): resolve_office_scope(), clear_chat_session(), discard_active_lr_draft(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response() (+66 more)

### Community 14 - "profile/service.py"
Cohesion: 0.13
Nodes (35): sanitize_ft_base_url(), ApiCenterSettingResponse, TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch() (+27 more)

### Community 15 - "TestFASTagTracking"
Cohesion: 0.07
Nodes (12): clean_vehicle_number(), FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), fetch_all_wheelseye_vehicles(), get_company_vehicles_set(), get_trip_details_from_db() (+4 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (7): get_adaequare_client(), get_gst_pan_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (6): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem

### Community 18 - "transport/service.py"
Cohesion: 0.04
Nodes (82): AppException, normalize_and_resolve_route_lanes(), LoadingSlipCreate, MarketVehicleCreate, add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), _calculate_loading_slip_total(), cancel_own_truck_challan() (+74 more)

### Community 19 - "auth/router.py"
Cohesion: 0.15
Nodes (24): get_me(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse, TokenResponse, UserAuthSummary (+16 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (107): resolve_write_office_id(), cached_tenant_call(), ResourceNotFoundException, add_sim_trip_comment(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response() (+99 more)

### Community 21 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (52): reverse_journal_voucher_endpoint(), ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CategoryOverviewStat (+44 more)

### Community 22 - "ForbiddenException"
Cohesion: 0.25
Nodes (18): get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), _check_permission(), ForbiddenException, require_accounts_permission() (+10 more)

### Community 23 - "typing"
Cohesion: 0.03
Nodes (72): get_current_company_admin(), get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), login(), logout(), PlatformAdmin (+64 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (51): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+43 more)

### Community 25 - "formatCurrency"
Cohesion: 0.04
Nodes (99): CreditDebitNotesPage(), CompanyVehicleOption, FastagLedgerPage(), GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption (+91 more)

### Community 26 - "internal_wa/router.py"
Cohesion: 0.15
Nodes (16): UnauthorizedException, _decode_wa_service_jwt(), _extract_service_token(), get_wa_acting_office(), get_wa_acting_user(), get_wa_public_base_url(), get_wa_service_secret(), is_allowed_wa_callback() (+8 more)

### Community 27 - "general/service.py"
Cohesion: 0.07
Nodes (65): _assign_billing_clients(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+57 more)

### Community 28 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (69): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_or_create_party_account(), list_company_vehicle_ledgers(), list_vehicle_fastag_ledgers(), _serialize_fastag_ledger_item() (+61 more)

### Community 29 - "home/service.py"
Cohesion: 0.06
Nodes (52): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+44 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.09
Nodes (29): fy_date_bounds(), normalize_financial_year(), RepairServiceCreate, RepairServiceUpdate, TyreCreate, VehicleHealthUpdate, create_service(), create_tyre() (+21 more)

### Community 31 - "test_own_company_vehicle_full_workflow_and_reports"
Cohesion: 0.14
Nodes (13): _build_search_variants(), compute_otc_closure_diagnostics(), compute_otc_closure_diagnostics_batch(), _compute_otc_diag_from_rows(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name() (+5 more)

### Community 32 - "create_purchase_bill"
Cohesion: 0.13
Nodes (19): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, create_purchase_bill(), test_driver_advance_is_current_asset_not_immediate_expense(), test_get_open_bills_for_vendor(), test_hire_challan_transporter_settlement() (+11 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.05
Nodes (70): RouteLaneItem, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse (+62 more)

### Community 34 - "LedgerEntry"
Cohesion: 0.07
Nodes (37): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_contra_voucher(), create_journal_voucher(), generate_voucher_number(), get_account_by_code() (+29 more)

### Community 35 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (45): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput (+37 more)

### Community 36 - "package.json"
Cohesion: 0.06
Nodes (42): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, framer-motion@^13.4.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10 (+34 more)

### Community 37 - "fleet/router.py"
Cohesion: 0.09
Nodes (47): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), delete_document() (+39 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.05
Nodes (51): VoucherCreate, _assert_voucher_balanced(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state(), create_ath_payment(), create_bth_payment(), create_payment_against_purchase() (+43 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.12
Nodes (37): get_monthly_pnl(), ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate (+29 more)

### Community 40 - "rag.py"
Cohesion: 0.12
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (124): getSelectionStorageKey(), UserActivityLogPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem (+116 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (18): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+10 more)

### Community 43 - "AsyncSession"
Cohesion: 0.17
Nodes (18): check_series(), create_series_master(), create_staff_recipient(), get_activity_filters(), get_activity_stats(), get_email_settings(), get_manual_series_ranges(), import_default_series_template() (+10 more)

### Community 44 - "_run_safe"
Cohesion: 0.17
Nodes (20): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+12 more)

### Community 45 - "Job"
Cohesion: 0.08
Nodes (33): JobCreate, JobUpdate, LRCreate, LRUpdate, create_job(), create_lr(), get_all_jobs(), _serialize_lr_invoice_items() (+25 more)

### Community 46 - "test_company_bank_accounts_comprehensive_lifecycle"
Cohesion: 0.16
Nodes (14): create_company_bank_account(), set_default_company_bank_account(), toggle_company_bank_account_status(), CompanyBankAccountCreate, CompanyBankAccountResponse, create_company_bank_account(), get_company_bank_account(), lookup_ifsc() (+6 more)

### Community 47 - "Button"
Cohesion: 0.03
Nodes (136): AccountsOverviewPage(), VoucherRecord, ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage() (+128 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (57): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+49 more)

### Community 49 - "get_user_context"
Cohesion: 0.18
Nodes (9): get_driver_own_trips(), get_loading_slips_by_date(), get_lr_count(), get_pending_pods(), get_user_context(), list_tenant_users_for_linking(), list_tenants_for_wa_admin(), _serialize_offices() (+1 more)

### Community 50 - "ensure_record_office_access"
Cohesion: 0.10
Nodes (56): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+48 more)

### Community 51 - "statements/service.py"
Cohesion: 0.08
Nodes (54): derive_financial_year(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_opening_balance_details(), get_or_create_fy_config() (+46 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.06
Nodes (10): resolve_freight_tiger_token(), detect_telecom_operator(), FreightTigerClient, check_and_deduct_sim_credit(), check_sim_wallet_balance(), close_sim_trip(), create_sim_trip(), SimWalletTransaction (+2 more)

### Community 53 - "einvoicing/service.py"
Cohesion: 0.09
Nodes (15): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, cancel_irn(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse (+7 more)

### Community 54 - "transport-invoice/page.tsx"
Cohesion: 0.08
Nodes (29): BillAllocationItem, BillingClientRecord, BranchRecord, ChargeHeadRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord (+21 more)

### Community 55 - "EmailSetting"
Cohesion: 0.19
Nodes (6): get_email(), update_email(), EmailSettingUpdate, get_email_setting(), update_email_setting(), EmailSetting

### Community 56 - "delete_fastag_trip_endpoint"
Cohesion: 0.14
Nodes (9): delete_arrival_report(), delete_company_vehicle(), delete_driver(), delete_fastag_trip_endpoint(), delete_hire_challan(), delete_loading_slip(), delete_lr(), delete_market_vehicle() (+1 more)

### Community 58 - ".__init__"
Cohesion: 0.18
Nodes (4): DuplicateResourceException, InternalServerException, RateLimitException, ValidationException

### Community 59 - "log_user_activity"
Cohesion: 0.31
Nodes (9): delete_series_master(), update_admin_settings(), update_role(), update_series_category(), update_series_master(), update_user(), SeriesCategoryUpdate, log_user_activity() (+1 more)

### Community 60 - "parser.py"
Cohesion: 0.26
Nodes (17): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+9 more)

### Community 62 - "fastag_import/service.py"
Cohesion: 0.13
Nodes (23): StatementParseResult, _do(), _do(), _do(), _do(), _do(), _do(), _do() (+15 more)

### Community 63 - "Location"
Cohesion: 0.03
Nodes (77): _deserialize_auth_user(), _deser_role(), ChatMessage, ChatRequest, Consignee, Consigner, Location, MarketVehicle (+69 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "typing"
Cohesion: 0.04
Nodes (38): seed_plans_and_entitlements(), close_all_connections(), get_tenant_engine(), get_tenant_session_maker(), _pg_connect_args(), health_check(), lifespan(), normalize_tenant_locations_background() (+30 more)

### Community 68 - "accounting.py"
Cohesion: 0.21
Nodes (15): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts() (+7 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "fastag_import/schemas.py"
Cohesion: 0.27
Nodes (13): _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput (+5 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.03
Nodes (52): AIDraft, AIDraftStore, compute_canonical_hash(), normalize_val(), build_hc_preview_card(), handle_conversational_hc_booking(), normalize_vehicle_number(), parse_hc_entities_from_text() (+44 more)

### Community 73 - "cn"
Cohesion: 0.03
Nodes (95): LoginPage(), PlanOption, PLANS, SignupPage(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard() (+87 more)

### Community 74 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 75 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "hire-challan/page.tsx"
Cohesion: 0.03
Nodes (103): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+95 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.09
Nodes (25): metadata, RootLayout(), viewport, buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute() (+17 more)

### Community 80 - "apiClient"
Cohesion: 0.05
Nodes (146): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, GeneralInvoicePage(), BranchItem, IssuingOfficesPage(), EmployeeImprestPage() (+138 more)

### Community 83 - "lr-register/page.tsx"
Cohesion: 0.25
Nodes (9): AVAILABLE_COLUMNS, ColumnConfig, CustomerOption, formatDateDisplay(), formatLocation(), formatOfficeName(), getDefaultFinancialYearDates(), LRRegisterPage() (+1 more)

### Community 84 - "settings/router.py"
Cohesion: 0.13
Nodes (37): create_role(), create_user(), map_user_to_list_item(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem (+29 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "master-ledger-workspace.tsx"
Cohesion: 0.10
Nodes (22): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+14 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.25
Nodes (5): update_company(), CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "create_series_category"
Cohesion: 1.00
Nodes (3): create_series_category(), SeriesCategoryCreate, create_series_category()

### Community 104 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (40): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, build_system_prompt() (+32 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 143 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 178 - "hc-register/page.tsx"
Cohesion: 0.27
Nodes (8): AVAILABLE_COLUMNS, ColumnConfig, formatDateDisplay(), formatOfficeName(), getDefaultFinancialYearDates(), HCRegisterPage(), HireChallanRegisterRow, OwnerOption

### Community 182 - "reports.py"
Cohesion: 0.29
Nodes (5): get_account_net_dr_balance(), export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do()

### Community 184 - "route-lanes-selector.tsx"
Cohesion: 0.31
Nodes (7): formatLocationLabel(), LocationApiRow, RouteLanePayload, RouteLanesSelector(), RouteLanesSelectorProps, toSelectOption(), SearchableSelectOption

### Community 185 - "Voucher"
Cohesion: 0.07
Nodes (42): _as_utc_dt(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail(), get_generic_account_ledger_detail(), get_master_ledger_summary() (+34 more)

### Community 186 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 190 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "test_activity_audit_log_system.py"
Cohesion: 0.16
Nodes (13): build_readable_details(), get_activity_filters(), get_activity_stats(), query_activity_logs(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility() (+5 more)

### Community 196 - "matcher.py"
Cohesion: 0.27
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 200 - "AsyncSession"
Cohesion: 0.15
Nodes (16): change_user_password(), create_new_branch(), delete_branch_record(), get_company(), list_branches(), test_dl(), test_ewb(), test_gst() (+8 more)

### Community 216 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (34): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), create_receipt_voucher() (+26 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1942 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **89 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `User` to `test_own_company_vehicle_full_workflow_and_reports`, `SeriesMaster`, `ai/router.py`, `test_preloaded_locations_global.py`, `settings/service.py`, `misc/service.py`, `test_ai_phase3_lr_creation.py`, `Tenant`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `accounts/schemas.py`, `ForbiddenException`, `typing`, `general/schemas.py`, `internal_wa/router.py`, `tenant_db/models.py`, `home/service.py`, `create_purchase_bill`, `LedgerEntry`, `fleet/router.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `AsyncSession`, `_run_safe`, `Job`, `test_company_bank_accounts_comprehensive_lifecycle`, `get_user_context`, `ensure_record_office_access`, `einvoicing/service.py`, `EmailSetting`, `delete_fastag_trip_endpoint`, `Voucher`, `log_user_activity`, `e2e_session`, `Location`, `test_activity_audit_log_system.py`, `fastag_import/schemas.py`, `test_ai_phase4_job_and_challan.py`, `AsyncSession`, `test_clean_hq_provisioning_and_no_null_rows`, `settings/router.py`, `get_voucher_by_id`, `update_email_settings`, `test_company_nature.py`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.121) - this node is a cross-community bridge._
- **Are the 622 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 622 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.03016316015457278 - nodes in this community are weakly interconnected._
- **Why does `User` connect `User` to `SeriesMaster`, `ai/router.py`, `test_preloaded_locations_global.py`, `settings/service.py`, `misc/service.py`, `test_ai_phase3_lr_creation.py`, `Tenant`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `profile/service.py`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `accounts/schemas.py`, `ForbiddenException`, `typing`, `internal_wa/router.py`, `tenant_db/models.py`, `home/service.py`, `LedgerEntry`, `fleet/router.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `AsyncSession`, `_run_safe`, `Job`, `test_company_bank_accounts_comprehensive_lifecycle`, `get_user_context`, `ensure_record_office_access`, `statements/service.py`, `einvoicing/service.py`, `EmailSetting`, `delete_fastag_trip_endpoint`, `Voucher`, `log_user_activity`, `fastag_import/service.py`, `Location`, `test_activity_audit_log_system.py`, `accounting.py`, `fastag_import/schemas.py`, `test_ai_phase4_job_and_challan.py`, `AsyncSession`, `test_clean_hq_provisioning_and_no_null_rows`, `settings/router.py`, `update_email_settings`, `test_company_nature.py`, `get_permissions_schema`, `create_series_category`, `test_ai_perfect_tms_enhancements.py`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Are the 594 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 594 INFERRED edges - model-reasoned connections that need verification._
- **Should `SeriesMaster` be split into smaller, more focused modules?**
  _Cohesion score 0.03143930680162564 - nodes in this community are weakly interconnected._
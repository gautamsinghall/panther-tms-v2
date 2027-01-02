# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 509 files · ~902,581 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 6009 nodes · 27049 edges · 205 communities (118 shown, 87 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3891 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d68308d2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- test_ai_phase4_job_and_challan.py
- series_service.py
- test_market_and_own_vehicle_e2e.py
- trip_service.py
- ai/router.py
- general/service.py
- misc/service.py
- test_internal_wa_api.py
- User
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- test_series_activity_logs_isolated_to_target_branch
- profile/service.py
- Tenant
- GstPanClient
- field_validator
- transport/service.py
- typing
- transport/router.py
- test_general_invoice_voucher_e2e.py
- tenancy.py
- auth/dependencies.py
- general/schemas.py
- Job
- control/service.py
- classify_intent_and_entities
- fastag_import/router.py
- home/service.py
- fleet/service.py
- tools.py
- Vendor
- transport/schemas.py
- test_voucher_edit_e2e.py
- fleet/service.py
- package.json
- test_gps_tracking.py
- accounts/service.py
- TestFASTagTracking
- test_ai_perfect_tms_enhancements.py
- consignment-360/page.tsx
- fastag_expense_service.py
- tenant_db/models.py
- fastag_import/service.py
- post_import_batch
- dependencies
- stream_chat_with_copilot
- normal-purchase/page.tsx
- derive_financial_year
- Branch
- settings/service.py
- FreightTigerClient
- AsyncSession
- tenant_db/models.py
- cn
- AsyncSession
- einvoicing/service.py
- test_loading_slip.py
- fastag_import/schemas.py
- general-invoice/page.tsx
- GSPProviderInterface
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- transport/models.py
- parser.py
- account-dashboard/page.tsx
- Client Component Flow (2)
- balance-sheet/page.tsx
- Client Component Flow (3)
- knowledge.py
- journal-voucher/page.tsx
- PageHeader
- get_export_job_status
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- auth.ts
- gps-tracking-map.tsx
- apiClient
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- Any
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- theme-context.tsx
- test_transport_invoice_voucher_e2e.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- master-ledger-workspace.tsx
- Docker Compose.Yml Component Flow (7)
- daybook/page.tsx
- Docker Compose.Yml Component Flow (8)
- list_vendors
- Multi-Tenant Auth & Permissions (9)
- ensure_record_office_access
- email_service.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- state-select.tsx
- _populate_batch_from_parse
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
- trial-balance/page.tsx
- fastag-map.tsx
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
- cancel_irn
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- test_live_api.py
- get_issuer_account_wallet_summary
- GroupCompany
- toast-provider.tsx
- OutstandingDebtorsPage
- scripts
- test_master_duplicate_filters.py
- AIDraft
- UserOfficeAssignment
- SeriesMaster
- tailwindcss
- test_clean_hq_provisioning_and_no_null_rows
- hire-challan/page.tsx
- test_ai_copilot.py

## God Nodes (most connected - your core abstractions)
1. `User` - 753 edges
2. `Branch` - 717 edges
3. `Tenant` - 286 edges
4. `apiClient()` - 241 edges
5. `PageHeader()` - 226 edges
6. `resolve_office_scope()` - 218 edges
7. `AppException` - 213 edges
8. `react` - 211 edges
9. `Button` - 185 edges
10. `ensure_record_office_access()` - 173 edges

## Surprising Connections (you probably didn't know these)
- `Asset: airtel.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/airtel.svg → docs/prd.md
- `Asset: bsnl.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/bsnl.svg → docs/prd.md
- `Asset: jio.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/jio.svg → docs/prd.md
- `Asset: vi.svg` --references--> `Transport Operations Core Module`  [INFERRED]
  frontend/public/images/operators/vi.svg → docs/prd.md
- `test_email_gateway()` --uses--> `EmailTestRequest`  [INFERRED]
  backend/app/modules/settings/router.py → backend/app/modules/settings/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (205 total, 87 thin omitted)

### Community 0 - "react"
Cohesion: 0.04
Nodes (137): BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, CompanyNatureResponse, EInvoiceRecord, EmployeeRecord, defaultInitialValues (+129 more)

### Community 1 - "test_ai_phase4_job_and_challan.py"
Cohesion: 0.06
Nodes (25): QuotaExceededException, build_hc_preview_card(), handle_conversational_hc_booking(), parse_hc_entities_from_text(), build_job_preview_card(), handle_conversational_job_booking(), is_job_cancel_intent(), parse_job_entities_from_text() (+17 more)

### Community 2 - "series_service.py"
Cohesion: 0.13
Nodes (16): allocate_or_validate_voucher_number(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc() (+8 more)

### Community 3 - "test_market_and_own_vehicle_e2e.py"
Cohesion: 0.19
Nodes (18): BTHPaymentCreate, DriverCreate, HireChallanCreate, OwnTruckChallanCloseRequest, OwnTruckChallanCreate, _allocate_otc_number(), close_lr_workflow(), close_own_truck_challan() (+10 more)

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (55): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+47 more)

### Community 5 - "ai/router.py"
Cohesion: 0.05
Nodes (43): is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), is_instructional_job_inquiry(), is_job_booking_intent(), is_cancel_intent(), extract_claim_tokens(), find_ungrounded_claims() (+35 more)

### Community 6 - "general/service.py"
Cohesion: 0.09
Nodes (54): create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), create_vehicle_type(), delete_billing_client(), delete_consignee() (+46 more)

### Community 7 - "misc/service.py"
Cohesion: 0.07
Nodes (69): _load_accs(), AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse (+61 more)

### Community 8 - "test_internal_wa_api.py"
Cohesion: 0.05
Nodes (23): get_control_db(), _cors_headers_for_request(), register_error_handlers(), app_exception_handler(), general_exception_handler(), http_exception_handler(), validation_exception_handler(), test_fastag_expense_summary_filters_vehicle_date_and_office() (+15 more)

### Community 9 - "User"
Cohesion: 0.17
Nodes (41): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+33 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (35): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_otc_register(), get_pending_hc(), get_pending_otc() (+27 more)

### Community 11 - "reports/service.py"
Cohesion: 0.09
Nodes (55): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse (+47 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (70): create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint(), create_general_invoice_endpoint(), create_general_invoice_payment(), create_invoice_payment() (+62 more)

### Community 13 - "test_series_activity_logs_isolated_to_target_branch"
Cohesion: 0.33
Nodes (7): test_activity_logging_records_exact_details(), test_all_issuing_offices_view_for_company_admin(), test_log_activity_sanitizes_zero_and_invalid_offices(), test_log_activity_with_complex_json_and_model_preservation(), test_lr_creation_activity_with_or_without_current_office(), test_multi_module_mutation_activity_logging(), test_series_activity_logs_isolated_to_target_branch()

### Community 14 - "profile/service.py"
Cohesion: 0.06
Nodes (78): get_current_company_admin(), resolve_freight_tiger_token(), sanitize_ft_base_url(), get_gst_pan_client(), ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse (+70 more)

### Community 15 - "Tenant"
Cohesion: 0.03
Nodes (77): Tenant, AIDraft, AIDraftStore, normalize_vehicle_number(), validate_and_update_hc_draft(), handle_conversational_lr_booking(), validate_and_update_draft(), validate_eway_bill_number() (+69 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.08
Nodes (7): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 18 - "transport/service.py"
Cohesion: 0.05
Nodes (74): AppException, clean_vehicle_number(), add_sim_trip_comment(), auto_sync_all_in_transit_fastag(), _build_search_variants(), cancel_own_truck_challan(), check_and_deduct_fastag_credit(), compute_otc_closure_diagnostics() (+66 more)

### Community 19 - "typing"
Cohesion: 0.02
Nodes (56): compute_canonical_hash(), normalize_val(), resolve_or_create_job_location(), resolve_or_create_job_party(), validate_and_update_job_draft(), clean_party_name(), extract_booking_entities_via_llm(), is_grounded_in_text() (+48 more)

### Community 20 - "transport/router.py"
Cohesion: 0.03
Nodes (113): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_job_response(), _build_loading_slip_response(), _build_lr_response() (+105 more)

### Community 21 - "test_general_invoice_voucher_e2e.py"
Cohesion: 0.07
Nodes (39): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, VoidVoucherRequest, create_credit_debit_note(), create_general_invoice() (+31 more)

### Community 22 - "tenancy.py"
Cohesion: 0.11
Nodes (12): DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, TenantInactiveException, TenantNotFoundException, ValidationException, get_tenant_by_company_code() (+4 more)

### Community 23 - "auth/dependencies.py"
Cohesion: 0.07
Nodes (44): get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission(), _check_any(), _check_permission(), build_user_navigation(), ForbiddenException (+36 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (39): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeUpdate, ConsignerUpdate, GroupCompanyCreate (+31 more)

### Community 25 - "Job"
Cohesion: 0.09
Nodes (25): list_consignees(), list_consigners(), generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _parse_date(), _resolve_or_create_location() (+17 more)

### Community 26 - "control/service.py"
Cohesion: 0.05
Nodes (49): PlatformAdmin, WebhookEvent, create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete() (+41 more)

### Community 27 - "classify_intent_and_entities"
Cohesion: 0.06
Nodes (23): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+15 more)

### Community 28 - "fastag_import/router.py"
Cohesion: 0.15
Nodes (19): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), _do() (+11 more)

### Community 29 - "home/service.py"
Cohesion: 0.07
Nodes (50): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+42 more)

### Community 30 - "fleet/service.py"
Cohesion: 0.09
Nodes (35): create_document(), update_document(), update_service(), update_tyre(), RepairServiceCreate, RepairServiceUpdate, TyreCreate, TyreUpdate (+27 more)

### Community 31 - "tools.py"
Cohesion: 0.07
Nodes (35): build_add_vehicle_driver_response(), discard_active_lr_draft(), get_active_lr_draft(), get_lr_guide_response(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_client_tool() (+27 more)

### Community 32 - "Vendor"
Cohesion: 0.10
Nodes (23): PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, create_purchase_bill(), e2e_session(), test_driver_advance_is_current_asset_not_immediate_expense() (+15 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.08
Nodes (46): RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, Consignment360Response, Consignment360SearchResult, DriverBase, DriverResponse (+38 more)

### Community 34 - "test_voucher_edit_e2e.py"
Cohesion: 0.05
Nodes (70): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem, CompanyBankAccountBase (+62 more)

### Community 35 - "fleet/service.py"
Cohesion: 0.07
Nodes (48): CompanyVehicleAccountingCreate, CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate (+40 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "test_gps_tracking.py"
Cohesion: 0.13
Nodes (16): GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSVehicleItem, extract_location_text(), fetch_all_wheelseye_vehicles(), format_wheelseye_vehicle() (+8 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.05
Nodes (75): CompanyBankAccountCreate, CompanyBankAccountResponse, VoucherCreate, _assert_voucher_balanced(), calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), _compute_bank_clearance_state() (+67 more)

### Community 39 - "TestFASTagTracking"
Cohesion: 0.08
Nodes (16): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagWalletResponse, FastagWalletTransactionItem, get_fastag_wallet_info(), FastagConfigResponse (+8 more)

### Community 40 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.07
Nodes (14): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_bilingual_glossary_enrichment(), test_frontend_pages_knowledge_chunks() (+6 more)

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (153): getSelectionStorageKey(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage, SuggestionItem, JobsPage() (+145 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.23
Nodes (15): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+7 more)

### Community 43 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (94): _as_utc_dt(), create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail() (+86 more)

### Community 44 - "fastag_import/service.py"
Cohesion: 0.22
Nodes (12): _do(), _do(), FastagIssuerAccountResponse, create_issuer_account(), ensure_builtin_profiles(), get_issuer_account_response(), get_or_create_default_issuer_account(), list_issuer_accounts() (+4 more)

### Community 45 - "post_import_batch"
Cohesion: 0.17
Nodes (15): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), _get_core_ledger_accounts(), post_import_batch(), recompute_batch_review_counts() (+7 more)

### Community 46 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 47 - "stream_chat_with_copilot"
Cohesion: 0.11
Nodes (9): get_user_assigned_office_ids(), _check_restricted_module_before_rag(), get_blocked_delete_message(), get_bulk_pii_refusal_message(), _guard_ai_security_policy(), log_blocked_rbac_attempt(), stream_chat_with_copilot(), event_generator() (+1 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.04
Nodes (59): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+51 more)

### Community 49 - "derive_financial_year"
Cohesion: 0.07
Nodes (61): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), get_company_vehicle_accounting_summary(), get_trip_profitability_report(), bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category() (+53 more)

### Community 50 - "Branch"
Cohesion: 0.08
Nodes (67): check_entitlement_limit(), ensure_record_office_access(), resolve_write_office_id(), delete_document(), delete_fastag_expense(), delete_trip_expense(), delete_tyre(), create_billing_client() (+59 more)

### Community 51 - "settings/service.py"
Cohesion: 0.10
Nodes (28): _auto_provision_automatic_series(), replace_hq_prefix(), replace_hq_series_name(), resolve_series_branch_code(), create_new_user(), create_series_category(), create_staff_recipient(), delete_existing_role() (+20 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.10
Nodes (9): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, close_sim_trip(), create_sim_trip(), TestSimOperatorAndRealData (+1 more)

### Community 54 - "AsyncSession"
Cohesion: 0.07
Nodes (60): resolve_office_scope(), cached_tenant_call(), change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter() (+52 more)

### Community 55 - "tenant_db/models.py"
Cohesion: 0.03
Nodes (74): _deserialize_auth_user(), _deser_role(), get_current_office(), get_current_user(), require_permission(), _serialize_auth_user(), Entitlement, get_account_net_dr_balance() (+66 more)

### Community 56 - "cn"
Cohesion: 0.03
Nodes (92): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, ActivityLog (+84 more)

### Community 57 - "AsyncSession"
Cohesion: 0.11
Nodes (29): check_series(), create_series_category(), create_series_master(), create_staff_recipient(), create_user(), delete_role(), delete_series_category(), delete_series_master() (+21 more)

### Community 58 - "einvoicing/service.py"
Cohesion: 0.16
Nodes (14): get_gsp_provider(), cancel_irn(), get_taxpayer_details(), CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+6 more)

### Community 59 - "test_loading_slip.py"
Cohesion: 0.18
Nodes (11): LoadingSlipCreate, _calculate_loading_slip_total(), check_and_deduct_sim_credit(), check_sim_wallet_balance(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations() (+3 more)

### Community 60 - "fastag_import/schemas.py"
Cohesion: 0.18
Nodes (16): undo_import_batch(), _do(), FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse (+8 more)

### Community 61 - "general-invoice/page.tsx"
Cohesion: 0.05
Nodes (48): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+40 more)

### Community 63 - "ChatMessage"
Cohesion: 0.05
Nodes (50): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), chat_with_copilot(), filter_nav_suggestions(), _log_ai_turn(), ChatMessage (+42 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "transport/models.py"
Cohesion: 0.09
Nodes (13): parse_iso_or_utc(), simulate_sim_consent(), sync_all_active_sim_trips(), sync_sim_trip(), HireChallanStatus, PODCondition, PODVerificationStatus, SIMConsentStatus (+5 more)

### Community 67 - "parser.py"
Cohesion: 0.26
Nodes (19): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+11 more)

### Community 68 - "account-dashboard/page.tsx"
Cohesion: 0.15
Nodes (15): AccountDashboardPage(), compact, Dashboard, Details(), monthLabel, Overview(), ratio(), Trend() (+7 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.12
Nodes (8): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope(), test_verify_rc_respects_explicit_failure_and_electric_norms()

### Community 72 - "knowledge.py"
Cohesion: 0.11
Nodes (13): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+5 more)

### Community 73 - "journal-voucher/page.tsx"
Cohesion: 0.20
Nodes (8): AccountItem, AdjustmentTypeMeta, Branch, DEFAULT_ADJUSTMENT_TYPES, JournalLineForm, LedgerEntryItem, numberToWords(), VoucherRecord

### Community 74 - "PageHeader"
Cohesion: 0.03
Nodes (172): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, FastagLedgerPage(), JournalVouchersPage(), AccountsOverviewPage(), VoucherRecord (+164 more)

### Community 75 - "get_export_job_status"
Cohesion: 0.29
Nodes (5): download_export_file(), get_export_job_status(), _verify_export_job_access(), get_redis_client(), test_real_redis_noeviction_policy()

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "auth.ts"
Cohesion: 0.03
Nodes (100): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES (+92 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "apiClient"
Cohesion: 0.06
Nodes (86): CreditDebitNotesPage(), GeneralInvoicePage(), ProformaInvoicePage(), IssuingOfficesPage(), loadData(), EmployeeMasterPage(), BillingClientPage(), ConsigneePage() (+78 more)

### Community 83 - "Any"
Cohesion: 0.16
Nodes (7): ConsigneeBase, ConsigneeResponse, ConsignerBase, ConsignerResponse, VendorBase, VendorCreate, VendorResponse

### Community 84 - "settings/router.py"
Cohesion: 0.10
Nodes (44): get_permissions_schema(), create_role(), list_roles(), map_user_to_list_item(), update_email_settings(), update_role(), update_series_category(), update_staff_recipient() (+36 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 88 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.22
Nodes (11): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_transport_invoice_from_lr(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split(), test_transport_invoice_routes_tariff_fields_via_charge_head_accounts() (+3 more)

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

### Community 95 - "daybook/page.tsx"
Cohesion: 0.18
Nodes (8): BillAllocationDetail, DaybookEntry, DaybookReportPage(), DaybookResponse, getVoucherSourceRoute(), LedgerEntryDetail, VoucherDetail, VoucherItemDetail

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "list_vendors"
Cohesion: 0.14
Nodes (15): create_billing_client(), create_consignee(), create_consigner(), create_vendor(), _ensure_unique_party(), get_consignee(), normalize_and_resolve_route_lanes(), update_consignee() (+7 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "ensure_record_office_access"
Cohesion: 0.10
Nodes (51): create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response(), export_driver_ledger_csv() (+43 more)

### Community 100 - "email_service.py"
Cohesion: 0.21
Nodes (3): build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 104 - "_populate_batch_from_parse"
Cohesion: 0.16
Nodes (10): match_batch_rows(), _do(), _do(), _do(), _do(), FastagImportBatchResponse, apply_mapping_and_reparse(), _populate_batch_from_parse() (+2 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 143 - "fastag-map.tsx"
Cohesion: 0.25
Nodes (8): computePathDistanceKm(), FastagMapProps, geocodeCache, getHaversineDistanceKm(), MARKER_COLORS, roadRouteCache, TollCheckpoint, TripRouteData

### Community 178 - "cancel_irn"
Cohesion: 0.43
Nodes (4): generate_irn(), get_einvoice(), list_irns(), map_einvoice_response()

### Community 181 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 182 - "get_issuer_account_wallet_summary"
Cohesion: 0.36
Nodes (4): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do()

### Community 183 - "GroupCompany"
Cohesion: 0.33
Nodes (4): _assign_billing_clients(), create_group_company(), list_group_companies(), GroupCompany

### Community 184 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 186 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 187 - "test_master_duplicate_filters.py"
Cohesion: 0.16
Nodes (16): ConsigneeCreate, ConsignerCreate, CompanyVehicleCreate, CompanyVehicleUpdate, MarketVehicleCreate, MarketVehicleUpdate, create_company_vehicle(), create_market_vehicle() (+8 more)

### Community 190 - "AIDraft"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 191 - "UserOfficeAssignment"
Cohesion: 0.08
Nodes (44): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+36 more)

### Community 194 - "SeriesMaster"
Cohesion: 0.10
Nodes (23): SeriesMasterCreate, SeriesMasterUpdate, initialize_all_standard_series(), create_series_master(), delete_series_master(), update_series_master(), SeriesMaster, test_session() (+15 more)

### Community 196 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 197 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 206 - "hire-challan/page.tsx"
Cohesion: 0.07
Nodes (26): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+18 more)

### Community 208 - "test_ai_copilot.py"
Cohesion: 0.04
Nodes (61): Plan, classify_operational_intent(), execute_branch_tool(), execute_consigner_consignee_tool(), execute_einvoice_tool(), execute_eway_bill_tool(), execute_fleet_maintenance_tool(), execute_hire_challan_tool() (+53 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1949 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **87 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `test_ai_phase4_job_and_challan.py`, `ai/router.py`, `test_internal_wa_api.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `test_series_activity_logs_isolated_to_target_branch`, `profile/service.py`, `Tenant`, `typing`, `transport/router.py`, `auth/dependencies.py`, `Job`, `control/service.py`, `fastag_import/router.py`, `home/service.py`, `fleet/service.py`, `tools.py`, `test_voucher_edit_e2e.py`, `accounts/service.py`, `test_ai_perfect_tms_enhancements.py`, `tenant_db/models.py`, `fastag_import/service.py`, `post_import_batch`, `stream_chat_with_copilot`, `derive_financial_year`, `Branch`, `cancel_irn`, `settings/service.py`, `AsyncSession`, `tenant_db/models.py`, `AsyncSession`, `einvoicing/service.py`, `test_master_duplicate_filters.py`, `fastag_import/schemas.py`, `ChatMessage`, `UserOfficeAssignment`, `parser.py`, `test_clean_hq_provisioning_and_no_null_rows`, `get_export_job_status`, `test_ai_copilot.py`, `settings/router.py`, `ensure_record_office_access`, `_populate_batch_from_parse`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 623 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 623 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.040229885057471264 - nodes in this community are weakly interconnected._
- **Why does `Branch` connect `accounts/router.py` to `test_ai_phase4_job_and_challan.py`, `series_service.py`, `test_market_and_own_vehicle_e2e.py`, `ai/router.py`, `misc/service.py`, `test_internal_wa_api.py`, `User`, `transport_reports/service.py`, `reports/service.py`, `profile/service.py`, `Tenant`, `transport/service.py`, `typing`, `transport/router.py`, `test_general_invoice_voucher_e2e.py`, `auth/dependencies.py`, `Job`, `control/service.py`, `fastag_import/router.py`, `home/service.py`, `fleet/service.py`, `tools.py`, `Vendor`, `test_voucher_edit_e2e.py`, `fleet/service.py`, `accounts/service.py`, `TestFASTagTracking`, `test_ai_perfect_tms_enhancements.py`, `tenant_db/models.py`, `stream_chat_with_copilot`, `Branch`, `cancel_irn`, `settings/service.py`, `AsyncSession`, `tenant_db/models.py`, `AsyncSession`, `einvoicing/service.py`, `test_loading_slip.py`, `test_master_duplicate_filters.py`, `fastag_import/schemas.py`, `ChatMessage`, `UserOfficeAssignment`, `SeriesMaster`, `test_clean_hq_provisioning_and_no_null_rows`, `Client Component Flow (3)`, `get_export_job_status`, `test_ai_copilot.py`, `settings/router.py`, `test_transport_invoice_voucher_e2e.py`, `ensure_record_office_access`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 603 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 603 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_ai_phase4_job_and_challan.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06386066763425254 - nodes in this community are weakly interconnected._
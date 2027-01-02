# Graph Report - panther-tms-v2  (2027-01-02)

## Corpus Check
- 509 files · ~901,477 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5985 nodes · 26816 edges · 210 communities (122 shown, 88 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 3797 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8c940666`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- react
- test_voucher_edit_e2e.py
- series_service.py
- tools.py
- trip_service.py
- database.py
- test_issuing_office_system.py
- lr_draft_service.py
- Tenant
- profile/router.py
- transport_reports/service.py
- reports/service.py
- accounts/router.py
- cached_tenant_call
- profile/service.py
- accounts/schemas.py
- GstPanClient
- field_validator
- transport/service.py
- auth/router.py
- transport/router.py
- fleet/service.py
- settings/service.py
- typing
- general/schemas.py
- formatDate
- ai/router.py
- general/service.py
- Account
- home/service.py
- fleet/schemas.py
- otc-register/page.tsx
- control/router.py
- transport/schemas.py
- httpx
- fleet/router.py
- package.json
- test_ai_real_db_integration.py
- accounts/service.py
- fastag-import-workspace.tsx
- rag.py
- consignment-360/page.tsx
- fastag_expense_service.py
- test_ai_perfect_tms_enhancements.py
- _run_safe
- LR
- misc/service.py
- Button
- normal-purchase/page.tsx
- test_transport_invoice_voucher_e2e.py
- ensure_record_office_access
- statements/service.py
- FreightTigerClient
- test_ai_real_postgres_redis.py
- hire-challan/page.tsx
- dependencies
- settings/router.py
- test_clean_hq_provisioning_and_no_null_rows
- master-ledger-workspace.tsx
- TrialBalancePage
- parser.py
- tenant_db/models.py
- fastag_import/service.py
- Location
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- uuid
- AIDraft
- accounting.py
- Client Component Flow (2)
- fastag_import/schemas.py
- Client Component Flow (3)
- AIOperationIdempotency
- cn
- theme-context.tsx
- test_own_company_vehicle_full_workflow_and_reports
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- general-invoice/page.tsx
- gps-tracking-map.tsx
- apiClient
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- main.py
- settings/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- email_service.py
- auth.ts
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- control/service.py
- Docker Compose.Yml Component Flow (7)
- cancel_irn
- Docker Compose.Yml Component Flow (8)
- knowledge.py
- Multi-Tenant Auth & Permissions (9)
- test_company_nature.py
- statements/router.py
- Docker Compose.Yml Component Flow (9)
- Multi-Tenant Auth & Permissions (10)
- toast-provider.tsx
- test_branch_job_import.py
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
- AIDraftStore
- resolve_freight_tiger_token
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
- scripts
- Panther Logo Transparent.Png Component Flow
- Panther Tms Mobile Poster.Jpg Component Flow
- RedisDraftBackend
- get_issuer_account_wallet_summary
- tailwindcss
- StaffEmailRecipient
- lr-client-wise/page.tsx
- test_live_api.py
- control/schemas.py
- test_profile_and_notifications_resilience.py
- Any
- test_activity_audit_log_system.py
- matcher.py
- test_phase6_exit_criteria.py
- update_existing_user
- VehicleHealthRecord
- create_role
- update_email_settings
- CacheControlMiddleware
- test_vendor_and_vehicle_owner_multiple_route_lanes
- get_permissions_schema
- discard_active_lr_draft
- test_performance_optimizations.py
- GeneralInvoiceCreate

## God Nodes (most connected - your core abstractions)
1. `User` - 753 edges
2. `Branch` - 747 edges
3. `Tenant` - 285 edges
4. `apiClient()` - 243 edges
5. `PageHeader()` - 229 edges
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
- `test_purchase_and_voucher_schemas_support_selected_series_and_allocation()` --uses--> `ContraVoucherCreate`  [INFERRED]
  backend/tests/test_series_master_all_vouchers.py → backend/app/modules/accounts/schemas.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (210 total, 88 thin omitted)

### Community 0 - "react"
Cohesion: 0.04
Nodes (150): Branch, CompanyBankAccount, INDIAN_BANKS, BillingClientItem, LedgerEntry, VoucherRecord, CompanyNatureResponse, EInvoiceRecord (+142 more)

### Community 1 - "test_voucher_edit_e2e.py"
Cohesion: 0.07
Nodes (37): ContraVoucherCreate, JournalEntryLineCreate, JournalVoucherCreate, calculate_account_balance(), create_contra_voucher(), create_journal_voucher(), generate_voucher_number(), get_account_by_code() (+29 more)

### Community 2 - "series_service.py"
Cohesion: 0.07
Nodes (31): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), build_used_lookup(), canonical_series_token(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number() (+23 more)

### Community 3 - "tools.py"
Cohesion: 0.06
Nodes (48): get_user_assigned_office_ids(), build_add_vehicle_driver_response(), stream_chat_with_copilot(), NavigationSuggestion, StructuredCard, execute_accounting_tool(), execute_branch_tool(), execute_client_tool() (+40 more)

### Community 4 - "trip_service.py"
Cohesion: 0.10
Nodes (53): DriverSettlementResponse, Config, LinkedAdvanceSummaryItem, TripAdvanceResponse, Config, TripContextByHCResponse, TripContextFastagTrip, TripContextLROption (+45 more)

### Community 5 - "database.py"
Cohesion: 0.20
Nodes (9): get_control_db(), get_tenant_engine(), _pg_connect_args(), generate_tenant_id(), sanitize_company_code(), test_generate_tenant_id(), test_get_tenant_id_from_headers(), test_sanitize_company_code() (+1 more)

### Community 6 - "test_issuing_office_system.py"
Cohesion: 0.30
Nodes (13): get_all_lrs(), test_accounting_voucher_office_scoping(), test_api_tampering_and_cross_office_forbidden(), resolve_office(), test_cross_office_data_isolation(), test_legacy_data_coexistence(), test_lr_creation_office_scoping(), test_lr_print_master_data_resolution() (+5 more)

### Community 7 - "lr_draft_service.py"
Cohesion: 0.05
Nodes (29): clean_party_name(), extract_booking_entities_via_llm(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle(), is_valid_location_name(), is_valid_party_name() (+21 more)

### Community 8 - "Tenant"
Cohesion: 0.04
Nodes (78): Entitlement, Plan, PlatformAdmin, Tenant, get_authorized_navigation_catalog(), handle_conversational_lr_booking(), is_cancel_intent(), confirm_lr_draft() (+70 more)

### Community 9 - "profile/router.py"
Cohesion: 0.13
Nodes (33): change_user_password(), create_new_branch(), delete_branch_record(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email() (+25 more)

### Community 10 - "transport_reports/service.py"
Cohesion: 0.12
Nodes (35): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_otc_register(), get_pending_hc(), get_pending_otc() (+27 more)

### Community 11 - "reports/service.py"
Cohesion: 0.08
Nodes (57): AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconAccountOption, BankReconAuditItem, BankReconciliationResponse, BankReconClearRequest (+49 more)

### Community 12 - "accounts/router.py"
Cohesion: 0.05
Nodes (71): check_entitlement_limit(), resolve_office_scope(), resolve_write_office_id(), create_ath_payment(), create_bth_payment(), create_company_bank_account(), create_contra_voucher_endpoint(), create_credit_debit_note_endpoint() (+63 more)

### Community 13 - "cached_tenant_call"
Cohesion: 0.21
Nodes (19): cached_tenant_call(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+11 more)

### Community 14 - "profile/service.py"
Cohesion: 0.12
Nodes (35): get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch(), delete_branch(), _ensure_office_settings_and_coa() (+27 more)

### Community 15 - "accounts/schemas.py"
Cohesion: 0.08
Nodes (40): ATHPaymentCreate, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, CashAccountLedgerListItem, CategoryOverviewStat, CombinedMasterLedgerItem (+32 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "field_validator"
Cohesion: 0.07
Nodes (15): ArrivalReportBase, ArrivalReportCreate, LoadingSlipBase, LoadingSlipCreate, LoadingSlipUpdate, LRBase, LRInvoiceItem, _calculate_loading_slip_total() (+7 more)

### Community 18 - "transport/service.py"
Cohesion: 0.04
Nodes (95): AppException, clean_vehicle_number(), create_consignee(), create_consigner(), normalize_and_resolve_route_lanes(), MarketVehicleCreate, _allocate_otc_number(), auto_sync_all_in_transit_fastag() (+87 more)

### Community 19 - "auth/router.py"
Cohesion: 0.14
Nodes (25): get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest, TenantContextResponse (+17 more)

### Community 20 - "transport/router.py"
Cohesion: 0.04
Nodes (118): ResourceNotFoundException, generate_job_import_template(), generate_lr_import_template(), add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response() (+110 more)

### Community 21 - "fleet/service.py"
Cohesion: 0.07
Nodes (41): fy_date_bounds(), normalize_financial_year(), create_document(), create_tyre(), post_company_vehicle_accounting(), update_document(), update_service(), update_tyre() (+33 more)

### Community 22 - "settings/service.py"
Cohesion: 0.13
Nodes (21): replace_hq_prefix(), replace_hq_series_name(), create_new_user(), create_series_category(), delete_existing_role(), delete_series_category(), get_activity_filters_service(), get_activity_logs() (+13 more)

### Community 23 - "typing"
Cohesion: 0.03
Nodes (84): _deserialize_auth_user(), get_current_company_admin(), get_current_office(), get_current_user(), get_effective_role(), is_admin_user(), _matches_permission(), require_any_permission() (+76 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.06
Nodes (50): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+42 more)

### Community 25 - "formatDate"
Cohesion: 0.03
Nodes (61): CompanyVehicleOption, FastagLedgerPage(), GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem (+53 more)

### Community 26 - "ai/router.py"
Cohesion: 0.03
Nodes (72): build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text(), build_job_preview_card() (+64 more)

### Community 27 - "general/service.py"
Cohesion: 0.07
Nodes (64): _assign_billing_clients(), create_billing_client(), create_group_company(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit() (+56 more)

### Community 28 - "Account"
Cohesion: 0.05
Nodes (72): derive_financial_year(), _as_utc_dt(), create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), _extract_vendor_voucher_tds(), get_billing_client_ledger_detail() (+64 more)

### Community 29 - "home/service.py"
Cohesion: 0.06
Nodes (43): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+35 more)

### Community 30 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (43): CompanyVehicleAccountingSummary, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseLineInput, TripAdvanceBase (+35 more)

### Community 31 - "otc-register/page.tsx"
Cohesion: 0.24
Nodes (9): AVAILABLE_COLUMNS, ColumnConfig, formatOfficeName(), getDefaultFinancialYearDates(), OTCRegisterPage(), OTCRegisterRow, toOtcPrintRecord(), VehicleOption (+1 more)

### Community 32 - "control/router.py"
Cohesion: 0.25
Nodes (10): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+2 more)

### Community 33 - "transport/schemas.py"
Cohesion: 0.04
Nodes (74): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), RouteLaneItem, ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse (+66 more)

### Community 34 - "httpx"
Cohesion: 0.11
Nodes (16): _call_groq(), call_llm(), _call_nvidia(), _call_openai(), is_provider_configured(), _is_valid_key(), sanitize_ai_response(), _stream_groq() (+8 more)

### Community 35 - "fleet/router.py"
Cohesion: 0.09
Nodes (50): create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), _csv_response(), delete_document(), delete_fastag_expense() (+42 more)

### Community 36 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 37 - "test_ai_real_db_integration.py"
Cohesion: 0.09
Nodes (12): anonymize_system_context(), sanitize_chat_history_for_external_llm(), scrub_user_message_pii(), build_human_handoff_response(), filter_nav_suggestions(), _log_ai_turn(), test_gemini_structural_privacy_anonymization(), anyio_backend() (+4 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.04
Nodes (98): CompanyBankAccountResponse, CreditDebitNoteCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoucherCreate (+90 more)

### Community 39 - "fastag-import-workspace.tsx"
Cohesion: 0.11
Nodes (31): ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, BranchUpdate, ChangePasswordRequest, CompanySettingResponse (+23 more)

### Community 40 - "rag.py"
Cohesion: 0.11
Nodes (7): _dynamic_navigation_chunks(), KnowledgeChunk, PantherKnowledgeEngine, rewrite_followup_query(), sanitize_chunk_text(), _tms_knowledge_chunks(), test_rag_engine_retrieves_new_chunks()

### Community 41 - "consignment-360/page.tsx"
Cohesion: 0.03
Nodes (159): MonthlyPnLPage(), getSelectionStorageKey(), UserActivityLogPage(), Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage (+151 more)

### Community 42 - "fastag_expense_service.py"
Cohesion: 0.14
Nodes (21): create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_expense_summary(), list_fastag_expenses(), _resolve_trip_expense(), _serialize_fastag_expense() (+13 more)

### Community 43 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.04
Nodes (31): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+23 more)

### Community 44 - "_run_safe"
Cohesion: 0.18
Nodes (19): create_issuer_account(), discard_unposted_batch(), export_fastag_report(), get_fastag_reports_overview(), get_import_batch_detail(), list_fastag_audit_logs(), list_import_batches(), list_issuer_accounts() (+11 more)

### Community 45 - "LR"
Cohesion: 0.04
Nodes (71): _deser_role(), compute_canonical_hash(), validate_and_update_job_draft(), _build_job_response(), JobCreate, JobUpdate, LRCreate, LRUpdate (+63 more)

### Community 46 - "misc/service.py"
Cohesion: 0.05
Nodes (111): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+103 more)

### Community 47 - "Button"
Cohesion: 0.04
Nodes (77): ApiCenterData, DLApiPage(), TaxCounterData, TaxTransactionItem, ApiCenterData, EWayBillApiPage(), FastagApiPage(), FastagWalletData (+69 more)

### Community 48 - "normal-purchase/page.tsx"
Cohesion: 0.05
Nodes (56): ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry, numberToWords(), VoucherRecord, BillAllocationItem, BranchData (+48 more)

### Community 49 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.20
Nodes (12): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, VoidVoucherRequest, create_transport_invoice_from_lr(), test_gta_rcm_transport_invoice(), test_inter_state_transport_invoice_and_bill_wise_receipts(), test_intra_state_transport_invoice_fcm(), test_place_of_supply_uses_lr_origin_hub_state_and_decides_gst_split() (+4 more)

### Community 50 - "ensure_record_office_access"
Cohesion: 0.11
Nodes (58): ensure_record_office_access(), create_billing_client(), create_consignee(), create_consigner(), create_group_company(), create_industry(), create_load_type(), create_location() (+50 more)

### Community 51 - "statements/service.py"
Cohesion: 0.08
Nodes (55): bulk_save_opening_balances(), carry_forward_financial_year(), _classify_account_category(), export_opening_balance_csv(), get_fy_config(), get_opening_balance_details(), get_or_create_fy_config(), import_opening_balances() (+47 more)

### Community 52 - "FreightTigerClient"
Cohesion: 0.05
Nodes (21): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, add_sim_trip_comment(), check_and_deduct_sim_credit(), check_sim_wallet_balance() (+13 more)

### Community 53 - "test_ai_real_postgres_redis.py"
Cohesion: 0.11
Nodes (11): anyio_backend(), assert_strict_isolation_guards(), get_pg_url(), test_real_postgres_cross_tenant_isolation(), test_real_postgres_hire_challan_financial_precision(), test_real_postgres_job_creation(), test_real_postgres_lr_creation_and_series_numbering(), test_real_postgres_migration_idempotent_and_archival_rollback() (+3 more)

### Community 54 - "hire-challan/page.tsx"
Cohesion: 0.08
Nodes (28): FastagTrackingPage(), FastagTripSummary, LRSummary, BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem (+20 more)

### Community 55 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 56 - "settings/router.py"
Cohesion: 0.14
Nodes (23): check_series(), create_series_category(), create_series_master(), create_user(), delete_role(), delete_series_category(), delete_series_master(), get_activity_filters() (+15 more)

### Community 57 - "test_clean_hq_provisioning_and_no_null_rows"
Cohesion: 0.22
Nodes (6): _load_user(), test_api_isolation_idor_and_multi_office_rbac(), override_get_user(), test_clean_hq_provisioning_and_no_null_rows(), override_get_admin(), override_get_db()

### Community 58 - "master-ledger-workspace.tsx"
Cohesion: 0.10
Nodes (22): MasterLedgerPage(), HomeLedgerPage(), BillingClientLedgerItem, CashAccountLedgerItem, CategoryStat, COMBINED_CATEGORY_BADGE, CombinedLedgerApiItem, CompanyBankAccountLedgerItem (+14 more)

### Community 59 - "TrialBalancePage"
Cohesion: 0.40
Nodes (3): Balances(), GroupedBalance(), TrialBalancePage()

### Community 60 - "parser.py"
Cohesion: 0.24
Nodes (20): classify_fastag_row(), clean_cell_text(), compute_header_fingerprint(), _detect_header_row(), _extract_grid_from_csv(), _extract_grid_from_pdf(), _extract_grid_from_xls(), _extract_grid_from_xlsx() (+12 more)

### Community 61 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (50): BankStatementImport, BankStatementLine, BillingClient, Driver, FastagAuditLog, FastagImportRow, FastagReimbursementClaim, GroupNature (+42 more)

### Community 62 - "fastag_import/service.py"
Cohesion: 0.13
Nodes (22): _do(), _do(), _do(), _do(), _do(), _do(), _do(), _do() (+14 more)

### Community 63 - "Location"
Cohesion: 0.05
Nodes (47): chat_with_copilot(), get_active_lr_draft(), get_blocked_delete_message(), get_lr_guide_response(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling() (+39 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "uuid"
Cohesion: 0.06
Nodes (12): test_accounts_double_entry_reconciliation_and_void(), test_einvoicing_lifecycle_and_taxpayer_lookup(), test_free_plan_limits_and_feature_locks(), test_misc_accounting_masters_crud(), test_phase1_exit_criteria_e2e(), test_general_module_crud_masters(), test_rbac_custom_role_and_employee_restrictions(), test_phase2_end_to_end_exit_criteria() (+4 more)

### Community 67 - "AIDraft"
Cohesion: 0.11
Nodes (3): AIDraft, validate_and_update_hc_draft(), test_hire_challan_formula_equivalence()

### Community 68 - "accounting.py"
Cohesion: 0.17
Nodes (17): apply_review_decisions(), discard_import_batch(), _ensure_core_account(), ensure_shared_wallet_account(), _find_group_and_subgroup(), get_account_net_dr_balance(), _get_core_ledger_accounts(), post_import_batch() (+9 more)

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "fastag_import/schemas.py"
Cohesion: 0.15
Nodes (17): FastagImportRowDecision, FastagImportRowResponse, FastagIssuerAccountCreate, FastagIssuerAccountUpdate, FastagParserProfileMappingInput, FastagParserProfileResponse, FastagPdfDraftRowInput, FastagPdfDraftUploadRequest (+9 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.15
Nodes (9): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), _pick_rc_field(), RcClient, RCLookupResponse, test_verify_rc_parses_live_logitrack_response_array_camel_case(), test_verify_rc_parses_logitrack_success_data_envelope() (+1 more)

### Community 72 - "AIOperationIdempotency"
Cohesion: 0.19
Nodes (6): AIOperationIdempotency, test_concurrent_confirmation_lock_and_replay(), test_cross_tenant_and_cross_user_isolation(), test_fail_closed_when_idempotency_table_missing(), test_migration_idempotent_and_rollback(), test_safe_archival_rollback_preserves_records()

### Community 73 - "cn"
Cohesion: 0.02
Nodes (134): DashboardLayout(), WorkspaceCanvas(), ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ACTIONS (+126 more)

### Community 74 - "theme-context.tsx"
Cohesion: 0.20
Nodes (9): metadata, RootLayout(), viewport, Theme, ThemeContext, ThemeContextType, ThemeProvider(), ThemeToggleEvent (+1 more)

### Community 75 - "test_own_company_vehicle_full_workflow_and_reports"
Cohesion: 0.20
Nodes (10): DriverCreate, HireChallanCreate, OwnTruckChallanCreate, create_driver(), create_hire_challan(), test_manual_job_and_hc_creation_services_unaffected(), _assert_trial_balance_zero_diff(), test_market_vehicle_full_workflow_and_guards() (+2 more)

### Community 76 - "Docker Compose.Yml Component Flow"
Cohesion: 0.18
Nodes (14): interval, retries, test, timeout, healthcheck, command, container_name, healthcheck (+6 more)

### Community 77 - "AI Hire Challan Service (3)"
Cohesion: 0.14
Nodes (14): Glossary: FTL vs LTL / Part-Load Operations, Glossary: LR (Lorry Receipt), GR and Bilty, Glossary: Trip Manifest & Consignment List, Glossary: Proof of Delivery (POD) & ePOD, Glossary: POD vs Delivery Status Updates, Transport Core Chain (Job -> LR -> HireChallan -> Trip -> POD -> Invoice), Phase 2: Transport Module Core Operations, Phase 7: AI Knowledge Base Foundation (+6 more)

### Community 78 - "general-invoice/page.tsx"
Cohesion: 0.05
Nodes (42): BillAllocationRecord, CustomerOption, EligibleInvoice, LedgerEntry, NoteCategory, VendorOption, VoucherRecord, BillAllocationItem (+34 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "apiClient"
Cohesion: 0.04
Nodes (147): CompanyBankAccountsPage(), CreditDebitNotesPage(), GeneralInvoicePage(), JournalVouchersPage(), ProformaInvoicePage(), BranchItem, IssuingOfficesPage(), CancelIRNContent() (+139 more)

### Community 83 - "main.py"
Cohesion: 0.15
Nodes (9): TenantProvisionRequest, provision_tenant(), seed_plans_and_entitlements(), close_all_connections(), health_check(), lifespan(), root(), seed_demo() (+1 more)

### Community 84 - "settings/router.py"
Cohesion: 0.17
Nodes (27): map_user_to_list_item(), test_email_gateway(), ActivityFiltersResponse, ActivityOfficeOption, ActivityStatsResponse, ActivityUserOption, AdminSettingItem, AdminSettingResponse (+19 more)

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 88 - "auth.ts"
Cohesion: 0.04
Nodes (63): LoginPage(), PlanOption, PLANS, SignupPage(), FastagImportPage(), FastagImportPageInner(), VideoBackdrop(), VideoBackdropProps (+55 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "control/service.py"
Cohesion: 0.17
Nodes (12): WebhookEvent, SignupInitiateResponse, create_postgres_database(), _default_locations_seeded(), initialize_tenant_schema_and_admin(), initiate_signup(), _insert_missing_default_locations(), normalize_tenant_locations() (+4 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 95 - "cancel_irn"
Cohesion: 0.32
Nodes (6): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response()

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 97 - "knowledge.py"
Cohesion: 0.13
Nodes (12): build_system_prompt(), format_page_registry_entry(), get_page_registry_entry(), parse_page_context(), resolve_navigation_suggestions(), build_page_help_response(), get_greeting_response(), get_page_awareness_response() (+4 more)

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "test_company_nature.py"
Cohesion: 0.18
Nodes (4): CompanySettingUpdate, update_company_setting(), db_session(), test_company_nature_defaults_and_transport_locked()

### Community 100 - "statements/router.py"
Cohesion: 0.23
Nodes (14): carry_forward_opening_balances(), export_opening_balance_csv(), get_gst_input(), get_gst_output(), get_opening_balance_audits(), get_opening_balance_details(), get_os_creditor(), get_os_debtor() (+6 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 103 - "toast-provider.tsx"
Cohesion: 0.32
Nodes (7): ConfirmModalDialog(), ToastCard(), ToastProvider(), ConfirmModalOptions, ToastItem, framer-motion@^13.4.1, framer-motion

### Community 104 - "test_branch_job_import.py"
Cohesion: 0.23
Nodes (10): list_consignees(), list_consigners(), list_locations(), create_sample_excel(), test_db(), test_import_jobs_hq_vs_branch(), test_job_import_chronological_ordering_and_duplicates(), test_job_import_date_and_numeric_exceptions() (+2 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "AIDraftStore"
Cohesion: 0.13
Nodes (3): AIDraftStore, test_real_redis_draft_persistence_and_locking(), test_real_redis_multi_process_concurrency_lock()

### Community 143 - "resolve_freight_tiger_token"
Cohesion: 0.22
Nodes (10): resolve_freight_tiger_token(), sanitize_ft_base_url(), ApiCenterSettingResponse, ApiCenterSettingUpdate, WheelsEyeTestRequest, WheelsEyeTestResponse, get_api_center_setting(), test_wheelseye_connection() (+2 more)

### Community 178 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 182 - "get_issuer_account_wallet_summary"
Cohesion: 0.36
Nodes (4): export_report_to_csv_bytes(), get_fastag_reports_overview(), get_issuer_account_wallet_summary(), _do()

### Community 183 - "tailwindcss"
Cohesion: 0.50
Nodes (3): tailwindcss@^3.4.10, config, tailwindcss

### Community 184 - "StaffEmailRecipient"
Cohesion: 0.18
Nodes (11): create_staff_recipient(), delete_staff_recipient(), update_staff_recipient(), StaffRecipientCreate, StaffRecipientUpdate, create_staff_recipient(), delete_staff_recipient(), _format_recipient_response() (+3 more)

### Community 185 - "lr-client-wise/page.tsx"
Cohesion: 0.28
Nodes (7): ColumnConfig, formatDateDisplay(), getDefaultFinancialYearDates(), LRClientWiseGroup, LRClientWisePage(), LRClientWiseRecord, TABLE_COLUMNS

### Community 186 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 187 - "control/schemas.py"
Cohesion: 0.22
Nodes (8): EntitlementBase, EntitlementResponse, PlanBase, PlanResponse, SignupCompleteRequest, SignupInitiateRequest, TenantResponse, complete_signup()

### Community 190 - "Any"
Cohesion: 0.09
Nodes (3): BaseDraftBackend, InMemoryDraftBackend, normalize_val()

### Community 191 - "test_activity_audit_log_system.py"
Cohesion: 0.12
Nodes (15): build_readable_details(), extract_client_ip(), get_activity_filters(), get_activity_stats(), query_activity_logs(), audit_db(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options() (+7 more)

### Community 196 - "matcher.py"
Cohesion: 0.31
Nodes (3): build_dedup_key(), compute_fallback_hash(), match_batch_rows()

### Community 197 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (5): test_phase6_paid_signup_and_razorpay_webhook_lifecycle(), test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 198 - "update_existing_user"
Cohesion: 0.25
Nodes (10): update_series_category(), update_series_master(), update_user(), SeriesCategoryUpdate, SeriesMasterUpdate, UserUpdate, update_existing_user(), update_series_category() (+2 more)

### Community 199 - "VehicleHealthRecord"
Cohesion: 0.36
Nodes (8): get_vehicle_health(), update_vehicle_health(), VehicleHealthResponse, Config, VehicleHealthUpdate, get_vehicle_health(), update_vehicle_health(), VehicleHealthRecord

### Community 200 - "create_role"
Cohesion: 0.36
Nodes (8): create_role(), update_role(), RoleBase, RoleCreate, RoleResponse, RoleUpdate, create_new_role(), update_existing_role()

### Community 201 - "update_email_settings"
Cohesion: 0.33
Nodes (3): update_email_settings(), EmailSettingUpdate, update_email_setting()

### Community 209 - "test_performance_optimizations.py"
Cohesion: 0.18
Nodes (17): get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version(), _json_default() (+9 more)

### Community 216 - "GeneralInvoiceCreate"
Cohesion: 0.15
Nodes (21): GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_general_invoice(), test_exempt_general_invoice(), test_general_invoice_reporting_and_gst_statements(), test_general_invoice_tax_categories_0_5_18() (+13 more)

## Knowledge Gaps
- **54 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1939 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **88 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `ensure_record_office_access` to `test_voucher_edit_e2e.py`, `series_service.py`, `tools.py`, `test_issuing_office_system.py`, `lr_draft_service.py`, `Tenant`, `profile/router.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `cached_tenant_call`, `profile/service.py`, `accounts/schemas.py`, `field_validator`, `transport/service.py`, `auth/router.py`, `transport/router.py`, `fleet/service.py`, `settings/service.py`, `typing`, `general/schemas.py`, `ai/router.py`, `Account`, `home/service.py`, `fleet/router.py`, `test_ai_real_db_integration.py`, `accounts/service.py`, `fastag-import-workspace.tsx`, `fastag_expense_service.py`, `test_ai_perfect_tms_enhancements.py`, `_run_safe`, `LR`, `misc/service.py`, `test_transport_invoice_voucher_e2e.py`, `test_ai_real_postgres_redis.py`, `settings/router.py`, `StaffEmailRecipient`, `test_clean_hq_provisioning_and_no_null_rows`, `test_profile_and_notifications_resilience.py`, `tenant_db/models.py`, `Location`, `test_activity_audit_log_system.py`, `update_existing_user`, `VehicleHealthRecord`, `fastag_import/schemas.py`, `update_email_settings`, `test_own_company_vehicle_full_workflow_and_reports`, `test_vendor_and_vehicle_owner_multiple_route_lanes`, `discard_active_lr_draft`, `test_performance_optimizations.py`, `settings/router.py`, `GeneralInvoiceCreate`, `control/service.py`, `cancel_irn`, `knowledge.py`, `test_company_nature.py`, `statements/router.py`, `test_branch_job_import.py`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 661 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 661 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.03504736657440256 - nodes in this community are weakly interconnected._
- **Why does `User` connect `transport/router.py` to `test_voucher_edit_e2e.py`, `tools.py`, `test_issuing_office_system.py`, `lr_draft_service.py`, `Tenant`, `profile/router.py`, `transport_reports/service.py`, `reports/service.py`, `accounts/router.py`, `cached_tenant_call`, `profile/service.py`, `accounts/schemas.py`, `transport/service.py`, `auth/router.py`, `fleet/service.py`, `settings/service.py`, `typing`, `ai/router.py`, `Account`, `fleet/router.py`, `test_ai_real_db_integration.py`, `accounts/service.py`, `fastag_expense_service.py`, `test_ai_perfect_tms_enhancements.py`, `_run_safe`, `LR`, `misc/service.py`, `ensure_record_office_access`, `statements/service.py`, `test_ai_real_postgres_redis.py`, `settings/router.py`, `StaffEmailRecipient`, `test_clean_hq_provisioning_and_no_null_rows`, `parser.py`, `tenant_db/models.py`, `fastag_import/service.py`, `Location`, `test_activity_audit_log_system.py`, `accounting.py`, `update_existing_user`, `VehicleHealthRecord`, `create_role`, `update_email_settings`, `AIOperationIdempotency`, `fastag_import/schemas.py`, `get_permissions_schema`, `discard_active_lr_draft`, `test_own_company_vehicle_full_workflow_and_reports`, `test_vendor_and_vehicle_owner_multiple_route_lanes`, `test_performance_optimizations.py`, `settings/router.py`, `control/service.py`, `cancel_irn`, `knowledge.py`, `statements/router.py`, `test_branch_job_import.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 633 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_any_permission()`) actually correct?**
  _`Branch` has 633 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_voucher_edit_e2e.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07099099099099099 - nodes in this community are weakly interconnected._
# Graph Report - panther-tms-v2  (2026-12-22)

## Corpus Check
- 466 files · ~824,275 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .example 2, .ini 2)

## Summary
- 5463 nodes · 23507 edges · 195 communities (113 shown, 82 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 3103 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8118b6b7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- master-ledger/page.tsx
- transport-invoice/page.tsx
- typing
- field_validator
- trip_service.py
- AsyncSession
- fleet/service.py
- fleet/router.py
- cn
- formatCurrency
- ForbiddenException
- transport/service.py
- resolve_office_scope
- tenant_db/models.py
- profile/service.py
- Account
- GstPanClient
- FreightTigerClient
- transport/schemas.py
- auth/router.py
- test_ai_perfect_tms_enhancements.py
- Vendor
- PageHeader
- hire-challan/page.tsx
- general/schemas.py
- ai-entity-print-modal.tsx
- general/service.py
- general-invoice/page.tsx
- fleet/schemas.py
- home/service.py
- pytest
- tenancy.py
- typing
- email_service.py
- AsyncSession
- test_purchase_register_voucher_e2e.py
- lr_draft_service.py
- excel_import.py
- accounts/service.py
- profile/schemas.py
- accounts/schemas.py
- auth.ts
- balance-sheet/page.tsx
- reports/service.py
- output_guards.py
- get_consignee
- get_voucher_by_id
- transport/models.py
- settings/router.py
- package.json
- test_phase6_exit_criteria.py
- reports/router.py
- settings/roles/page.tsx
- get_group_company_ledger
- ai/router.py
- toast-provider.tsx
- statements/service.py
- ensure_record_office_access
- LedgerEntry
- CompanySetting
- test_lr_excel_import.py
- dependencies
- ChatMessage
- Tsconfig.Json Component Flow
- Components.Json Component Flow
- misc/service.py
- test_live_api.py
- StaffEmailRecipient
- Client Component Flow (2)
- test_auth.py
- Client Component Flow (3)
- Any
- react
- scripts
- tailwindcss
- Docker Compose.Yml Component Flow
- AI Hire Challan Service (3)
- query_activity_logs
- gps-tracking-map.tsx
- TaxCategory
- Multi-Tenant Auth & Permissions (7)
- RazorpayClient
- einvoicing/router.py
- Docker Compose.Yml Component Flow (2)
- Docker Compose.Yml Component Flow (3)
- activity_logger.py
- test_loading_slip.py
- Docker Compose.Yml Component Flow (4)
- Docker Compose.Yml Component Flow (5)
- Toast Component Flow
- Docker Compose.Yml Component Flow (6)
- test_gps_tracking.py
- Docker Compose.Yml Component Flow (7)
- CacheControlMiddleware
- Docker Compose.Yml Component Flow (8)
- test_vehicle_owner_and_hire_challan_auto_vendor_provisioning
- Multi-Tenant Auth & Permissions (9)
- errors.py
- test_transport_state_machine.py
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
- main.py
- FASTagProviderClient
- trial-balance/page.tsx
- ArrivalReport
- fastag_expense_service.py
- transport_reports/service.py
- state-select.tsx
- tools.py
- test_transport_invoice_voucher_e2e.py
- list_vendors
- User

## God Nodes (most connected - your core abstractions)
1. `User` - 674 edges
2. `Branch` - 661 edges
3. `Tenant` - 255 edges
4. `apiClient()` - 234 edges
5. `PageHeader()` - 219 edges
6. `react` - 198 edges
7. `resolve_office_scope()` - 196 edges
8. `Button` - 185 edges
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
- `create_receipt_voucher()` --calls--> `get_account_by_id()`  [INFERRED]
  backend/app/modules/accounts/service.py → backend/app/modules/misc/service.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Transport Execution & Billing Flow** — docs_architecture_transport_chain, docs_prd_transport_module, docs_ai_tms_knowledge_base_glossary_lr_gr_bilty, docs_ai_tms_knowledge_base_glossary_pod [EXTRACTED 1.00]

## Communities (195 total, 82 thin omitted)

### Community 0 - "master-ledger/page.tsx"
Cohesion: 0.12
Nodes (15): BillingClientLedgerItem, CategoryStat, CompanyBankAccountLedgerItem, CompanyVehicleLedgerItem, DetailedLedgerData, DriverLedgerItem, DutiesAndTaxesLedgerItem, HierarchyOverviewStat (+7 more)

### Community 1 - "transport-invoice/page.tsx"
Cohesion: 0.20
Nodes (8): BillAllocationItem, BranchRecord, LedgerEntry, LRRecord, SeriesRangeItem, TaxCategoryRecord, VoucherItem, VoucherRecord

### Community 2 - "typing"
Cohesion: 0.14
Nodes (19): create_subscription(), get_tenant_info(), list_plans(), provision_new_tenant(), razorpay_webhook(), signup_complete(), signup_initiate(), CreateSubscriptionRequest (+11 more)

### Community 3 - "field_validator"
Cohesion: 0.11
Nodes (6): ArrivalReportBase, LoadingSlipBase, LoadingSlipUpdate, LRBase, LRInvoiceItem, LRUpdate

### Community 4 - "trip_service.py"
Cohesion: 0.09
Nodes (54): derive_financial_year(), fy_date_bounds(), normalize_financial_year(), DriverSettlementResponse, Config, TripAdvanceResponse, Config, TripExpenseResponse (+46 more)

### Community 5 - "AsyncSession"
Cohesion: 0.04
Nodes (112): ResourceNotFoundException, add_sim_trip_comment(), auto_sync_fastag_endpoint(), _build_arrival_report_response(), _build_hire_challan_response(), _build_loading_slip_response(), _build_lr_response(), _build_otc_response() (+104 more)

### Community 6 - "fleet/service.py"
Cohesion: 0.08
Nodes (39): update_document(), update_tyre(), CompanyVehicleAccountingSummary, RepairServiceCreate, RepairServiceUpdate, TripProfitabilityItem, TripProfitabilityResponse, TyreCreate (+31 more)

### Community 7 - "fleet/router.py"
Cohesion: 0.08
Nodes (58): create_document(), create_driver_settlement(), create_fastag_expense(), create_service(), create_trip_advance(), create_trip_expense(), create_tyre(), _csv_response() (+50 more)

### Community 8 - "cn"
Cohesion: 0.05
Nodes (68): ActiveTab, DashboardPage(), FunnelRow(), MetricKpiCard(), MetricKpiProps, ActivityLog, ActivityStats, FilterOptions (+60 more)

### Community 9 - "formatCurrency"
Cohesion: 0.03
Nodes (118): Branch, CompanyBankAccount, CompanyBankAccountsPage(), INDIAN_BANKS, ContraAccountOption, ContraType, ContraVoucherPage(), LedgerEntry (+110 more)

### Community 10 - "ForbiddenException"
Cohesion: 0.20
Nodes (19): get_current_company_admin(), get_effective_role(), _matches_permission(), require_permission(), _check_permission(), ForbiddenException, require_accounts_permission(), _check() (+11 more)

### Community 11 - "transport/service.py"
Cohesion: 0.05
Nodes (53): add_sim_trip_comment(), check_and_deduct_sim_credit(), close_lr_workflow(), close_own_truck_challan(), close_sim_trip(), compute_otc_closure_diagnostics(), create_driver(), create_eway_bill() (+45 more)

### Community 12 - "resolve_office_scope"
Cohesion: 0.04
Nodes (82): check_entitlement_limit(), is_admin_user(), resolve_office_scope(), resolve_write_office_id(), bulk_confirm_ready_lines_endpoint(), confirm_and_post_statement_line_endpoint(), create_ath_payment(), create_bth_payment() (+74 more)

### Community 13 - "tenant_db/models.py"
Cohesion: 0.04
Nodes (69): get_all_hire_challans(), get_all_lrs(), CompanyVehicle, Consignee, Consigner, Driver, GroupInPrimary, HireChallan (+61 more)

### Community 14 - "profile/service.py"
Cohesion: 0.11
Nodes (38): resolve_freight_tiger_token(), sanitize_ft_base_url(), get_gst_pan_client(), TaxApiCounterResponse, TaxApiTransactionItem, change_password(), check_and_deduct_tax_credit(), create_branch() (+30 more)

### Community 15 - "Account"
Cohesion: 0.06
Nodes (48): create_manual_fastag_ledger(), _ensure_all_company_vehicle_fastag_ledgers(), ensure_fastag_ledger_hierarchy(), ensure_unified_creditor_vendors(), get_billing_client_ledger_detail(), get_company_bank_account_ledger_detail(), get_company_vehicle_ledger_detail(), get_driver_ledger_detail() (+40 more)

### Community 16 - "GstPanClient"
Cohesion: 0.17
Nodes (6): get_adaequare_client(), GstPanClient, test_live_search_when_env_credentials_available(), test_normalization_gst_response(), test_normalization_pan_response(), test_normalization_with_state_code_fallback()

### Community 17 - "FreightTigerClient"
Cohesion: 0.07
Nodes (12): detect_telecom_operator(), FreightTigerClient, SIMTripCommentCreate, SIMTripCreate, SIMTripUpdate, check_sim_wallet_balance(), create_sim_trip(), SIMTripRecord (+4 more)

### Community 18 - "transport/schemas.py"
Cohesion: 0.07
Nodes (56): ArrivalReportUpdate, CompanyVehicleBase, CompanyVehicleResponse, CompanyVehicleUpdate, Consignment360Response, Consignment360SearchResult, DriverBase, DriverCreate (+48 more)

### Community 19 - "auth/router.py"
Cohesion: 0.16
Nodes (17): build_user_navigation(), get_me(), login(), logout(), refresh_token(), LoginRequest, OfficeSummary, RefreshTokenRequest (+9 more)

### Community 20 - "test_ai_perfect_tms_enhancements.py"
Cohesion: 0.03
Nodes (37): classify_intent_and_entities(), clean_search_term(), extract_indian_vehicle_number(), extract_lr_number(), extract_raw_booking_slots(), extract_vehicle_prefix(), RouterResult, detect_language() (+29 more)

### Community 21 - "Vendor"
Cohesion: 0.07
Nodes (34): answer_line_question(), bulk_confirm_ready_lines(), confirm_and_post_line(), find_bill_allocations_for_party(), get_skipped_entries_report(), ignore_statement_line(), import_and_queue_bank_statement(), map_party_and_reprocess() (+26 more)

### Community 22 - "PageHeader"
Cohesion: 0.04
Nodes (79): CompanyVehicleOption, GroupInPrimaryOption, LedgerStatementResponse, LedgerStatementTx, PrimaryGroupOption, SubgroupOption, VehicleFastagLedgerItem, MasterLedgerPage() (+71 more)

### Community 23 - "hire-challan/page.tsx"
Cohesion: 0.13
Nodes (15): BranchOption, ChargeHeadOption, DEFAULT_CHARGE_HEADS, DriverOption, ExpenseItem, HireChallanRecord, LocationOption, LROption (+7 more)

### Community 24 - "general/schemas.py"
Cohesion: 0.09
Nodes (40): BillingClientBase, BillingClientCreate, BillingClientRef, BillingClientResponse, BillingClientUpdate, ConsigneeBase, ConsigneeCreate, ConsigneeResponse (+32 more)

### Community 25 - "ai-entity-print-modal.tsx"
Cohesion: 0.03
Nodes (116): FastagTrackingPage(), FastagTripSummary, LRSummary, Consignment360Content(), Consignment360Data, Consignment360Page(), FinancialSummary, LifecycleStage (+108 more)

### Community 26 - "general/service.py"
Cohesion: 0.09
Nodes (53): create_billing_client(), create_consigner(), create_industry(), create_load_type(), create_location(), create_packing_method(), create_unit(), delete_billing_client() (+45 more)

### Community 27 - "general-invoice/page.tsx"
Cohesion: 0.11
Nodes (19): BillAllocationItem, BillingClientRecord, DEFAULT_TAX_CATEGORIES, INDIAN_STATES, LedgerEntry, LRRecord, SeriesRangeItem, ServiceLineInput (+11 more)

### Community 28 - "fleet/schemas.py"
Cohesion: 0.08
Nodes (49): CompanyVehicleAccountingCreate, DriverLedgerReportItem, DriverLedgerReportResponse, DriverSettlementCreate, DriverSettlementPreviewResponse, FastagExpenseBase, FastagExpenseCreate, FastagExpenseLineInput (+41 more)

### Community 29 - "home/service.py"
Cohesion: 0.08
Nodes (44): get_current_office(), get_user_navigation(), bump_tenant_cache_version(), cache_delete(), cache_get(), cache_set(), _get_redis(), get_tenant_cache_version() (+36 more)

### Community 30 - "pytest"
Cohesion: 0.03
Nodes (70): Entitlement, PlatformAdmin, AIDraft, AIDraftStore, confirm_lr_draft(), ConfirmLRDraftRequest, _build_job_response(), JobCreate (+62 more)

### Community 31 - "tenancy.py"
Cohesion: 0.12
Nodes (11): generate_tenant_id(), get_tenant_by_company_code(), get_tenant_by_id(), get_tenant_id_from_request(), invalidate_tenant_cache(), sanitize_company_code(), get_current_tenant(), test_generate_tenant_id() (+3 more)

### Community 32 - "typing"
Cohesion: 0.04
Nodes (28): compute_canonical_hash(), normalize_val(), _call_groq(), call_llm(), _call_nvidia(), _call_openai(), _is_valid_key(), sanitize_ai_response() (+20 more)

### Community 33 - "email_service.py"
Cohesion: 0.14
Nodes (6): get_email_setting(), send_test_email_service(), update_email_setting(), build_test_email_html(), send_smtp_email(), _sync_send_smtp_email()

### Community 34 - "AsyncSession"
Cohesion: 0.13
Nodes (25): check_series(), create_series_category(), create_series_master(), create_staff_recipient(), delete_role(), delete_series_category(), delete_series_master(), delete_staff_recipient() (+17 more)

### Community 35 - "test_purchase_register_voucher_e2e.py"
Cohesion: 0.07
Nodes (34): ContraVoucherCreate, PaymentAllocationItem, PaymentVoucherCreate, PurchaseBillCreate, PurchaseBillItemCreate, PurchasePaymentCreate, VoidVoucherRequest, create_contra_voucher() (+26 more)

### Community 36 - "lr_draft_service.py"
Cohesion: 0.07
Nodes (25): clean_party_name(), extract_booking_entities_via_llm(), handle_conversational_lr_booking(), is_cancel_intent(), is_grounded_in_text(), is_instructional_inquiry(), is_lr_booking_intent(), is_valid_indian_vehicle() (+17 more)

### Community 37 - "excel_import.py"
Cohesion: 0.09
Nodes (35): allocate_or_validate_voucher_number(), _auto_provision_automatic_series(), check_series_status(), compute_series_display_data(), extract_sequence_number(), format_series_number(), get_all_used_numbers_for_doc(), get_manual_series_ranges() (+27 more)

### Community 38 - "accounts/service.py"
Cohesion: 0.06
Nodes (46): CompanyBankAccountResponse, VoucherCreate, calculate_account_balance(), calculate_bank_account_balance(), check_duplicate_purchase_bill(), create_ath_payment(), create_bth_payment(), create_company_bank_account() (+38 more)

### Community 39 - "profile/schemas.py"
Cohesion: 0.10
Nodes (36): ApiCenterSettingResponse, ApiCenterSettingUpdate, ApiCenterTestRequest, ApiCenterTestResponse, BranchBase, BranchCreate, BranchResponse, ChangePasswordRequest (+28 more)

### Community 40 - "accounts/schemas.py"
Cohesion: 0.06
Nodes (60): ATHPaymentCreate, BankStatementImportResponse, BankStatementLineResponse, BillAllocationResponse, BillingClientDueBillSummary, BillingClientLedgerListItem, BTHPaymentCreate, BulkConfirmRequest (+52 more)

### Community 41 - "auth.ts"
Cohesion: 0.02
Nodes (150): LoginPage(), PlanOption, PLANS, SignupPage(), BillAllocationItem, BranchData, CompanySettingData, HireChallanOption (+142 more)

### Community 42 - "balance-sheet/page.tsx"
Cohesion: 0.22
Nodes (8): AccountGroup(), AccountGroups(), AccountItem, GroupItem, BalanceSheetPage(), BalanceSheetResponse, ProfitLossPage(), ProfitLossResponse

### Community 43 - "reports/service.py"
Cohesion: 0.10
Nodes (47): trigger_report_export(), AccountDashboard, BalanceSheetAccountItem, BalanceSheetGroupItem, BalanceSheetResponse, BankReconciliationResponse, BankReconTransaction, DashboardMonth (+39 more)

### Community 44 - "output_guards.py"
Cohesion: 0.24
Nodes (5): extract_claim_tokens(), find_ungrounded_claims(), find_ungrounded_ids(), guard_llm_reply(), _norm()

### Community 45 - "get_consignee"
Cohesion: 0.27
Nodes (8): ConsignerBase, ConsignerCreate, ConsignerResponse, create_consignee(), get_consignee(), update_consignee(), test_consignee_location_sync(), test_consigner_location_sync()

### Community 47 - "get_voucher_by_id"
Cohesion: 0.10
Nodes (32): CreditDebitNoteCreate, GeneralInvoiceCreate, GeneralInvoiceItemCreate, ReceiptAllocationItem, ReceiptVoucherCreate, create_credit_debit_note(), create_general_invoice(), create_receipt_voucher() (+24 more)

### Community 48 - "transport/models.py"
Cohesion: 0.21
Nodes (10): FastagCooldown, HireChallanStatus, JobStatus, LRStatus, OwnTruckChallanStatus, PODCondition, PODVerificationStatus, SIMConsentStatus (+2 more)

### Community 49 - "settings/router.py"
Cohesion: 0.09
Nodes (48): get_permissions_schema(), create_role(), create_user(), get_permissions_schema_endpoint(), map_user_to_list_item(), update_email_settings(), update_role(), update_series_category() (+40 more)

### Community 50 - "package.json"
Cohesion: 0.16
Nodes (16): devDependencies, autoprefixer@^10.4.20, postcss@^8.4.41, @types/node@^20.14.14, @types/react@^18.3.3, @types/react-dom@^18.3.0, typescript@^5.5.4, name (+8 more)

### Community 51 - "test_phase6_exit_criteria.py"
Cohesion: 0.22
Nodes (4): test_phase6_plan_definitions_and_control_plane(), test_phase6_profile_module_and_monthly_pnl(), test_phase6_self_serve_free_signup_and_entitlement_lock(), test_phase6_settings_module_and_audit_trail()

### Community 52 - "reports/router.py"
Cohesion: 0.23
Nodes (15): get_current_user(), download_export_file(), get_account_dashboard(), get_account_ledger(), get_balance_sheet(), get_bank_reconciliation(), get_daybook(), get_export_job_status() (+7 more)

### Community 53 - "settings/roles/page.tsx"
Cohesion: 0.23
Nodes (10): ACTIONS, buildModuleDefinitionsFromNav(), FeatureDef, IndeterminateCheckbox(), ModuleDef, normalizeModuleId(), PermissionItem, RoleRecord (+2 more)

### Community 54 - "get_group_company_ledger"
Cohesion: 0.25
Nodes (4): _assign_billing_clients(), create_group_company(), get_group_company_ledger(), GroupCompany

### Community 55 - "ai/router.py"
Cohesion: 0.02
Nodes (94): QuotaExceededException, build_hc_preview_card(), handle_conversational_hc_booking(), is_hc_cancel_intent(), is_hire_challan_intent(), is_instructional_hc_inquiry(), normalize_vehicle_number(), parse_hc_entities_from_text() (+86 more)

### Community 56 - "toast-provider.tsx"
Cohesion: 0.18
Nodes (12): dynamic, metadata, RootLayout(), viewport, ConfirmModalDialog(), ToastCard(), ToastProvider(), ThemeProvider() (+4 more)

### Community 57 - "statements/service.py"
Cohesion: 0.13
Nodes (26): GSTInputItem, GSTInputResponse, GSTOutputItem, GSTOutputResponse, OpeningBalanceAccount, OpeningBalanceResponse, OSCreditorItem, OSCreditorResponse (+18 more)

### Community 58 - "ensure_record_office_access"
Cohesion: 0.11
Nodes (45): activate_employee_imprest_endpoint(), create_account(), create_charge_head(), create_employee(), create_group_in_primary(), create_primary_group(), create_subgroup(), create_tax_category() (+37 more)

### Community 59 - "LedgerEntry"
Cohesion: 0.18
Nodes (12): update_contra_voucher(), update_credit_debit_note(), sync_arrival_report_accounting_vouchers(), _sync_hire_challan_voucher(), LedgerEntry, test_cannot_edit_void_voucher(), test_update_contra_voucher(), test_update_credit_debit_note() (+4 more)

### Community 60 - "CompanySetting"
Cohesion: 0.14
Nodes (7): BranchUpdate, CompanySettingUpdate, EmailSettingUpdate, get_email_setting(), update_email_setting(), CompanySetting, EmailSetting

### Community 61 - "test_lr_excel_import.py"
Cohesion: 0.07
Nodes (26): generate_job_import_template(), generate_lr_import_template(), import_jobs_from_excel(), import_lrs_from_excel(), _normalize_header(), _normalize_lr_header(), _parse_date(), _resolve_or_create_location() (+18 more)

### Community 62 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, html2canvas@^1.4.1, jspdf@^4.2.1, lucide-react@^0.428.0, next@^14.2.10, @radix-ui/react-slot@^1.3.3 (+9 more)

### Community 63 - "ChatMessage"
Cohesion: 0.05
Nodes (49): chat_with_copilot(), get_blocked_delete_message(), get_lr_guide_response(), ChatMessage, ChatRequest, anyio_backend(), test_active_draft_destination_slot_filling(), test_cancel_discards_draft() (+41 more)

### Community 64 - "Tsconfig.Json Component Flow"
Cohesion: 0.11
Nodes (17): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+9 more)

### Community 65 - "Components.Json Component Flow"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 66 - "misc/service.py"
Cohesion: 0.06
Nodes (73): AccountBase, AccountCreate, AccountResponse, AccountUpdate, ChargeHeadBase, ChargeHeadCreate, ChargeHeadResponse, ChargeHeadUpdate (+65 more)

### Community 67 - "test_live_api.py"
Cohesion: 0.43
Nodes (4): test_auth_login_and_me(), test_control_plans_and_tenant(), test_cross_tenant_token_rejection(), test_health_and_root()

### Community 68 - "StaffEmailRecipient"
Cohesion: 0.23
Nodes (7): update_staff_recipient(), create_staff_recipient(), delete_staff_recipient(), _format_recipient_response(), list_staff_recipients(), update_staff_recipient(), StaffEmailRecipient

### Community 69 - "Client Component Flow (2)"
Cohesion: 0.24
Nodes (5): DlClient, get_dl_client(), hunt_for_driver_data(), normalize_dl_date(), normalize_dl_dob()

### Community 70 - "test_auth.py"
Cohesion: 0.23
Nodes (12): create_access_token(), create_refresh_token(), decode_token(), get_password_hash(), verify_password(), update_existing_user(), test_demo_admin_auto_reactivation_on_login(), test_jwt_token_payload_and_tenant_isolation() (+4 more)

### Community 71 - "Client Component Flow (3)"
Cohesion: 0.20
Nodes (5): flatten_rc_payload(), get_rc_client(), normalize_rc_date(), RcClient, test_rc_connection()

### Community 72 - "Any"
Cohesion: 0.16
Nodes (11): auto_sync_all_in_transit_fastag(), _build_search_variants(), check_and_deduct_fastag_credit(), _fmt_city(), _fmt_date(), _fmt_money(), _fmt_name(), get_consignment_360() (+3 more)

### Community 73 - "react"
Cohesion: 0.03
Nodes (180): VoucherRecord, BillingClientItem, LedgerEntry, VoucherRecord, BranchItem, EInvoiceRecord, TaxpayerDetails, EmployeeRecord (+172 more)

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

### Community 78 - "query_activity_logs"
Cohesion: 0.22
Nodes (10): query_activity_logs(), test_activity_logging_records_exact_details(), test_activity_stats_and_filter_options(), test_all_issuing_offices_view_for_company_admin(), test_issuing_office_isolation_and_visibility(), test_log_activity_sanitizes_zero_and_invalid_offices(), test_log_activity_with_complex_json_and_model_preservation(), test_lr_creation_activity_with_or_without_current_office() (+2 more)

### Community 79 - "gps-tracking-map.tsx"
Cohesion: 0.22
Nodes (13): buildFleetVehicleMarkerHtml(), buildSelectedTruckMarkerHtml(), DARK_MAP_STYLE, decodeOSRMPolyline(), fetchOSRMRoute(), geocodeWaypoint(), GPSTrackingMap(), GPSTrackingMapProps (+5 more)

### Community 80 - "TaxCategory"
Cohesion: 0.13
Nodes (6): TaxCategory, e2e_session(), e2e_session(), hier_session(), e2e_session(), test_session()

### Community 83 - "einvoicing/router.py"
Cohesion: 0.25
Nodes (7): cancel_irn(), generate_irn(), get_einvoice(), get_taxpayer_details(), list_irns(), map_einvoice_response(), get_tenant_db()

### Community 85 - "Docker Compose.Yml Component Flow (2)"
Cohesion: 0.18
Nodes (12): build, context, dockerfile, build, container_name, depends_on, environment, image (+4 more)

### Community 86 - "Docker Compose.Yml Component Flow (3)"
Cohesion: 0.17
Nodes (12): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command, container_name, environment, image, networks (+4 more)

### Community 87 - "activity_logger.py"
Cohesion: 0.19
Nodes (5): get_activity_filters_service(), get_activity_stats_service(), build_readable_details(), get_activity_filters(), get_activity_stats()

### Community 88 - "test_loading_slip.py"
Cohesion: 0.33
Nodes (9): LoadingSlipCreate, _calculate_loading_slip_total(), create_loading_slip(), get_all_loading_slips(), get_loading_slip_by_id(), _populate_loading_slip_relations(), update_loading_slip(), LoadingSlip (+1 more)

### Community 89 - "Docker Compose.Yml Component Flow (4)"
Cohesion: 0.18
Nodes (11): deploy, resources, deploy, cpus, memory, deploy, deploy, deploy (+3 more)

### Community 90 - "Docker Compose.Yml Component Flow (5)"
Cohesion: 0.18
Nodes (11): postgres, container_name, depends_on, image, networks, ports, profiles, restart (+3 more)

### Community 92 - "Docker Compose.Yml Component Flow (6)"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, restart, redis (+2 more)

### Community 93 - "test_gps_tracking.py"
Cohesion: 0.10
Nodes (19): clean_vehicle_number(), GPSConfigResponse, GPSFleetCounts, GPSFleetResponse, GPSTrackResponse, GPSTripInfo, GPSVehicleItem, extract_location_text() (+11 more)

### Community 94 - "Docker Compose.Yml Component Flow (7)"
Cohesion: 0.22
Nodes (8): networks, panther-net, driver, services, volumes, pgadmin_data, postgres_data, redis_data

### Community 96 - "Docker Compose.Yml Component Flow (8)"
Cohesion: 0.33
Nodes (6): PGADMIN_CONFIG_ENHANCED_COOKIE_PROTECTION, PGADMIN_CONFIG_WTF_CSRF_CHECK_DEFAULT, PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_LISTEN_PORT, environment

### Community 98 - "Multi-Tenant Auth & Permissions (9)"
Cohesion: 0.50
Nodes (4): config, DEMO_TENANT_IDS, isTenantId(), middleware()

### Community 99 - "errors.py"
Cohesion: 0.09
Nodes (20): AppException, _cors_headers_for_request(), DuplicateResourceException, EntitlementLockedException, InternalServerException, RateLimitException, register_error_handlers(), app_exception_handler() (+12 more)

### Community 101 - "Docker Compose.Yml Component Flow (9)"
Cohesion: 0.67
Nodes (4): env_file, path, required, env_file

### Community 102 - "Multi-Tenant Auth & Permissions (10)"
Cohesion: 0.50
Nodes (3): Multi-Tenancy Model (Control Plane vs Per-Tenant DB), Razorpay Subscriptions & Webhook Processing, Subscription Tiers (Free, Pro, Business, Enterprise)

### Community 104 - "einvoicing/service.py"
Cohesion: 0.09
Nodes (14): get_gsp_provider(), GSPProviderInterface, MockSandboxGSPProvider, CancelIRNRequest, EInvoiceResponse, GenerateIRNRequest, TaxpayerDetailsResponse, cancel_irn() (+6 more)

### Community 105 - "System Documentation & Architecture Specs"
Cohesion: 0.67
Nodes (3): Double-Entry Ledger Accounts Model, Phase 3: Accounts, Misc & E-Invoicing, Accounts & Invoicing Module

### Community 106 - "System Documentation & Architecture Specs (2)"
Cohesion: 0.67
Nodes (3): Fleet Cost, Tyre & Vehicle Maintenance Model, Phase 5: Fleet Management, Fleet Management Module

### Community 142 - "theme-context.tsx"
Cohesion: 0.33
Nodes (5): Theme, ThemeContext, ThemeContextType, ThemeToggleEvent, ThemeToggleOrigin

### Community 143 - "apiClient"
Cohesion: 0.07
Nodes (82): GeneralInvoicePage(), ProformaInvoicePage(), IssuingOfficesPage(), CancelIRNContent(), CancelIRNPage(), EInvoiceRecord, EInvoiceResponse, GenerateIRNPage() (+74 more)

### Community 181 - "Any"
Cohesion: 0.06
Nodes (4): BaseDraftBackend, InMemoryDraftBackend, json_serial(), RedisDraftBackend

### Community 182 - "profile/router.py"
Cohesion: 0.14
Nodes (30): change_user_password(), create_new_branch(), get_api_center(), get_company(), get_dl_counter(), get_dl_lookup(), get_email(), get_fastag_wallet() (+22 more)

### Community 189 - "main.py"
Cohesion: 0.10
Nodes (21): WebhookEvent, TenantProvisionRequest, create_postgres_database(), _default_locations_seeded(), initialize_tenant_schema_and_admin(), initiate_signup(), _insert_missing_default_locations(), normalize_tenant_locations() (+13 more)

### Community 190 - "FASTagProviderClient"
Cohesion: 0.09
Nodes (6): FASTagProviderClient, haversine_distance_km(), parse_reader_read_time(), resolve_location_coordinates(), FastagTripCreate, TestFASTagTracking

### Community 191 - "trial-balance/page.tsx"
Cohesion: 0.24
Nodes (7): Balances(), GroupedBalance(), TrialBalanceAccount, TrialBalanceGroup, TrialBalancePage(), TrialBalancePrimaryGroup, TrialBalanceResponse

### Community 201 - "ArrivalReport"
Cohesion: 0.19
Nodes (11): ArrivalReportCreate, create_arrival_report(), delete_arrival_report(), get_all_arrival_reports(), get_arrival_lr_options(), get_arrival_report_by_id(), update_arrival_report(), ArrivalReport (+3 more)

### Community 202 - "fastag_expense_service.py"
Cohesion: 0.18
Nodes (20): _clean_alnum(), create_fastag_expense(), delete_fastag_expense(), _fastag_expense_load_options(), get_fastag_expense(), get_fastag_hc_context(), list_eligible_hcs_for_fastag(), list_fastag_expenses() (+12 more)

### Community 203 - "transport_reports/service.py"
Cohesion: 0.13
Nodes (30): get_arrival_register(), get_hc_register(), get_invoice_register(), get_lr_booking_register(), get_lr_client_wise(), get_pending_hc(), get_unbilled(), get_unused_series() (+22 more)

### Community 204 - "state-select.tsx"
Cohesion: 0.27
Nodes (7): StateSelect(), StateSelectProps, ALL_INDIAN_STATES_AND_UT, INDIAN_STATE_OPTIONS, isIndia(), normalizeIndianState(), StateInfo

### Community 205 - "tools.py"
Cohesion: 0.03
Nodes (109): get_user_assigned_office_ids(), Plan, Tenant, get_authorized_navigation_catalog(), resolve_navigation_suggestions(), build_add_vehicle_driver_response(), discard_active_lr_draft(), _filter_history_for_office() (+101 more)

### Community 216 - "test_transport_invoice_voucher_e2e.py"
Cohesion: 0.16
Nodes (14): ReceiptAgainstInvoiceCreate, TransportInvoiceCreate, create_receipt_against_invoice(), create_transport_invoice_from_lr(), _prepare_transport_invoice_payload(), update_transport_invoice(), e2e_session(), test_gta_rcm_transport_invoice() (+6 more)

### Community 230 - "list_vendors"
Cohesion: 0.40
Nodes (4): create_vendor(), list_vendors(), test_vendor_full_lifecycle(), test_vendor_response_with_null_dates()

### Community 231 - "User"
Cohesion: 0.11
Nodes (57): ensure_record_office_access(), delete_document(), delete_fastag_expense(), delete_trip_expense(), delete_tyre(), get_company_vehicle_accounting(), create_billing_client(), create_consignee() (+49 more)

## Knowledge Gaps
- **55 isolated node(s):** `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing`, `Fleet Cost, Tyre & Vehicle Maintenance Model`, `Phase 5: Fleet Management` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1809 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **82 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Branch` connect `ensure_record_office_access` to `AsyncSession`, `fleet/service.py`, `fleet/router.py`, `ForbiddenException`, `transport/service.py`, `resolve_office_scope`, `tenant_db/models.py`, `profile/service.py`, `Account`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `home/service.py`, `pytest`, `AsyncSession`, `test_purchase_register_voucher_e2e.py`, `lr_draft_service.py`, `excel_import.py`, `accounts/service.py`, `profile/schemas.py`, `accounts/schemas.py`, `reports/service.py`, `get_voucher_by_id`, `settings/router.py`, `reports/router.py`, `profile/router.py`, `ai/router.py`, `statements/service.py`, `LedgerEntry`, `CompanySetting`, `main.py`, `test_lr_excel_import.py`, `ChatMessage`, `misc/service.py`, `StaffEmailRecipient`, `test_auth.py`, `transport_reports/service.py`, `tools.py`, `query_activity_logs`, `TaxCategory`, `einvoicing/router.py`, `activity_logger.py`, `test_loading_slip.py`, `test_transport_invoice_voucher_e2e.py`, `User`?**
  _High betweenness centrality (0.109) - this node is a cross-community bridge._
- **Are the 607 inferred relationships involving `User` (e.g. with `check_entitlement_limit()` and `ensure_record_office_access()`) actually correct?**
  _`User` has 607 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Razorpay Subscriptions & Webhook Processing`, `Double-Entry Ledger Accounts Model`, `Phase 3: Accounts, Misc & E-Invoicing` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `master-ledger/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `User` connect `User` to `AsyncSession`, `fleet/service.py`, `fleet/router.py`, `ForbiddenException`, `resolve_office_scope`, `tenant_db/models.py`, `profile/service.py`, `auth/router.py`, `test_ai_perfect_tms_enhancements.py`, `Vendor`, `home/service.py`, `pytest`, `AsyncSession`, `test_purchase_register_voucher_e2e.py`, `lr_draft_service.py`, `excel_import.py`, `accounts/service.py`, `accounts/schemas.py`, `reports/service.py`, `settings/router.py`, `reports/router.py`, `profile/router.py`, `ai/router.py`, `statements/service.py`, `ensure_record_office_access`, `CompanySetting`, `main.py`, `test_lr_excel_import.py`, `ChatMessage`, `StaffEmailRecipient`, `test_auth.py`, `transport_reports/service.py`, `tools.py`, `query_activity_logs`, `einvoicing/router.py`, `activity_logger.py`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Are the 571 inferred relationships involving `Branch` (e.g. with `ensure_record_office_access()` and `require_permission()`) actually correct?**
  _`Branch` has 571 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.13911290322580644 - nodes in this community are weakly interconnected._
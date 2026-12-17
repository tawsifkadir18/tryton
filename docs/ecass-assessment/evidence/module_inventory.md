# Module inventory (221 modules in modules/, status in ecass_demo)

Generated from each module's tryton.cfg and README.rst; status read from table ir_module on 15 Dec 2026.

| Area | Module | Status | Depends on | Purpose (README) |
|---|---|---|---|---|
| Accounting (other/localisation) | account_be | present, not activated | account, account_eu, company | The *Belgian Account Module* defines the standard chart of accounts and reports |
| Accounting (other/localisation) | account_cash_rounding | present, not activated | account, currency, ir | The *Account Cash Rounding Module* round cash amounts by currency. |
| Accounting (other/localisation) | account_consolidation | **activated** | account, company, currency, ir | The *Account Consolidation Module* allows consolidate accounting report of |
| Accounting (other/localisation) | account_credit_limit | present, not activated | account, company, currency, ir, party | The *Account Credit Limit Module* manages credit limits for parties. |
| Accounting (other/localisation) | account_deposit | **activated** | account, account_invoice, company, ir, party, res | The *Account Deposit Module* adds support for deposit accounting. |
| Accounting (other/localisation) | account_eu | present, not activated | account, account_invoice, company, currency, ir, party | The *European Account Module* adds common accounting requirements for European |
| Accounting (other/localisation) | account_export | **activated** | account, company, ir | The *Account Export Module* provides the basis to export accounting moves to |
| Accounting (other/localisation) | account_export_winbooks | present, not activated | account, account_export, account_invoice, ir, party | The *Account Export WinBooks Module* adds support to export accounting to |
| Accounting (other/localisation) | account_fr | present, not activated | account, party_siret | The *French Account Module* defines the standard chart of account and reports |
| Accounting (other/localisation) | account_fr_chorus | present, not activated | account, account_invoice, company, ir, party, party_siret | The *Account French Chorus Module* allows to send invoices through the `Chorus |
| Accounting (other/localisation) | account_move_line_grouping | **activated** | account, ir | The *Account Move Line Grouping Module* adds a view that displays move lines |
| Accounting (other/localisation) | account_product | **activated** | account, company, ir, product | The *Account Product Module* allows products to be associated with accounting |
| Accounting (other/localisation) | account_receivable_rule | **activated** | account, company, ir, party | The *Account Receivable Rule Module* defines rules to reconcile receivable |
| Accounting (other/localisation) | account_rule | **activated** | account, company, ir, party | The *Account Rule Module* allows rules which substitute default accounts with |
| Accounting (other/localisation) | account_syscohada | present, not activated | account, ir | The *Account SYSCOHADA Module* provides templates for the `chart of account of |
| Accounting (other/localisation) | account_tax_cash | present, not activated | account, account_invoice, ir, party | The *Account Tax Cash Module* allows the tax reports to be calculated on a cash |
| Accounting (other/localisation) | account_tax_non_deductible | present, not activated | account, account_invoice, ir | The *Account Tax Non-Deductible Module* allows to define non-deductible taxes |
| Accounting (other/localisation) | account_tax_rule_country | present, not activated | account, country | The *Account Tax Rule Country Module* adds the country and subdivision of |
| Analytic & budgets | account_budget | **activated** | account, company, currency | The *Account Budget Module* provides the ability to set budgets for accounts |
| Analytic & budgets | analytic_account | **activated** | account, company, currency, ir, party, res | The *Analytic Account Module* adds the fundamentals required to analyse |
| Analytic & budgets | analytic_budget | **activated** | account_budget, analytic_account, company | The *Analytic Budget Module* provides the ability to set budgets for analytic |
| Analytic & budgets | analytic_invoice | **activated** | account_invoice, analytic_account | The *Analytic Invoice Modules* adds analytic accounts to the invoice lines. |
| Analytic & budgets | analytic_purchase | **activated** | analytic_account, analytic_invoice, purchase | The *Analytic Purchase Module* adds analytic accounts to the purchase lines. |
| Analytic & budgets | analytic_sale | present, not activated | analytic_account, analytic_invoice, sale | The *Analytic Sale Module* adds analytic accounts to the sale lines. |
| Banking & statements | account_statement | **activated** | account, account_invoice, bank, company, currency, party | The *Account Statement Module* provides facilities to book statements. |
| Banking & statements | account_statement_aeb43 | present, not activated | account_statement, bank, ir | The *Account Statement AEB43 Module* implements the import of the `Norm 43 |
| Banking & statements | account_statement_coda | present, not activated | account_statement, bank, ir | The *Account Statement Coda Module* implements the import of `CODA |
| Banking & statements | account_statement_mt940 | **activated** | account_statement, bank, ir | The *Account Statement MT940 Module* implements the import of `MT940 |
| Banking & statements | account_statement_ofx | **activated** | account_statement, bank, ir, party | The *Account Statement OFX Module* implements the import of `OFX |
| Banking & statements | account_statement_rule | **activated** | account, account_invoice, account_statement, company, ir, party | The *Account Statement Rule Module* allows rules to be defined to complete |
| Banking & statements | account_statement_sepa | **activated** | account_statement, bank, ir | The *Account Statement SEPA Module* implements the import of the CAMT.052, |
| Banking & statements | bank | **activated** | ir, party, currency | The *Bank Module* defines the concepts needed for storing banks and bank |
| Core accounting | account | **activated** | company, currency, ir, party, res | The *Account Module* defines the fundamentals needed for basic double entry |
| Currency | currency | **activated** | ir, res | The *Currency Module* defines the basics needed to work with currencies in |
| Currency | currency_ro | present, not activated | currency, ir, , [register] | The *Currency RO Module* adds the `Romanian National Bank |
| Currency | currency_rs | present, not activated | currency, ir | The *Currency RS Module* adds the `Serbian National Bank |
| Documents | document_incoming | **activated** | company, ir, res | The *Document Incoming Module* collects and process incoming documents. |
| Documents | document_incoming_invoice | **activated** | account_invoice, document_incoming, ir, party | The *Document Incoming Invoice Module* creates supplier invoice from incoming |
| Documents | document_incoming_ocr | present, not activated | company, document_incoming, ir | The *Document Incoming OCR Module* provides the basis to interact with OCR |
| Documents | document_incoming_ocr_eagle_doc | present, not activated | document_incoming, document_incoming_ocr, ir | The *Document Incoming OCR Eagle Doc Module* provides integration with `Eagle |
| Documents | document_incoming_ocr_typless | present, not activated | currency, document_incoming, document_incoming_ocr, ir, party | The *Document Incoming OCR Typless Module* provides integration with `Typless |
| Dunning | account_dunning | present, not activated | account, company, ir, party, res | The *Account Dunning Module* manages dunning process of chasing customers for |
| Dunning | account_dunning_email | present, not activated | account, account_dunning, account_dunning_letter, ir, party | The *Account Dunning Email Module* allows dunning levels to be set up so that |
| Dunning | account_dunning_fee | present, not activated | account_dunning, account_product, ir | The *Account Dunning Fee Module* allows a fee to be added when a dunning |
| Dunning | account_dunning_letter | present, not activated | account, account_dunning, company, ir, party | The *Account Dunning Letter Module* allows dunning levels to be set up so that |
| E-invoicing | edocument_peppol | present, not activated | account_invoice, company, edocument_ubl, ir, party, res | The *EDocument Peppol Module* provides the foundation for sending and receiving |
| E-invoicing | edocument_peppol_peppyrus | present, not activated | ir, edocument_peppol | The *EDocument Peppol Peppyrus Module* allows sending and receiving electronic |
| E-invoicing | edocument_ubl | present, not activated | edocument_unece, ir, party | The *EDocument UBL Module* adds electronic documents from `UBL |
| E-invoicing | edocument_uncefact | present, not activated | edocument_unece, ir, party | The *EDocument UN/CEFACT Module* adds electronic documents from `UN/CEFACT |
| E-invoicing | edocument_unece | present, not activated | account, account_product, ir, party, product | The *EDocument UNECE Module* adds support for `UNECE <https://unece.org/>`_ |
| Fixed assets | account_asset | **activated** | ir, res, account, account_product, product, account_invoice | The *Account Asset Module* calculates the depreciation of fixed assets. |
| Inventory & logistics | stock | **activated** | company, currency, ir, party, product, res | The *Stock Module* provides the fundamental concepts required for managing |
| Inventory & logistics | stock_assign_manual | present, not activated | ir, stock | The Stock Assign Manual module adds a wizard on shipments and production that |
| Inventory & logistics | stock_consignment | present, not activated | account_invoice, account_invoice_line_standalone, account_invoice_stock, ir, product, purchase, sale, stock | The stock consignment modules allow to manage consignment stock from supplier |
| Inventory & logistics | stock_conversion | present, not activated | ir, product, stock | The *Stock Conversion Module* transforms one product into another with ease. |
| Inventory & logistics | stock_ethanol | present, not activated | company, ir, product, stock | The *Stock Ethanol Module* helps to track alcohol in warehouses. |
| Inventory & logistics | stock_forecast | present, not activated | company, ir, product, res, stock | The *Stock Forecast Module* provides a simple way to represent predicted future demands. |
| Inventory & logistics | stock_inventory_location | present, not activated | company, ir, product, stock | The Stock Inventory Location Module add a new wizard *Create |
| Inventory & logistics | stock_location_move | present, not activated | ir, stock | The stock location move module allows to define some *Locations* as movable |
| Inventory & logistics | stock_location_sequence | present, not activated | ir, stock | The stock location sequence module adds ordering to location. |
| Inventory & logistics | stock_lot | present, not activated | ir, product, stock | The *Stock Lot Module* allows specific quantities of products to be managed |
| Inventory & logistics | stock_lot_sled | present, not activated | ir, product, stock, stock_lot | The stock_lot_sled module adds two fields on lot of products: |
| Inventory & logistics | stock_lot_unit | present, not activated | ir, res, product, stock, stock_lot | The ``stock_lot_unit`` module allows to define a unit and quantity on stock |
| Inventory & logistics | stock_package | present, not activated | company, ir, product, res, stock | The *Stock Package Module* adds support for handling packages for shipments. |
| Inventory & logistics | stock_package_shipping | present, not activated | ir, res, carrier, product, stock, stock_package, stock_shipment_measurements, stock_shipment_cost, product_measurements | This module is the base module required to interact with shipping service |
| Inventory & logistics | stock_package_shipping_dpd | present, not activated | ir, res, party, product, stock, stock_shipment_measurements, stock_package, stock_package_shipping | The Stock Package Shipping DPD module allows you to generate the DPD label |
| Inventory & logistics | stock_package_shipping_mygls | present, not activated | carrier, ir, stock, stock_package, stock_package_shipping | The *Stock Package Shipping MyGLS Module* allows package labels to be generated |
| Inventory & logistics | stock_package_shipping_sendcloud | present, not activated | carrier, company, ir, party, product, stock, stock_shipment_measurements, stock_package, stock_package_shipping | The *Stock Package Shipping Sendcloud Module* allows package labels to be |
| Inventory & logistics | stock_package_shipping_ups | present, not activated | carrier, ir, res, party, product, stock, stock_shipment_measurements, stock_package, stock_package_shipping | The *Stock Package Shipping UPS Module* allows to generate `UPS |
| Inventory & logistics | stock_product_location | present, not activated | ir, product, stock | The *Stock Product Location Module* adds a list of preferred locations by |
| Inventory & logistics | stock_product_location_place | present, not activated | ir, product, stock | The *Stock Product Location Place Module* allows defining the place where each |
| Inventory & logistics | stock_quantity_early_planning | present, not activated | company, ir, stock | The *Stock Quantity Early Planning Module* helps reducing stock level by |
| Inventory & logistics | stock_quantity_issue | present, not activated | company, ir, product, stock | The *Stock Quantity Issue Module* helps to solve stock quantity issues. |
| Inventory & logistics | stock_secondary_unit | present, not activated | ir, stock, product | The stock secondary unit module adds a secondary unit of measure on the stock |
| Inventory & logistics | stock_shipment_cost | present, not activated | carrier, ir, product, stock | The *Stock Shipment Cost Module* adds a shipment cost on the outgoing moves |
| Inventory & logistics | stock_shipment_cost_weight | present, not activated | carrier, ir, stock_shipment_cost, stock_shipment_measurements, , [register] | The *Stock Shipment Cost Weight Module* adds "By Weight" as allocation method of |
| Inventory & logistics | stock_shipment_customs | present, not activated | currency, customs, incoterm, ir, party, product, stock, stock_package_shipping, stock_shipment_cost, stock_shipment_measurements | The *Stock Shipment Customs Module* enables the generation of commercial |
| Inventory & logistics | stock_shipment_measurements | present, not activated | company, ir, product, product_measurements, stock | The Stock Shipment Measurements module adds weight and volume on shipments and |
| Inventory & logistics | stock_shipping_point | present, not activated | country, ir, product, stock | The *Stock Shipping Point Module* adds a shipping point to shipments. |
| Inventory & logistics | stock_split | present, not activated | ir, stock | The *Stock Split Module* adds a wizard on moves and shipments that allows you |
| Inventory & logistics | stock_supply | present, not activated | account, ir, party, product, purchase, purchase_request, res, stock | The *Stock Supply Module* adds automatic supply mechanisms and introduces the |
| Inventory & logistics | stock_supply_day | present, not activated | ir, purchase | The Stock Supply Day module adds a Week Days list on the Product |
| Inventory & logistics | stock_supply_forecast | present, not activated | ir, stock_supply, stock_forecast, , [register] | The stock supply forecast module takes forecast into account to compute |
| Inventory & logistics | stock_supply_production | present, not activated | ir, product, production, stock, stock_supply | The Stock Supply Production module adds automatic supply mechanisms via |
| Invoicing | account_invoice | **activated** | account, account_product, company, currency, ir, party, product, res | The *Account Invoice Module* adds the concept of invoicing to Tryton. |
| Invoicing | account_invoice_correction | **activated** | ir, account_invoice | The *Account Invoice Correction Module* adds a wizard which allows the |
| Invoicing | account_invoice_defer | present, not activated | account, account_invoice, company, ir | The *Account Invoice Defer Module* allow to defer the expense or the revenue of |
| Invoicing | account_invoice_factur_x | present, not activated | account, account_invoice, company, edocument_uncefact, ir, party | The *Account Invoice Factur-X Module* allows to generate invoices in `Factur-X |
| Invoicing | account_invoice_history | **activated** | account_invoice, party, , [register] | The *Account Invoice History Module* activates historization on the invoices. |
| Invoicing | account_invoice_line_standalone | present, not activated | account_invoice, ir | The *Account Invoice Line Standalone Module* allows creating invoice lines that |
| Invoicing | account_invoice_secondary_unit | present, not activated | account_invoice, ir, product | The *Account Invoice Secondary Unit Module* adds a secondary unit of measure to |
| Invoicing | account_invoice_stock | **activated** | account_invoice, stock, ir, product | The *Account Invoice Stock Module* links together invoice lines and stock |
| Invoicing | account_invoice_watermark | **activated** | account_invoice, ir | The *Account Invoice Watermark Module* adds a draft or paid watermark to the |
| Logistics carriers | carrier | present, not activated | country, ir, party, product, res | The *Carrier Module* adds the concept of carrier. |
| Logistics carriers | carrier_carriage | present, not activated | carrier, ir, stock, stock_shipment_cost | The *Carrier Carriage Module* extends the support of carrier by adding carriers |
| Logistics carriers | carrier_percentage | present, not activated | carrier, currency, ir, res | The *Carrier Percentage Module* adds a cost method based on percentage. |
| Logistics carriers | carrier_subdivision | present, not activated | carrier, country, ir | The *Carrier Subdivision Module* adds the subdivisions as criteria for carrier |
| Logistics carriers | carrier_weight | present, not activated | carrier, company, currency, ir, product, product_measurements, res | The *Carrier Weight Module* adds a cost method based on the weight. |
| Logistics carriers | customs | present, not activated | company, country, currency, ir, party, product, res | The *Customs Module* adds customs duties based on the tariff code. |
| Logistics carriers | incoterm | present, not activated | company, country, ir, party | This *Incoterm Model* is used to manage the `Incoterms |
| Manufacturing | quality | present, not activated | company, ir, product, res | The *Quality Module* enables quality to be controlled by configuring control |
| Marketing | marketing | present, not activated | ir, res | The *Marketing Module* defines the fundamentals for marketing modules. |
| Marketing | marketing_automation | present, not activated | ir, marketing, party, res, web_shortener | The *Marketing Automation Module* allows to automate marketing actions like |
| Marketing | marketing_campaign | present, not activated | ir, marketing | The *Marketing Campaign Module* helps collecting data about marketing campaigns. |
| Marketing | marketing_email | present, not activated | ir, marketing, party, res, web_user, web_shortener | The *Marketing Email Module* manages mailing lists. |
| Notifications | inbound_email | present, not activated | ir, res | The *Inbound Email Module* defines rules to apply to inbound emails. |
| Notifications | notification_email | **activated** | ir, res | The *Notification Email Module* allows you to define email templates that will |
| Organisation/HR | attendance | **activated** | ir, company | The *Attendance Module* allows tracking when employees arrive at, or leave, the |
| Organisation/HR | company | **activated** | currency, ir, party, res | The *Company Module* allows the business that is using Tryton to be |
| Organisation/HR | company_work_time | **activated** | company, ir | The *Company Work Time Module* allows companies to define how long a work day, |
| Parties | party | **activated** | country, ir, res | The *Party Module* is used to store and manage information about people, |
| Parties | party_avatar | present, not activated | ir, party, res | The *Party Avatar Module* adds an avatar to each party. |
| Parties | party_relationship | present, not activated | party | The *Party Relationship Module* allows to define different types of relations |
| Parties | party_siret | present, not activated | ir, party | The *Party SIRET Module* adds a `SIREN code |
| Payments | account_payment | **activated** | account, company, currency, ir, party, res | The *Account Payment Module* manages the receivable and payable payments. |
| Payments | account_payment_braintree | present, not activated | account, account_payment, currency, ir, party | The *Account Payment Braintree Module* allows receiving payments using |
| Payments | account_payment_check | present, not activated | ir, account_payment | The *Account Payment Check Module* allows managing and printing `checks |
| Payments | account_payment_clearing | **activated** | company, account, account_payment, ir | The *Account Payment Clearing Module* allows to generate account move when a |
| Payments | account_payment_sepa | present, not activated | account, account_payment, company, ir, bank, party | The *Account Payment SEPA Module* allows generating `SEPA |
| Payments | account_payment_sepa_cfonb | present, not activated | account_payment, account_payment_sepa, company, bank, party, , [register] | The *Account Payment SEPA CFONB Module* adds `CFONB |
| Payments | account_payment_stripe | present, not activated | account, account_payment, ir, party | The *Account Payment Stripe Module* allows receiving payments using `Stripe`_. |
| Procurement | purchase | **activated** | account, account_invoice, account_invoice_stock, account_product, company, currency, ir, party, product, res, stock | The *Purchase Module* provides everything that is required to create and |
| Procurement | purchase_amendment | **activated** | account_invoice, ir, purchase, purchase_history, stock | The purchase amendment module allows you to change purchases that are being |
| Procurement | purchase_blanket_agreement | present, not activated | ir, company, product, party, currency, purchase | The *Purchase Blanket Agreement Module* manages long-term contracts with |
| Procurement | purchase_history | **activated** | ir, purchase | The purchase history module activates the historization of the purchase and |
| Procurement | purchase_invoice_line_standalone | present, not activated | account_invoice_line_standalone, ir, party, purchase | The *Purchase Invoice Line Standalone Module* allows purchases to generate |
| Procurement | purchase_price_list | present, not activated | account, company, ir, party, product, product_price_list, purchase | The *Purchase Price List Module* allows price lists to be defined for |
| Procurement | purchase_product_quantity | present, not activated | ir, product, purchase, purchase_request | The *Purchase Product Quantity Module* permits to enforce the minimal and the |
| Procurement | purchase_request | **activated** | ir, party, product, purchase, stock | The *Purchase Request Module* provides everything needed to manage purchase |
| Procurement | purchase_request_quotation | **activated** | ir, company, currency, party, product, purchase, purchase_request | The *Purchase Request Quotation Module* allows users to ask quotations |
| Procurement | purchase_requisition | **activated** | company, currency, ir, party, product, purchase, purchase_request | The Purchase Requisition module allows users to create their purchase |
| Procurement | purchase_secondary_unit | present, not activated | account_invoice, ir, product, purchase, stock | The purchase secondary unit module adds a secondary unit of measure on purchase |
| Procurement | purchase_shipment_cost | present, not activated | carrier, currency, ir, product, res, stock, stock_shipment_cost | The purchase_shipment_cost module adds shipment cost to *Supplier Shipment*. |
| Product | product | **activated** | company, ir, res | The *Product Module* defines the essential concepts needed to describe |
| Product | product_attribute | present, not activated | ir, product | The *Product Attribute Module* adds attributes to product variants. |
| Product | product_classification | present, not activated | ir, product | The *Product Classification Module* provides the tools for other modules to |
| Product | product_classification_taxonomic | present, not activated | ir, product_classification | The Product Classification Taxonomic module adds the taxonomic classification |
| Product | product_cost_fifo | present, not activated | ir, product, stock | The Product Cost FIFO Module add a *FIFO* option in the Cost Method |
| Product | product_cost_history | present, not activated | ir, product, stock | The Product Cost History Module adds a *Cost History* relate on the product |
| Product | product_cost_warehouse | present, not activated | company, ir, product, res, stock | The *Product Cost Warehouse Module* allows the cost price of products to |
| Product | product_image | present, not activated | ir, product | The *Product Image Module* adds images to each product and variant. |
| Product | product_image_attribute | present, not activated | ir, product, product_attribute, product_image | The *Product Image Attribute Module* adds attributes to product images. |
| Product | product_kit | present, not activated | ir, product | The *Product Kit Module* adds kits and components to products. |
| Product | product_measurements | present, not activated | ir, product, res | The Product Measurements module adds this following measurements to Product: |
| Product | product_price_list | present, not activated | company, ir, product | The product price list module provides formula to compute prices per product or |
| Product | product_price_list_cache | present, not activated | ir, product, product_price_list | The *Product Price List Cache Module* pre-computes an stores prices for each |
| Product | product_price_list_dates | present, not activated | ir, product_price_list | The *Product Price List Dates Module* adds date range condition to the price |
| Product | product_price_list_parent | present, not activated | ir, product_price_list | The product_price_list_parent module adds a *Parent* to the price list and the |
| Product | production | present, not activated | company, ir, product, res, stock | The *Production Module* provides the fundamental concepts required for managing |
| Product | production_ethanol | present, not activated | ir, production, stock_ethanol | The *Production Ethanol Module* calculates the gain or loss of alcohol volumes |
| Product | production_outsourcing | present, not activated | ir, product, production, production_routing, purchase | The production outsourcing module allows to outsource production order per |
| Product | production_routing | present, not activated | ir, production | The *Production Routing Module* provides the fundamental concept for |
| Product | production_split | present, not activated | ir, production | The Production Split module adds on the production a wizard that allows to |
| Product | production_work | present, not activated | company, ir, product, production, production_routing, stock | The *Production Work Module* adds work orders and their associated costs for each |
| Product | production_work_timesheet | present, not activated | ir, production_routing, production_work, timesheet | The *Production Work Timesheet Module* records the time employees spend on |
| Projects | project | **activated** | company, company_work_time, ir, party, timesheet | The *Project Module* contains the basic concepts that are needed for managing |
| Projects | project_disbursement | **activated** | account, account_payment, account_statement, company, currency, ir, party, project, project_invoice | The *Project Disbursement Module* provides support for paying and invoicing |
| Projects | project_invoice | **activated** | currency, ir, project, project_revenue, timesheet, account, account_invoice, account_product, product | The Project Invoice module adds invoice methods on project. |
| Projects | project_plan | present, not activated | ir, company, project, timesheet | The Project Plan module adds planning features on top of the Project |
| Projects | project_revenue | **activated** | ir, project, timesheet, timesheet_cost, company, product | The project revenue module computes revenue and cost per task and project. |
| Projects | timesheet | **activated** | company, company_work_time, ir, res | The *Timesheet Module* allows to track the time employees spend on various |
| Projects | timesheet_cost | **activated** | ir, company, party, timesheet | The *Timesheet Cost Module* stores the cost price of each employee on each |
| Reference data | country | **activated** | ir, res | The *Country Module* provides the basic features needed to handle data |
| Sales | commission | present, not activated | account, account_invoice, account_product, company, ir, party, product, res | The *Commission Module* allows you to manage commission for sale's agent. |
| Sales | commission_waiting | present, not activated | account, account_invoice, commission, ir | The *Commission Waiting Module* allows an account move to be generated for each |
| Sales | sale | present, not activated | account, account_invoice, account_invoice_stock, account_product, company, country, currency, ir, party, product, res, stock | The *Sale Module* helps organise and manage sales made by the company. |
| Sales | sale_advance_payment | present, not activated | account, account_invoice, company, ir, res, sale | The *Sale Advance Payment Module* manages advance payments for sales. |
| Sales | sale_amendment | present, not activated | account_invoice, ir, sale, sale_history, stock | The sale amendment module allows you to change sales that are being processed |
| Sales | sale_blanket_agreement | present, not activated | ir, company, product, party, currency, sale | The *Sale Blanket Agreement Module* manages long-term contracts with customers |
| Sales | sale_complaint | present, not activated | account_invoice, company, ir, party, sale | The *Sale Complaint Module* handles complaints relating to sales. |
| Sales | sale_credit_limit | present, not activated | account_credit_limit, account_invoice, company, currency, ir, party, sale, , [register] | The *Sale Credit Limit Module* adds sales that have been confirmed but not yet |
| Sales | sale_discount | present, not activated | ir, product, sale | The sale_discount module adds discount on sale line. |
| Sales | sale_extra | present, not activated | company, ir, product, product_price_list, res, sale, sale_price_list | The sale_extra module allows to add extra line on sale based on criteria. |
| Sales | sale_gift_card | present, not activated | account, account_invoice, company, currency, ir, product, sale, stock | The *Sale Gift Card Module* manages the selling and redeeming of gift cards. |
| Sales | sale_history | present, not activated | ir, sale | The sale history module activates the historization of the sale and adds a |
| Sales | sale_invoice_date | present, not activated | ir, sale, party | The *Sale Invoice Date Module* fills the invoice date of invoices created by sales. |
| Sales | sale_invoice_grouping | present, not activated | ir, res, party, account_invoice, sale | The ``sale_invoice_grouping`` module adds an option to define how invoice lines |
| Sales | sale_opportunity | present, not activated | account_invoice, company, currency, party, product, sale | The *Sale Opportunity Module* helps manage leads and opportunities through to |
| Sales | sale_payment | present, not activated | account_invoice, account_payment, ir, res, sale | The sale_payment module extends *Sale* to allow payments prior to the creation |
| Sales | sale_point | present, not activated | account, account_product, company, ir, party, product, res, sale, stock | The *Sale Point Module* allows retail sales to be handled and recorded. |
| Sales | sale_price_list | present, not activated | company, ir, party, product_price_list, sale | The sale price list module adds support for price list on sale. |
| Sales | sale_product_customer | present, not activated | account_invoice, ir, product, sale, stock | The sale_product_customer module defines customer's names and |
| Sales | sale_product_quantity | present, not activated | ir, product, sale | The *Sale Product Quantity Module* permits to enforce the minimal and the |
| Sales | sale_product_recommendation | present, not activated | ir, product, sale | The *Sale Product Recommendation Module* provides facilities to implement |
| Sales | sale_product_recommendation_association_rule | present, not activated | ir, product, sale, sale_product_recommendation | The *Sale Product Recommendation Association Rule Module* implements |
| Sales | sale_project_task | present, not activated | currency, ir, product, project, sale | The *Sale Project Task Module* adds the option to create tasks when selling |
| Sales | sale_promotion | present, not activated | company, currency, ir, product, product_price_list, res, sale, sale_price_list | The sale_promotion module allows to apply promotions on sale based on criteria. |
| Sales | sale_promotion_coupon | present, not activated | company, ir, sale, sale_promotion | The sale_promotion_coupon module adds coupon to the promotions. |
| Sales | sale_promotion_coupon_payment | present, not activated | account_payment, ir, sale_promotion_coupon, , [register] | The *Sale Promotion Coupon Payment Module* includes the identical parties from |
| Sales | sale_rental | present, not activated | account, account_product, account_invoice, company, currency, ir, party, product, sale, stock | The *Sale Rental Module* manages rental order. |
| Sales | sale_rental_progress_invoice | present, not activated | account_invoice, ir, sale_rental | The *Sale Rental Progress Invoice Module* allow creating progress invoices for |
| Sales | sale_secondary_unit | present, not activated | account_invoice, ir, product, sale, stock | The sale secondary unit module adds a secondary unit of measure on sale lines. |
| Sales | sale_shipment_cost | present, not activated | account_invoice, carrier, currency, ir, product, res, sale, stock, stock_shipment_cost | The sale_shipment_cost module adds shipment cost for sale. |
| Sales | sale_shipment_grouping | present, not activated | ir, res, party, stock, sale | The ``sale_shipment_grouping`` module adds an option to define how stock moves |
| Sales | sale_shipment_tolerance | present, not activated | ir, sale, stock | The sale_shipment_tolerance modules adds under and over shipment tolerance on |
| Sales | sale_stock_quantity | present, not activated | product, sale, stock | The sale_stock_quantity module check the stock quantity of the products when |
| Sales | sale_subscription | present, not activated | account, account_invoice, company, currency, ir, product, res, sale | The sale subscription module defines subscription, services and recurrence rule |
| Sales | sale_subscription_asset | present, not activated | ir, sale_subscription, stock_lot | The sale subscription asset module adds the notion of asset to the sale |
| Sales | sale_supply | present, not activated | ir, purchase, purchase_request, sale, stock | The Sale Supply module adds a "supply on sale option" to purchasable products. |
| Sales | sale_supply_drop_shipment | present, not activated | company, ir, product, purchase, purchase_request, sale, sale_supply, stock | The Sale Supply Drop Shipment module adds a drop shipment option on product |
| Sales | sale_supply_production | present, not activated | ir, production, sale_supply | The Sale Supply Production module adds a "supply on sale" option to producible |
| Security | authentication_saml | present, not activated | ir, , [register] | The *Authentication SAML Module* allows delegating the user authentication to |
| Security | authentication_sms | **activated** | ir, res | The *Authentication SMS Module* allows users to authenticate using a code |
| Security | ldap_authentication | present, not activated | ir, res | The *LDAP Authentication Module* allows users to be authenticated using an |
| Security | user_role | **activated** | ir, res | The user_role module allows to assign roles to user instead of groups. |
| Stock valuation | account_stock_anglo_saxon | present, not activated | account, account_invoice, account_invoice_stock, account_product, account_stock_continental, ir, res | The *Account Stock Anglo-Saxon Module* adds the ability to use the anglo-saxon |
| Stock valuation | account_stock_continental | present, not activated | account, account_product, ir, product, res, stock | The *Account Stock Continental Module* provides the ability to use the |
| Stock valuation | account_stock_eu | present, not activated | account, company, country, currency, customs, ir, party, product, product_measurements, stock, stock_shipment_measurements | The *Account Stock EU Module* is used to generate the `Intrastat |
| Stock valuation | account_stock_eu_excise | present, not activated | account, account_product, company, country, currency, ir, party, product, product_measurements, stock | The *Account Stock EU Excise Module* is used to generate the `excise duties |
| Stock valuation | account_stock_landed_cost | present, not activated | account, account_invoice, ir, product, res, stock | The *Account Stock Landed Cost Module* allows the allocation of the landed |
| Stock valuation | account_stock_landed_cost_weight | present, not activated | account_stock_landed_cost, ir, product, product_measurements, stock_shipment_measurements, , [register] | The *Account Stock Landed Cost Weight Module* adds an allocation method based |
| Stock valuation | account_stock_shipment_cost | present, not activated | account, account_invoice, ir, product, stock, stock_shipment_cost | The *Account Stock Shipment Cost Module* allocates shipment cost based on |
| Stock valuation | account_stock_shipment_cost_weight | present, not activated | account_stock_shipment_cost, ir, stock_shipment_measurements, , [register] | The *Account Stock Shipment Cost Weight Module* adds the "By Weight" as |
| UI | dashboard | **activated** | ir, res | The *Dashboard Module* allows each user to configure a personal dashboard. |
| Web shop | web_shop | present, not activated | account, company, country, currency, ir, party, product, sale, stock, web_user | The *Web Shop Module* provides facilities to store configuration of online web |
| Web shop | web_shop_product_data_feed | present, not activated | ir, product, web_shop | The *Web Shop Product Data Feed Module* exposes products of web shop as data |
| Web shop | web_shop_shopify | present, not activated | account_payment, currency, ir, party, product, product_attribute, sale, sale_amendment, sale_payment, stock, web_shop | The *Web Shop Shopify Module* provides a way to manage `Shopify |
| Web shop | web_shop_vue_storefront | present, not activated | ir, party, product, sale, web_shop, web_user | The web_shop_vue_storefront module provides the back-end to integrate with `Vue |
| Web shop | web_shop_vue_storefront_stripe | present, not activated | account_payment_stripe, ir, sale_payment, web_shop, web_shop_vue_storefront | The web_shop_vue_storefront_stripe module provides support of `Stripe payment |
| Web shop | web_shortener | present, not activated | ir | The web_shortener module allows URLs to be shortened. It counts the number of |
| Web shop | web_user | present, not activated | ir, party | The *Web User Module* provides facilities to manage external users who are |

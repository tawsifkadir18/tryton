# 15 — Implementation Roadmap

Planning basis: realistic effort **566 person-days** (650.9 with 15% contingency), team of **4.5 FTE**, 18 productive days per FTE per month → **≈ 7 months** of delivery after contract signature, **≈ 8 months** with contingency. Optimistic 4.7 months; conservative 10.6 months. Source: `16_EFFORT_AND_COST_ESTIMATION.xlsx`.

These are estimates for planning, not commitments. They assume E-CASS provides decisions and data within agreed turnaround times (≤ 5 working days per sign-off).

## 1. Before contract (now → 31 Dec 2026)

| Date | Action | Owner |
|---|---|---|
| by 18 Dec | Decide bid / no-bid and the bidding entity (company, not an individual) | Management |
| **by 20 Dec** | Send clarification questions (doc 19) to tenders@e-cass.org | Bid manager |
| 20–28 Dec | Prepare technical proposal, compliance matrix (doc 09), price (doc 16), implementation plan (this doc), SLA | Bid team |
| 28–30 Dec | Internal review: no over-claiming; every "Compliant" row has evidence | QA / reviewer |
| **31 Dec** | Submit (letterhead, signed, validity period, authorised representative) | Management |
| If shortlisted | Live demo rehearsal on a **8.0 LTS** demo instance hosted in the cloud, with workarounds labelled | Consultants |

## 2. Delivery phases

| Phase | Content | Realistic duration (months) | Main deliverables | Exit criterion |
|---|---|---|---|---|
| P1 | Assessment and local deployment | 0.5 (largely done) | This assessment pack | Confirmed scope |
| P2 | Needs assessment, standard module activation and financial configuration | 1.0 | Design document: CoA, dimensions, journals, banks, currencies, roles, approval matrix | Design sign-off by Finance Manager |
| P3 | Grant, donor and fund accounting (CM-01, CM-02) | 1.5 | Grant register, fund releases | Scenario tests pass; E-CASS walkthrough |
| P4 | Budget control, approvals/SoD, audit (CM-03, CM-04, CM-09) | 2.0 | Enforced budgets, approval engine, value history | T12, T14b, T14c, T04b, T08c, T15b re-run **PASS** |
| P5 | Advances, AP extensions, treasury, assets, payroll or payroll integration (CM-05, 13, 12, 10, 06) | 2.5 | Advance lifecycle, vouchers, WHT, imprest, asset register | Scenario tests pass |
| P6 | Reports and dashboards (CM-07, CM-08) | 1.5 | Cash-flow, net assets, donor templates, XLSX output, KPI boards | Reports reconcile to TB |
| P7 | Security enhancement (CM-11 + hardening) | 0.5 | MFA, password policy, alerts | Security checklist + independent test |
| P8 | Cloud infrastructure (runs alongside P4–P6) | 1.0 | Production + staging, backups, monitoring, DR runbook | Restore test passed |
| P9 | Data migration and financial validation | 1.0 | Opening balances, open items, assets, grants | TB at cut-over agrees to legacy, signed |
| P10 | System testing and UAT | 1.5 | Test report, defect log | UAT sign-off |
| P11 | Training, documentation, handover | 1.0 | Manuals, 6 audience trainings, recordings, attendance records | Operational acceptance |

The months add up to more than 7 because phases overlap. P3–P7 run partly in parallel with two developers, and P8 runs alongside P4–P6.

## 3. Indicative schedule (start = contract signature, month 0)

```mermaid
gantt
  dateFormat  YYYY-MM-DD
  title Realistic plan (assumes signature 1 Feb 2027)
  section Design
  P2 Needs & configuration      :p2, 2027-02-01, 30d
  section Custom modules
  P3 Grants & funds             :p3, after p2, 45d
  P4 Budget control, SoD, audit :p4, 2027-03-15, 60d
  P5 Advances, AP, treasury, assets, payroll :p5, 2027-04-01, 75d
  P6 Reports & dashboards       :p6, 2027-05-15, 45d
  P7 Security                   :p7, 2027-06-01, 15d
  section Platform
  P8 Cloud infrastructure       :p8, 2027-03-15, 30d
  section Go-live
  P9 Migration & validation     :p9, 2027-06-15, 30d
  P10 SIT & UAT                 :p10, 2027-07-01, 45d
  P11 Training & handover       :p11, 2027-08-01, 30d
  Go-live (start of fiscal period) :milestone, 2027-09-01, 0d
```

Go-live is best aligned to the start of a month (ideally a quarter) to simplify cut-over. The signature date is an assumption.

### Phased go-live alternative (lower risk)

1. **Release 1 (≈ month 4):** core GL, AP, bank, multi-currency, dimensions, standard budgets (report-only), CM-04 approvals, CM-09 audit, security, hosting. This is usable accounting with proper controls.
2. **Release 2 (≈ month 7):** grants, funds, budget enforcement, advances, donor reports, dashboards.
3. **Release 3 (optional):** payroll / payroll integration, treasury forecast.

This option lets E-CASS start on a controlled ledger early, but it must be agreed against the RFQ acceptance clause in §7 ("not accepted solely because user accounts have been created").

## 4. Payment milestones (mapping to RFQ §15)

| RFQ milestone | % | Proposed acceptance evidence |
|---|---|---|
| Mobilisation and approved configuration | 20% | P2 design document signed; staging environment live |
| Implementation, configuration and data migration | 30% | P3–P6 modules accepted in staging; P9 migration rehearsal reconciled |
| UAT, commissioning and training | 30% | UAT sign-off; training attendance records |
| Final handover, documentation, operational acceptance | 20% | 1 clean month-end close in production; documentation delivered |

Vendor cash-flow risk: most of the development effort (P3–P6, P8, P9) is delivered before the second payment is due, with only the 20% mobilisation payment received. Consider proposing a different split or monthly instalments for development.

## 5. Team composition (4.5 FTE average)

| Role | FTE | Responsibilities |
|---|---|---|
| Project manager / business analyst | 0.75 | Plan, RAID log, requirement sign-offs, steering committee |
| Finance functional consultant (ACCA/CPA, NGO experience) | 1.0 | CoA and dimension design, accounting policies with E-CASS's auditor, test cases, UAT, training |
| Senior Tryton/Python developer (lead) | 1.0 | Architecture of `ecass_*` modules, CM-03/CM-04, code review |
| Tryton/Python developer | 1.0 | CM-01/02/05/07/10/12/13, reports, migration scripts |
| DevOps / security engineer | 0.25 | Cloud, TLS, backups, monitoring, CM-11, DR test |
| QA / trainer | 0.5 | Automated scenarios, regression, manuals, training sessions |

Optional: a payroll specialist (if CM-06 is chosen) and an independent penetration tester (fixed-price engagement).

## 6. Governance

- Steering committee monthly (E-CASS Executive Director, Finance Manager, vendor PM).
- Weekly working session with Finance during P2–P6.
- Change control: any scope beyond doc 09 goes through change requests with effort and cost.
- RAID log (risks, assumptions, issues, decisions) maintained by the vendor PM.

## 7. Key risks to schedule

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Late decisions on approval matrix, CoA, donor formats | High | High | Templates + deadlines in P2; escalation to steering committee |
| Data quality of legacy records | Medium | High | Early data profiling; two migration rehearsals |
| Payroll rules uncertain (South Sudan) | High | Medium | External payroll + GL import (recommended) |
| Limited Tryton-skilled developers | Medium | High | Name the team in the bid; partner with an established Tryton service provider |
| Connectivity in field offices | Medium | Medium | Lightweight web client; offline voucher fallback; sync procedures |
| Custom-module upgrade burden | Medium | Medium | LTS only; tests; upstream generic features |

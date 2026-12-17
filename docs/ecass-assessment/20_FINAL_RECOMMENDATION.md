# 20 — Final Recommendation

## Recommendation: **PROCEED WITH CONDITIONS**

Bid for E-CASS/RFQ/FIN-SYS/2026/001 with a Tryton **8.0 LTS**-based solution **only if all five conditions below are met by the bid date (31 Dec 2026)**. If conditions 1 or 2 cannot be met, do **not** bid as a prime contractor. Consider instead joining a consortium with an established Tryton or NGO-ERP provider, or recommending a commercial NGO-focused product.

| # | Condition | Why |
|---|---|---|
| 1 | The bid is submitted by a **registered company** with demonstrable ERP/finance-system implementation references, alone or in a consortium with an experienced Tryton service provider | RFQ §2/§10: individuals not intended; 10% of score on experience/references |
| 2 | The price fits E-CASS's budget. Realistic implementation is ≈ **$181k** (≈ $208k with contingency) at the assumed $320/day; confirm via clarification Q-01, or offer a phased scope | Commercial competitiveness is 15% of the score; an NGO budget may be much smaller |
| 3 | The compliance matrix is submitted **honestly**: 72 software rows as Custom Development and 9 as Third-Party Integration, with delivery phase and price per module | RFQ requires classification and disclosure; the demo would expose any over-claiming |
| 4 | Before the demonstration, at least a **minimal version of the critical gaps** is built: budget block with override (CM-03), creator≠approver SoD (CM-04), advance → liquidation (CM-05), one donor report (CM-07); and the demo runs on **8.0 LTS** in the cloud | §12 demo needs these steps on a "functioning version"; static workarounds would fail |
| 5 | Payroll is offered as an **external payroll + GL import** (or excluded and declared), not as an untested custom payroll engine | Payroll is "should"; South Sudan statutory rules carry legal risk |

## Why not a plain "Proceed"

- The RFQ's most specific "must" sentences are exactly where Tryton is weakest: §5.4 budget prevention (T12 GAP), §5.14 SoD (T14b/T14c GAP), §5.11 advances (workaround only), §5.3 grants, and §5.12 donor reports (not available).
- Measured position today: **48.1%** of software requirements met and verified (115 of 239). With configuration of standard features, **66.1%** of software requirements are Compliant or Configurable. The rest needs ≈ 287 person-days of custom modules.
- There is no off-the-shelf Tryton NGO edition to point to as a reference.

## Why not "Alternative"

- The accounting core is solid and verified: double-entry integrity, immutability, periods, multi-currency with realised FX, bank reconciliation, analytic dimensions without duplication, attachments, audit log, access control, login protection (22 PASS).
- There are no licence fees and low lock-in (GPL + PostgreSQL), which directly answers §6.4 data ownership and the TCO criterion.
- All gaps are buildable as clean extension modules without modifying core (`Not Available` = 0).

## When "Alternative" is the better advice

Recommend a commercial NGO-oriented finance system instead if any of these is true:
- E-CASS's budget is below roughly $60–80k for implementation (it is unrealistic to build the custom modules properly for that).
- E-CASS needs everything at go-live within 3–4 months.
- The bidder cannot field at least two developers experienced with Tryton plus a qualified accountant for design and testing.

## Immediate next steps

1. Decide bid/no-bid and the bidding entity — **by 18 Dec**.
2. Send the clarification questions (doc 19) — **by 20 Dec**.
3. Approach one or two Tryton service providers for partnership/subcontracting (tryton.org/service-providers) — by 22 Dec.
4. ~~Rebuild the demo on 8.0 LTS~~ (done locally on 16 Dec 2026, see doc 05 §7). Host it with TLS, report ISS-20 upstream, label workarounds — before any shortlisting call.
5. Finalise price from doc 16 with real day rates and a contingency policy; prepare the technical proposal using docs 02, 09, 11, 12, 13, 15 and 18.
6. Start CM-03/CM-04/CM-05 prototypes only after a bid decision. Per the assessment brief, none of the custom functionality has been implemented yet.

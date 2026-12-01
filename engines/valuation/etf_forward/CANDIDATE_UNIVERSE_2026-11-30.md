# Candidate ETF comparison universe — November 30, 2026

**Status:** scope candidate manifest, NOT an issuer holdings snapshot, persistent ETF registry, ranking, or source-verified 2027/2028 earnings valuation. Owner B04; issue #126; PR #127. Read-only lookup targets for B00/B02/B03. The full fund universe and any future canonical symbols/holdings registry remain owned by B00's architecture decisions.

**User-nominated symbols:** EWY, XLK, VGT, ARKK, ARKQ, QTUP, ARKVX, ARKW, IGV, BOTZ, QQQD.

| Symbol | Wrapper / strategy | Comparison cohort | Treatment in B04 | Verification source |
|---|---|---|---|---|
| EWY | iShares MSCI South Korea ETF, country equity | Korean memory/AI supply chain + country and KRW FX | Eligible long-only ETF benchmark after dated constituent/FX reconciling | https://www.ishares.com/us/products/239681/ishares-msci-south-korea-capped-etf |
| XLK | State Street Technology Select Sector SPDR, US technology sector | Cap-weight US IT | Eligible long-only benchmark | https://www.ssga.com/us/en/intermediary/etfs/state-street-technology-select-sector-spdr-etf-xlk |
| VGT | Vanguard Information Technology ETF, US IT equity | US IT broader constituent universe | Eligible long-only benchmark | https://investor.vanguard.com/investment-products/etfs/profile/vgt |
| ARKK | ARK Innovation ETF, actively managed disruptive innovation | High-beta thematic innovation | Eligible active long-only benchmark; historical weights critical | https://www.ark-funds.com/our-etfs |
| ARKQ | ARK Autonomous Technology & Robotics ETF, active | Robotics/autonomy/industrial AI | Eligible active long-only benchmark | https://www.ark-funds.com/our-etfs |
| QTUP | Defiance Pure Quantum ETF, active; direct and synthetic derivatives | Quantum pure-play / speculative | **Conditional**: requires swap/cash/negative-balance accounting, cannot use equity-only look-through model | https://www.defianceetfs.com/qtup/ |
| ARKVX | ARK Venture & Innovation Fund; closed-end **interval fund**, not exchange-traded ETF | Public/private venture economic exposure | **Separate interval-fund cohort**: no intraday ETF NAV arbitrage or ordinary daily ETF trading assumptions; private marks and restricted liquidity must be modeled | https://shares.arkventurefunds.com/funds/index.html |
| ARKW | ARK Next Generation Technology ETF, active | Internet/AI platforms/digital assets | Eligible active long-only benchmark after economic exposure audit | https://www.ark-funds.com/our-etfs |
| IGV | iShares Expanded Tech-Software Sector ETF | Software infrastructure / enterprise applications | Eligible long-only ETF benchmark | https://www.ishares.com/us/products/239750/ishares-north-american-techsoftware-etf |
| BOTZ | Global X Robotics & Artificial Intelligence ETF | Robotics/automation | Eligible long-only ETF benchmark | https://www.globalxetfs.com/funds/botz/ |
| QQQD | Direxion Daily Magnificent 7 Bear 1X ETF, **daily inverse** | Short-term hedge/regime control | **Exclude from multi-year long-only earnings-P/E ranking**. Compare in a distinct daily resetting inverse-strategy / hedge cohort. | https://www.direxion.com/all-etfs |

**Important source evidence:** Direxion's SEC summary prospectus confirms QQQD targets -100% of the Magnificent Seven index **daily**, so returns over longer periods need not equal inverse cumulative index return: https://www.sec.gov/Archives/edgar/data/1424958/000119312526078565/d78183d497k.htm . Cboe confirms QTUP can use synthetic options/swaps: https://www.cboe.com/us/equities/listings/listed_products/symbols/QTUP/ . ARK's own fund materials identify ARKVX as a closed-end interval fund, with venture valuation, restricted redemption and fee assumptions not comparable to ETF exchange prices: https://shares.arkventurefunds.com/funds/index.html .

## Selection and maturity rules

1. No symbol is promoted to a verified holdings/valuation snapshot by this document. Ingest only independently issuer-verified, effective/available-dated holdings, FX and CY2027/2028 earnings vintages through approved B00/B02/B03 source contracts (#128). No synthetic data presented as observed.
2. Deduplicate economic overlap: cap-weight IT overlaps XLK/VGT/QQQ; Korea EWY overlaps individual Samsung/SK hynix basket exposure; actively managed ARK funds may overlap each other. Compute actual weight intersection only from same-date holdings.
3. Keep **long-only equities**, **derivative/swap-based funds**, **inverse resetting strategies**, and **interval/venture funds** in separate model families; do not apply `lookthrough.calculate` to unsupported derivatives, negative cash or private marks.
4. Produce independent 2027 and 2028 risk-adjusted company-portfolio vs ETF comparisons after all acceptance gates. Emerging quantum exposures with losses may have nonmeaningful forward P/E: do not force a multiple.
5. No expansion to ingestion/service/ETF registry or another GitHub issue/branch from B04. This is a local candidate-research design under the existing exclusive subtree.

**Next action:** B00 #128 assigns approved source snapshot ownership and model contract for QTUP swaps, ARKVX private holdings/interval liquidity and QQQD daily-reset risk; B04 first consumes verified dated long-only snapshots for EWY/XLK/VGT/ARKK/ARKQ/ARKW/IGV/BOTZ. B01 independently tests any subsequent code changes at exact PR head. No merge without user authorization.

# Marketing attribution · NovaTech

[![CI](https://github.com/amaral-code/marketing-attribution/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/marketing-attribution/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/marketing-attribution)](https://github.com/amaral-code/marketing-attribution/releases)

[Português](README.md)

This is project 26 of the series.

## Explain it in 1 minute

1. **Problem:** every attribution model gives a different answer, and none is checked against true channel effects. Last touch credits brand-search ads that show up only after the decision.
2. **Decision:**
   - a planted truth;
   - 5 models: 3 rule-based in DuckDB SQL, plus Markov and Shapley implemented here;
   - every model judged by the same budget rule.
3. **Engineering:**
   - journeys built from real generator fields;
   - Markov checked by hand and against 20k random walks;
   - 50 repetitions across 3 scenarios;
   - the protocol committed before any code.
4. **Proof:**
   - First touch and Shapley reach 100% of the best possible gain; last touch reaches 48%.
   - Cutting half of the events budget is the call of 4 of 5 models and of the truth.
5. **What went wrong:**
   - Markov also fell for the trap (79%).
   - Dropping non-converting journeys, expected to hurt Markov, did not.

NovaTech spent **R$ 1.52M across 7 channels** over 4 years. This repo compares 5 attribution models against a **known, planted truth** and measures the true revenue gained by following each one's budget advice. The models are first touch, last touch and linear (SQL in DuckDB), plus Markov removal effect and Shapley (implemented here).

**Setup.**
- Journeys (6.6 touches per lead) are built from the generator's real lead fields.
- Each channel has a planted effect on purchase probability. Brand-search Google Ads has almost none, yet it is the last touch for 77% of demo requesters.
- The truth is the drop in expected revenue when a channel is removed.
- Every model goes through the same budget rule: move 20% from the worst-ROI channels to the best.
- There are 50 repetitions, and the [protocol](docs/protocolo.md) was committed before any code.
- Markov is checked by hand and against 20,000 random walks; Shapley by hand and by efficiency.

**Results.**

| Model | Gain, % of best possible | Share error (pp) | Google Ads share |
| --- | ---: | ---: | ---: |
| First touch | 100% | 4.2 | 21% |
| Shapley | 100% | 5.2 | 18% |
| Linear | 90% | 8.4 | 14% |
| Markov | 79% | 5.6 | 22% |
| Last touch | 48% | 13.0 | 36% |
| *Truth* | | | *15%* |

- Last touch moves R$ 189k into Google Ads. Markov is also fooled, by the Google Ads → sale transition.
- Without the late-position trap, Markov reaches 100%.
- Provoked failure: keeping only converting journeys did **not** hurt Markov. It reached 100%, and its error fell to 4.2 pp, because removal then ignores order.

**Recommendation.**
- Cut half of the events budget (R$ 918 per lead): 4 of 5 models and the truth agree.
- Move the money mainly to webinars (R$ 126 per lead).
- Do not shift budget to Google Ads on last-touch evidence; run a geo or time holdout first.
- The best reallocation raises expected revenue by 50%, but that size is driven by the assumed spend response (exponent 0.7). The model comparison is the takeaway, not the 50%.

**Limits.**
- The truth is planted and measured by removal, which favors Markov.
- The spend response is an assumption.
- The budget rule is coarse.
- The dashboard ships as a Tableau/Power BI-ready CSV, not a published workbook.
- No attribution model measures causation; only randomized tests do.

Decisions: [docs/decisoes.md](docs/decisoes.md). Runbook: [docs/runbook.md](docs/runbook.md).

## License

MIT

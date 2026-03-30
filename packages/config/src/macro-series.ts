export const macroSeriesCatalog = [
  {
    key: "us10y",
    source: "fred",
    sourceSeriesId: "DGS10",
    label: "U.S. 10Y Treasury Yield",
    unit: "percent"
  },
  {
    key: "dxy_proxy",
    source: "fred",
    sourceSeriesId: "DTWEXBGS",
    label: "Trade Weighted U.S. Dollar Index",
    unit: "index"
  },
  {
    key: "vix",
    source: "fred",
    sourceSeriesId: "VIXCLS",
    label: "VIX",
    unit: "index"
  },
  {
    key: "wti",
    source: "fred",
    sourceSeriesId: "DCOILWTICO",
    label: "WTI",
    unit: "usd_per_barrel"
  },
  {
    key: "natural_gas",
    source: "eia",
    sourceSeriesId: "NG.RNGWHHD.D",
    label: "Henry Hub Spot",
    unit: "usd_per_mmbtu"
  },
  {
    key: "copper",
    source: "fred",
    sourceSeriesId: "PCOPP_USD",
    label: "Copper",
    unit: "usd_per_metric_ton"
  },
  {
    key: "crack_spread_321",
    source: "eia",
    sourceSeriesId: "PET.R321US2.D",
    label: "3:2:1 Crack Spread Proxy",
    unit: "usd_per_barrel"
  }
] as const;

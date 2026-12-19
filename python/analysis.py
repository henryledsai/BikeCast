"""Day-ahead evaluation. Each feature is available before midnight."""

import numpy as np, pandas as pd, zipfile
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
from sklearn.metrics import mean_pinball_loss


def features(s):
    i = s.index
    f = pd.DataFrame(
        dict(hour=i.hour, dow=i.dayofweek, month=i.month, year=i.year), index=i
    )
    for k in [24, 168, 336, 504, 672]:
        f[str(k)] = s.shift(k)
    f["typical"] = f[["168", "336", "504", "672"]].median(axis=1)
    for k in (24, 168):
        f["history" + str(k)] = (
            s.shift().rolling(k, min_periods=1).mean().reindex(i.normalize()).values
        )
    return f


def score(y, p):
    return [
        round(np.abs(y - p).mean(), 3),
        round(100 * np.abs(y - p).sum() / y.sum(), 3) if y.sum() else None,
    ]


def cost(y, p, c):
    return np.maximum(y - p, 0) * c + np.maximum(p - y, 0)


def run():
    raw = pd.read_csv(zipfile.ZipFile("data/bike.zip").open("hour.csv"))
    raw.index = pd.to_datetime(raw.dteday) + pd.to_timedelta(raw.hr, unit="h")
    assert (
        raw.index.is_unique
        and raw.index.is_monotonic_increasing
        and raw.cnt.notna().all()
        and raw.cnt.min() >= 0
    )
    s = raw.cnt.asfreq("h")
    X = features(s)
    X["holiday"] = raw.holiday
    # Day-level calendar flag, including hours absent from the source
    X["holiday"] = X.holiday.groupby(X.index.normalize()).transform("max")
    end = s.index[-1].normalize() - pd.Timedelta(days=s.index[-1].weekday())
    if s.index[-1].weekday() == 6 and s.index[-1].hour == 23:
        end += pd.Timedelta(days=7)
    frames = []
    for w in range(12, 0, -1):
        start = end - pd.Timedelta(weeks=w)
        train = (X.index < start) & s.notna()
        batch = X.loc[start : start + pd.Timedelta(hours=167)]
        fallback = s[train].groupby(s[train].index.hour).median()
        out = pd.DataFrame(dict(y=s.loc[batch.index], week=w), index=batch.index)
        for label, col in [("lag", "168"), ("median", "typical")]:
            out[label] = batch[col].fillna(
                pd.Series(batch.index.hour, index=batch.index).map(fallback)
            )
        for q in (None, 0.1, 0.5, 0.9):
            model = HGB(
                loss="poisson" if q is None else "quantile",
                quantile=q,
                max_iter=85,
                max_leaf_nodes=20,
                early_stopping=False,
                random_state=42,
            )
            out["mean" if q is None else "q" + str(int(q * 100))] = (
                model.fit(X[train], s[train]).predict(batch).clip(0)
            )
        frames.append(out)
    data = pd.concat(frames)
    cols = ["q10", "q50", "q90"]
    cross = int((np.diff(data[cols], axis=1) < 0).any(axis=1).sum())
    data[cols] = np.sort(data[cols].values, axis=1)
    test = data[data.week <= 8]
    dev = data[data.week > 8].dropna()
    v = test.dropna()
    methods = ["lag", "median", "mean", "q50"]

    def evaluate(df):
        return {key: score(df.y, df[key]) for key in methods}

    def errors(d):
        return [evaluate(a) for _, a in d]

    peak = v[v.index.hour.isin([7, 8, 9, 16, 17, 18])]
    daily = {
        str(k.date()): round(abs(a.y - a["mean"]).mean(), 2)
        for k, a in v.groupby(v.index.normalize())
    }
    metrics = dict(
        rows=len(raw),
        missing=int(s.isna().sum()),
        dev=errors(dev.groupby("week", sort=False)),
        test=evaluate(v),
        n=len(v),
        peak=evaluate(peak),
        peak_n=len(peak),
        hour=errors(v.groupby(v.index.hour)),
        working=errors(v.groupby(raw.workingday.reindex(v.index))),
        coverage=float(v.y.between(v.q10, v.q90).mean()),
        width=float((v.q90 - v.q10).mean()),
        pinball=[
            mean_pinball_loss(v.y, v[k], alpha=q) for k, q in zip(cols, [0.1, 0.5, 0.9])
        ],
        crossings_12weeks=cross,
        worst=max(daily, key=daily.get),
        daily=daily,
        lag_wins=[
            str(k.date())
            for k, a in v.groupby(v.index.normalize())
            if abs(a.y - a.lag).mean() < abs(a.y - a["mean"]).mean()
        ],
        costs={
            str(c): {
                k: float(cost(v.y, v[k].round(), c).sum())
                for k in ["q10", "q50", "q90", "lag"]
            }
            for c in [1, 3, 9]
        },
    )
    test.to_csv("reports/forecast.csv", index_label="time")
    values = test[["y", "lag", "median", "mean", *cols]].round(3)
    return metrics, dict(
        days={
            str(k.date()): a.astype(object).where(a.notna(), None).values.tolist()
            for k, a in values.groupby(values.index.normalize())
        }
    )

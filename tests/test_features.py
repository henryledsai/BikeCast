from python.analysis import *


def test_future():
    s = pd.Series(
        np.arange(1000.0), index=pd.date_range("2020-01-01", periods=1000, freq="h")
    )
    row = features(s).iloc[720:744]
    s.iloc[720:] = 9999
    pd.testing.assert_frame_equal(row, features(s).iloc[720:744])


def test_hole():
    s = pd.Series(
        np.arange(800.0), index=pd.date_range("2020-01-01", periods=800, freq="h")
    )
    s = s.drop(s.index[695]).asfreq("h")
    assert features(s)["24"].iloc[720] == 696 and np.isnan(features(s)["24"].iloc[719])


def test_zero():
    assert score(np.zeros(2), np.ones(2))[1] is None


def test_cost():
    assert cost(np.array([5, 1]), np.array([2, 3]), 4).sum() == 14


def test_holdout():
    d = pd.read_csv("reports/forecast.csv")
    assert (
        len(d) == 8 * 168
        and d.week.nunique() == 8
        and d.y.notna().sum() == 1340
        and (d.q10 <= d.q50).all()
        and (d.q50 <= d.q90).all()
    )

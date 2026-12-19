SELECT hour(time) AS hr, count(*) AS observations,
       avg(abs(y - lag)) AS baseline, avg(abs(y - "mean")) AS model_mae,
       avg("mean" - y) AS bias
FROM holdout GROUP BY 1 ORDER BY 1;

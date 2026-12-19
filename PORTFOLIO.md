# BikeCast · Henry Le

Python · Gradient boosting · Forecasting

Dự báo nhu cầu thuê xe 24 giờ tới. So sánh mô hình với cùng giờ tuần trước và khám phá chi phí giả định khi dự báo thừa hoặc thiếu.

How much does a better demand forecast help when shortage and excess capacity have different costs?

Day-ahead hourly bike demand forecasting, quantile bands and capacity trade-offs.

On 1,340 observed test hours, MAE fell from 71.47 rentals for the weekly lag and 63.93 for the four-week median to 45.19 for boosting. WAPE was 24.07%. [Hourly results](reports/forecast.csv)

[Method and limitations](README.md) · [Results](reports/metrics.json) · [Demo](https://henryledsai.github.io/BikeCast/)

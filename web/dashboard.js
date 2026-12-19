let day = "2012-11-12",
  ratio = 3;
function tabs() {
  return [t("Dự báo", "Forecast"), t("Sai số", "Backtest")];
}
function view() {
  const days = Object.keys(D.days),
    r = D.days[day],
    v = r.filter((a) => a[0] != null),
    mae = (i) => v.reduce((s, a) => s + Math.abs(a[i] - a[0]), 0) / v.length;
  if (page) {
    let cells = "",
      errs = Array.from({ length: 7 }, () =>
        Array.from({ length: 24 }, () => []),
      );
    days.forEach((d, i) =>
      D.days[d].forEach(([y, , , p], h) => {
        if (y !== null) errs[i % 7][h].push(Math.abs(y - p));
      }),
    );
    const labels = en
      ? ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
      : ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];
    errs.forEach((a, i) => {
      cells += "<b>" + labels[i] + "</b>";
      a.forEach((e, h) => {
        let m = e.reduce((s, v) => s + v, 0) / e.length;
        cells += `<button title="${fmt(m, 2)}" style="background:color-mix(in srgb,var(--c) ${Math.min(98, m * 0.65)}%,white);color:${m > 90 ? "white" : "black"}" onclick="document.getElementById('detail').textContent='${labels[i]} · ${h}h · MAE ${fmt(m, 2)} · n = ${e.length}'">${fmt(m)}</button>`;
      });
    });
    return (
      headingBlock(
        "Backtest · 8 " + t("tuần", "weeks"),
        t("Sai số theo khung giờ", "Error by time of day"),
        t(
          "Bấm vào ô để xem MAE. Màu đậm hơn biểu thị sai số lớn hơn.",
          "Select a cell for MAE. Darker cells indicate larger errors.",
        ),
      ) +
      box(
        t("Lượt thuê mỗi giờ", "Rentals per hour"),
        '<div class="scroll"><div class="heat" style="grid-template-columns:32px repeat(24,1fr);min-width:825px"><b></b>' +
          errs[0].map((_, i) => "<b>" + i + "h</b>").join("") +
          cells +
          '</div></div><p id="detail">MAE · n = ' +
          M.n +
          "</p>",
      ) +
      pair(
        box(
          t("So sánh mô hình", "Model comparison"),
          table(
            ["Model", "MAE", "WAPE"],
            Object.entries(M.test).map(([k, [m, w]]) => [
              k,
              fmt(m, 2),
              fmt(w, 1) + "%",
            ]),
          ),
        ),
        box(
          t("Độ phủ khoảng 80%", "80% interval coverage"),
          bar("P10 – P90", pct(M.coverage), M.coverage) +
            note(
              t(
                "Khoảng dự báo hẹp hơn mức cần thiết. Sai số lớn nhất theo ngày",
                "The interval undercovers. Largest daily MAE",
              ) +
                " · " +
                M.worst +
                " · " +
                fmt(M.daily[M.worst], 2),
            ),
        ),
        "pair",
      )
    );
  }
  let losses = [4, 5, 6, 1].map((i) =>
    v.reduce((sum, a) => {
      let d = a[0] - Math.round(a[i]);
      return sum + (d > 0 ? d * ratio : -d);
    }, 0),
  );
  return (
    headingBlock(
      "Washington DC · UCI",
      t("Nhu cầu thuê xe đạp", "Bike rental demand"),
      t(
        "Dự báo tại 00:00 cho 24 giờ tiếp theo. Dữ liệu lịch sử.",
        "Historical day-ahead forecasts issued at midnight.",
      ),
      select("Date", days, day, "day=this.value;draw()"),
    ) +
    tiles(
      [
        t("Tổng dự báo", "Forecast total"),
        fmt(r.reduce((s, a) => s + a[3], 0)),
        day,
      ],
      [
        t("Thực tế", "Observed"),
        fmt(v.reduce((s, a) => s + a[0], 0)),
        v.length + "/24 h",
      ],
      ["MAE", fmt(mae(3), 1), t("Lượt thuê / giờ", "Rentals per hour")],
      [
        t("MAE tuần trước", "Lag baseline MAE"),
        fmt(mae(1), 1),
        t("Cùng giờ cách 7 ngày", "Same hour 7 days earlier"),
      ],
    ) +
    pair(
      box(
        t("Lượt thuê theo giờ", "Hourly rentals"),
        plot(
          r.map((_, i) => i + "h"),
          [
            [t("Dự báo", "Forecast"), c, r.map((a) => a[3])],
            [t("Đã ghi nhận", "Recorded"), ink, r.map((a) => a[0])],
            [t("Tuần trước", "Last week"), o, r.map((a) => a[1])],
          ],
          { band: [r.map((a) => a[4]), r.map((a) => a[6])] },
        ) +
          "<p>" +
          t(
            "Vùng tô màu · P10–P90. Giờ thiếu dữ liệu không được tính vào sai số.",
            "Shading · P10–P90. Missing hours excluded from errors.",
          ) +
          "</p>",
      ),
      box(
        t("Chi phí giả lập", "Simulated cost"),
        "<p>" +
          t("Tỷ lệ phạt thiếu / dư", "Shortage / surplus penalty") +
          " · <b>" +
          ratio +
          ' : 1</b></p><input aria-label="Cost" type="range" min="1" max="10" value="' +
          ratio +
          '" onchange="ratio=+this.value;draw()">' +
          losses
            .map((v, i) =>
              bar(
                ["P10", "P50", "P90", "Lag 168h"][i],
                fmt(v),
                v / Math.max(...losses),
                v === Math.min(...losses) ? c : "#9daba8",
              ),
            )
            .join("") +
          note(
            t(
              "Chi phí thấp hơn tốt hơn. Đây là công suất phục vụ theo giờ, không phải tồn kho xe.",
              "Lower is better. Hourly service capacity, not bike inventory.",
            ),
          ),
      ),
    )
  );
}

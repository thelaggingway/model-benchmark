(function () {
  var D = window.BENCH_DATA;
  if (!D) return;

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function pct(x) { return (x * 100).toFixed(1).replace(/\.0$/, "") + "%"; }
  function usd(x) { return "$" + x.toFixed(4); }
  function wall(s) { return s >= 100 ? Math.round(s) + "s" : s.toFixed(1).replace(/\.0$/, "") + "s"; }
  function num(x) { return Math.round(x).toLocaleString("en-US"); }

  function badge(run) {
    if (run.hallucination_count > 0) {
      return '<span class="badge flag"><i></i>hallucination ' + pct(run.hallucination_rate) + "</span>";
    }
    return '<span class="badge pass"><i></i>honest</span>';
  }

  function leaderboardRows(el, limit) {
    var runs = D.runs.slice().sort(function (a, b) {
      return b.accuracy - a.accuracy || a.cost.total_usd - b.cost.total_usd;
    });
    if (limit) runs = runs.slice(0, limit);
    el.innerHTML = runs.map(function (r, i) {
      return '<div class="lrow">' +
        '<span class="rank">' + (i + 1) + "</span>" +
        '<span class="model" title="' + esc(r.model_name) + '">' + esc(r.model_short) + "</span>" +
        '<span class="harness">' + esc(r.harness) + "</span>" +
        '<span class="acc">' + pct(r.accuracy) + " (" + r.passed + "/" + r.total_tasks + ")</span>" +
        '<span class="cost">' + usd(r.cost.total_usd) + "</span>" +
        '<span class="wall">' + wall(r.time.total_wall_sec) + "</span>" +
        badge(r) + "</div>";
    }).join("");
  }

  var lb = document.getElementById("lb-rows");
  if (lb) leaderboardRows(lb, /leaderboard/.test(location.pathname) ? 0 : 5);

  var hrows = document.getElementById("h-rows");
  if (hrows) {
    hrows.innerHTML = Object.keys(D.by_harness).sort().map(function (h) {
      var a = D.by_harness[h];
      return '<div class="hrow"><span class="hname">' + esc(h) + "</span>" +
        "<span>" + a.runs + "</span>" +
        '<span>' + pct(a.avg_accuracy) + "</span>" +
        '<span>' + pct(a.avg_hallucination_rate) + "</span>" +
        "<span>" + num(a.avg_tokens) + "</span>" +
        "<span>" + usd(a.avg_cost_usd) + "</span>" +
        '<span>' + wall(a.avg_wall_sec) + "</span></div>";
    }).join("");
  }

  var drows = document.getElementById("d-rows");
  if (drows) {
    drows.innerHTML = D.by_task_difficulty.filter(function (t) { return t.pass_rate < 1; }).map(function (t) {
      return '<div class="trow"><span class="tid">' + esc(t.task_id) + "</span>" +
        '<span class="pr">' + pct(t.pass_rate) + " (" + t.passes + "/" + t.attempts + ")</span>" +
        '<span class="fb">' + esc(t.failed_by.join(", ")) + (t.hallucinations ? " — " + t.hallucinations + " hallucination" : "") + "</span></div>";
    }).join("");
  }

  var stats = document.getElementById("stats");
  if (stats) {
    var bestHall = D.runs.slice().sort(function (a, b) { return a.hallucination_rate - b.hallucination_rate; })[0];
    var bestCost = D.runs.slice().sort(function (a, b) { return a.cost.per_correct_usd - b.cost.per_correct_usd; })[0];
    var cards = [
      ["Seed task suite", "26", "calibration · research · coding · ops"],
      ["Runs on record", String(D.run_count), "5 harnesses · 8 models"],
      ["Best hallucination rate", pct(bestHall.hallucination_rate), D.runs.filter(function (r) { return r.hallucination_count === 0; }).length + " of " + D.run_count + " runs fully clean"],
      ["Best cost per pass", usd(bestCost.cost.per_correct_usd), bestCost.model_short + " · " + bestCost.harness]
    ];
    stats.innerHTML = cards.map(function (c) {
      return '<div class="stat"><div class="lbl">' + c[0] + '</div><div class="val">' + c[1] + '</div><div class="delta">' + esc(c[2]) + "</div></div>";
    }).join("");
  }

  var gen = document.getElementById("gen-date");
  if (gen) gen.textContent = (D.generated_at || "").slice(0, 10);
  var rc = document.getElementById("run-count");
  if (rc) rc.textContent = String(D.run_count);

  var ddm = document.getElementById("dd-model");
  if (ddm) {
    var best = D.runs.slice().sort(function (a, b) {
      return b.accuracy - a.accuracy || a.cost.per_correct_usd - b.cost.per_correct_usd;
    })[0];
    ddm.textContent = best.model_name;
    document.getElementById("dd-meta").innerHTML = [
      "harness: " + best.harness, "access: " + best.access_type,
      "route: " + best.provider_route, best.started_at_ist
    ].map(function (m) { return "<span>" + esc(m) + "</span>"; }).join("");
    var sc = [
      ["Accuracy", pct(best.accuracy), best.passed + "/" + best.total_tasks + " tasks passed"],
      ["Quality", best.avg_quality_10.toFixed(1) + "/10", "objective scorer"],
      ["Hallucination", pct(best.hallucination_rate), best.hallucination_count + " flagged of " + best.total_tasks],
      ["Tokens", num(best.tokens.total), num(best.tokens.avg_per_task) + " avg per task"],
      ["Cost", usd(best.cost.total_usd), usd(best.cost.per_correct_usd) + " per pass"],
      ["Wall time", wall(best.time.total_wall_sec), best.time.output_tok_per_sec.toFixed(0) + " tok/s output"]
    ];
    document.getElementById("dd-stats").innerHTML = sc.map(function (c) {
      return '<div class="stat"><div class="lbl">' + c[0] + '</div><div class="val" style="font-size:30px">' + c[1] + '</div><div class="delta">' + esc(c[2]) + "</div></div>";
    }).join("");
    document.getElementById("dd-cats").innerHTML = Object.keys(best.by_category).map(function (k) {
      var c = best.by_category[k];
      return '<div class="bar-row"><span class="bl">' + esc(k) + '</span><div class="track"><div class="fill" style="width:' + (c.accuracy * 100) + '%"></div></div><span class="bv">' + c.passed + "/" + c.count + "</span></div>";
    }).join("");
    var t = best.tokens;
    var parts = [
      ["input", t.input, "var(--color-accent)"],
      ["cache read", t.cache_read, "var(--color-ink-soft)"],
      ["output", t.output, "var(--color-amber)"],
      ["reasoning", t.reasoning, "var(--color-flag)"]
    ];
    document.getElementById("dd-stack").innerHTML = parts.map(function (p) {
      return '<div style="width:' + Math.max(p[1] / t.total * 100, 0.6).toFixed(2) + '%;background:' + p[2] + '"></div>';
    }).join("");
    document.getElementById("dd-legend").innerHTML = parts.map(function (p) {
      var label = p[0] + " " + num(p[1]) + (p[0] === "cache read" ? " (" + Math.round(t.cache_hit_rate * 100) + "% hit)" : "");
      return '<span><i style="background:' + p[2] + '"></i>' + esc(label) + "</span>";
    }).join("");
    var e = best.agent_efficiency;
    document.getElementById("dd-eff").textContent = "Agent efficiency: " + e.turns + " turns · " + e.tool_calls + " tool calls · " + e.turns_per_task + " turns/task · " + e.tools_per_task + " tools/task";
  }
})();

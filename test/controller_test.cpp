#include <array>
#include <cstring>
// Host-side tests for esphome/tree_watering.h. Run: ./test/run.sh
#include <cstdio>
#include <functional>

#include "../esphome/tree_watering.h"
#include "../esphome/tree_ui.h"

using namespace tree;

static int g_fail = 0;
#define CHECK(cond, msg)                                    \
  do {                                                      \
    if (cond) {                                             \
      printf("PASS %s\n", msg);                             \
    } else {                                                \
      printf("FAIL %s  (%s:%d)\n", msg, __FILE__, __LINE__); \
      g_fail++;                                             \
    }                                                       \
  } while (0)

// Simple physical model: pump fills the stand, the tree drinks it down.
struct Sim {
  Controller c;
  uint32_t now = 0;
  uint32_t pump_ms = 0;
  std::function<Inputs(Sim &)> world;

  void start() {
    now = 0;
    c = Controller();
    c.begin(now);
  }
  void run(uint32_t ms, uint32_t step = 50) {
    for (uint32_t t = 0; t < ms; t += step) {
      c.update(now, world(*this));
      if (c.pump_on()) pump_ms += step;
      now += step;
    }
  }
};

static Inputs dry() {
  Inputs in;
  in.stand_water = false;
  return in;
}

int main() {
  // 1. Stand full: never pumps.
  {
    Sim s;
    s.world = [](Sim &) { return Inputs{}; };
    s.start();
    s.run(10 * 60000);
    CHECK(s.c.runs_started == 0 && s.pump_ms == 0, "full stand never pumps");
  }

  // 2. Stand low, fills after 2 s of pumping: stops early, no lockout.
  {
    Sim s;
    uint32_t filled = 0;
    s.world = [&](Sim &sim) {
      if (sim.c.pump_on()) filled += 50;
      Inputs in;
      in.stand_water = filled >= 2000;
      return in;
    };
    s.start();
    s.run(5 * 60000);
    CHECK(s.c.runs_completed == 1 && s.c.state() != State::Lockout, "fills then stops on full");
    CHECK(s.pump_ms <= 2100, "pump stops within one poll of reading full");
    CHECK(s.c.last_stop == StopReason::Full, "stop reason: stand full");
  }

  // 3. Stand sensor stuck dry: lockout after max_no_progress runs, bounded runtime.
  {
    Sim s;
    s.world = [](Sim &) { return dry(); };
    s.start();
    s.run(60 * 60000);
    CHECK(s.c.state() == State::Lockout && s.c.fault() == Fault::NoProgress, "stuck-dry sensor -> NO_PROGRESS lockout");
    CHECK(s.c.runs_started == 4, "exactly 4 runs before lockout");
    CHECK(s.c.last_stop == StopReason::TimeLimit, "stop reason: time limit");
    CHECK(s.pump_ms <= 4 * 5050, "stuck-dry total pump time bounded");
    CHECK(!s.c.pump_on(), "pump off in lockout");
  }

  // 4. Slosh (500 ms flicker) is debounced.
  {
    Sim s;
    s.world = [](Sim &sim) {
      Inputs in;
      in.stand_water = (sim.now / 500) % 2 == 0;
      return in;
    };
    s.start();
    s.run(10 * 60000);
    CHECK(s.c.runs_started == 0, "slosh flicker ignored");
  }

  // 5. Water at the leak probe: immediate lockout, even mid-run.
  {
    Sim s;
    s.world = [](Sim &sim) {
      Inputs in = dry();
      in.leak = sim.now > 4000;  // Starts pumping at ~3 s, leak at 4 s
      return in;
    };
    s.start();
    s.run(4000);
    bool was_pumping = s.c.pump_on();
    s.run(2000);
    CHECK(was_pumping, "leak test: pump was running before leak");
    CHECK(s.c.fault() == Fault::Leak && !s.c.pump_on(), "leak -> lockout, pump off");
    CHECK(s.c.last_stop == StopReason::Lockout, "stop reason: lockout");
    s.c.clear_lockout(s.now);
    s.run(2000);
    CHECK(s.c.fault() == Fault::Leak, "clearing lockout while probe wet re-locks");
  }

  // 6. Overflow trips while pumping (primary sensor failed): instant stop + lockout.
  {
    Sim s;
    s.world = [](Sim &sim) {
      Inputs in = dry();
      in.overflow = sim.c.pump_on() && sim.now > 4000;
      return in;
    };
    s.start();
    s.run(10000);
    CHECK(s.c.fault() == Fault::Overflow && !s.c.pump_on(), "overflow while pumping -> lockout");
  }

  // 7. Overflow wet + stand dry while idle = sensor conflict.
  {
    Sim s;
    s.world = [](Sim &) {
      Inputs in = dry();
      in.overflow = true;
      return in;
    };
    s.start();
    s.run(5000);
    CHECK(s.c.fault() == Fault::SensorConflict && s.c.runs_started == 0, "overflow wet + stand dry -> conflict lockout, no pumping");
  }

  // 8. Empty reservoir: never starts the pump, not a lockout, resumes on refill.
  {
    Sim s;
    bool reservoir = false;
    uint32_t filled = 0;
    s.world = [&](Sim &sim) {
      if (sim.c.pump_on()) filled += 50;
      Inputs in;
      in.stand_water = filled >= 1000;
      in.reservoir_water = reservoir;
      return in;
    };
    s.start();
    s.run(5 * 60000);
    CHECK(s.c.runs_started == 0 && s.c.reservoir_empty() && s.c.state() != State::Lockout, "empty reservoir: no pumping, no lockout");
    reservoir = true;
    s.run(60000);
    CHECK(s.c.runs_completed == 1 && s.c.stand_water(), "refilled reservoir: resumes and fills");
  }

  // 9. Auto disabled: no pumping. Prime still works and is time-limited.
  {
    Sim s;
    s.world = [](Sim &) {
      Inputs in = dry();
      in.auto_enabled = false;
      return in;
    };
    s.start();
    s.run(60000);
    CHECK(s.c.runs_started == 0, "auto disabled: no pumping");
    s.c.request_prime();
    s.run(60000);
    CHECK(s.c.runs_completed == 1 && s.pump_ms >= 3000 && s.pump_ms <= 3100, "prime runs ~3 s once");
    CHECK(s.c.no_progress_runs == 0, "prime does not count as no-progress");
  }

  // 10. Hourly cap: slow fill (needs many runs) hits cap -> lockout, runtime bounded.
  {
    Sim s;
    s.world = [](Sim &) { return dry(); };
    s.start();
    s.c.cfg.max_no_progress = 100;  // Isolate the cap check
    s.run(60 * 60000);
    CHECK(s.c.fault() == Fault::HourlyCap, "hourly cap -> lockout");
    CHECK(s.pump_ms <= s.c.cfg.hourly_cap_ms + 100, "pump time within hourly cap");
  }

  // 11. Normal three days: tree drinks every 2 h, never false-locks.
  {
    Sim s;
    uint32_t last_fill = 0, acc = 0;
    s.world = [&](Sim &sim) {
      if (sim.c.pump_on() && (acc += 50) >= 1000) {
        last_fill = sim.now;
        acc = 0;
      }
      Inputs in;
      in.stand_water = sim.now - last_fill < 7200000UL;
      return in;
    };
    s.start();
    s.run(3UL * 86400000UL, 100);
    printf("  3-day runs=%u pumped=%us\n", s.c.runs_completed, s.c.pumped_ms_total / 1000);
    CHECK(s.c.state() != State::Lockout && s.c.runs_completed >= 30, "3 days normal operation, no false lockout");
  }

  // 12. Restored lockout after reboot stays locked.
  {
    Sim s;
    s.world = [](Sim &) { return dry(); };
    s.start();
    s.c.force_lockout(Fault::Leak, s.now);
    s.run(60000);
    CHECK(s.c.state() == State::Lockout && s.c.runs_started == 0, "restored lockout holds after boot");
  }

  // 13. Bucket gauge: estimate, learn usable volume, detect refills.
  {
    BucketGauge g;
    g.capacity_ml = 15000;
    g.begin(false);
    g.filled();
    CHECK(g.level_pct(false) == 100.0f, "gauge: full after fill");
    g.pumped(5000);
    CHECK(g.level_pct(false) > 66.0f && g.level_pct(false) < 67.0f, "gauge: 5 L of 15 L used -> ~67%");
    g.pumped(20000);
    CHECK(g.level_pct(false) == 1.0f, "gauge: over-used but still wet -> floor at 1%");
    CHECK(g.level_pct(true) == 0.0f, "gauge: sensor empty -> 0%");

    g = BucketGauge();
    g.capacity_ml = 15000;
    g.begin(false);
    g.filled();
    g.pumped(12000);
    CHECK(g.update(true, 1000) == BucketGauge::RanEmpty && g.learned, "gauge: fill->empty learns capacity");
    CHECK(g.capacity_ml == 12000.0f, "gauge: learned 12 L usable");
    CHECK(g.update(true, 2000) == BucketGauge::None, "gauge: empty is an edge, not repeated");

    // Slosh: wet for 10 s then empty again is not a refill.
    CHECK(g.update(false, 3000) == BucketGauge::None, "gauge: wet edge starts refill timer");
    g.update(false, 13000);
    g.update(true, 13050);
    CHECK(!g.fill_known && g.level_pct(false) == 1.0f, "gauge: brief slosh is not a refill");

    // Real refill: wet for 60 s.
    g.update(false, 20000);
    CHECK(g.update(false, 80000) == BucketGauge::Refilled && g.level_pct(false) == 100.0f,
          "gauge: wet 60 s after empty -> refilled to 100%");

    // Empty without a known fill (e.g. after boot) keeps the old capacity.
    BucketGauge h;
    h.capacity_ml = 15000;
    h.begin(false);
    h.pumped(3000);
    h.update(true, 1000);
    CHECK(!h.learned && h.capacity_ml == 15000.0f, "gauge: no learning without a known fill");

    // Wild value rejected (flow rate badly mis-set).
    BucketGauge w;
    w.capacity_ml = 15000;
    w.begin(false);
    w.filled();
    w.pumped(1000);
    w.update(true, 1000);
    CHECK(!w.learned && w.capacity_ml == 15000.0f, "gauge: implausible usage not learned");

    // Booting while empty is not an empty event.
    BucketGauge b;
    b.begin(true);
    CHECK(b.update(true, 100) == BucketGauge::None, "gauge: boot-empty is not an edge");
  }

  // 14. Simulation mode: the TreeSim world drives the real controller.
  //     Steps of 500 ms = the 50 ms loop at 10x speed.
  auto sim_run = [](Controller &c, TreeSim &w, uint32_t &t, uint32_t ms) {
    const uint32_t dt = 500;
    for (uint32_t e = 0; e < ms; e += dt) {
      c.update(t, w.inputs(true));
      w.step(t, dt, c.pump_on(), 20.0f);
      t += dt;
    }
  };
  {
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    sim_run(c, w, t, 3 * 86400000UL);
    CHECK(c.state() != State::Lockout, "sim: 3 days normal, no lockout");
    CHECK(c.runs_completed >= 30, "sim: tree drinks, pump tops up");
    CHECK(w.spilled_ml == 0 && w.stand_ml < w.sensor_line_ml + 60, "sim: never overfills the bowl");
    CHECK(c.last_stop == StopReason::Full, "sim: runs end on stand full");
  }
  {
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    w.bucket_ml = 1000;  // Nearly empty bucket
    sim_run(c, w, t, 2 * 86400000UL);
    CHECK(c.reservoir_empty() && c.state() != State::Lockout, "sim: empty bucket stops pumping, no lockout");
    w.refill_bucket();
    sim_run(c, w, t, 6 * 3600000UL);
    CHECK(!c.reservoir_empty() && c.stand_water(), "sim: refill -> stand topped up again");
  }
  {
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    sim_run(c, w, t, 3600000UL);
    w.leak = true;
    sim_run(c, w, t, 5000);
    CHECK(c.fault() == Fault::Leak, "sim: leak switch -> leak lockout");
  }
  {
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    w.pump_dead = true;
    sim_run(c, w, t, 12 * 3600000UL);
    CHECK(c.fault() == Fault::NoProgress, "sim: dead pump -> no-progress lockout");
  }
  {
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    w.stand_stuck_dry = true;
    sim_run(c, w, t, 3600000UL);
    CHECK(c.fault() == Fault::NoProgress && w.spilled_ml == 0, "sim: stuck-dry sensor -> lockout before spilling");
  }
  {
    // Worst case for the recovery allowance: S1 fails dry while the bucket is
    // empty, then the bucket is refilled. Bounded by recovery_cap_ml.
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    w.bucket_ml = 300;  // Empty from the start
    sim_run(c, w, t, 3600000UL);
    w.stand_ml = w.sensor_line_ml + 50;  // Stand actually full...
    w.stand_stuck_dry = true;            // ...but S1 reads dry
    w.refill_bucket();
    sim_run(c, w, t, 3600000UL);
    CHECK(c.fault() == Fault::NoProgress, "sim: stuck dry after refill still locks out");
    CHECK(c.runs_completed == c.recovery_limit(), "sim: catch-up stops at the sized allowance");
    CHECK(w.stand_ml + w.spilled_ml - (w.sensor_line_ml + 50) <= c.cfg.recovery_cap_ml + 1,
          "sim: worst-case overfill bounded by recovery_cap_ml (1.5 L)");
  }

  // 15. Refill allowance sizing: (empty time x drink rate) / water per run.
  {
    Controller c;  // Defaults: 150 mL/h, 20 mL/s x 5 s = 100 mL per run, cap 1.5 L
    CHECK(c.recovery_runs_for(0) == c.cfg.max_no_progress, "allowance: never below the normal 4 runs");
    CHECK(c.recovery_runs_for(3600000UL) == 4, "allowance: 1 h empty (150 mL short) -> 4 runs");
    CHECK(c.recovery_runs_for(4 * 3600000UL) == 9, "allowance: 4 h empty (600 mL) -> 9 runs");
    CHECK(c.recovery_runs_for(12 * 3600000UL) == 15, "allowance: overnight capped at 1.5 L = 15 runs");
    c.cfg.flow_ml_s = 40;  // Stronger pump -> fewer runs for the same water
    CHECK(c.recovery_runs_for(4 * 3600000UL) == 5, "allowance: 40 mL/s pump, 4 h -> 5 runs");
    c.cfg.drink_ml_h = 400;  // Thirsty fresh tree
    CHECK(c.recovery_runs_for(4 * 3600000UL) == 7, "allowance: thirsty tree, 4 h -> 7 runs (cap 7)");
  }
  {
    // End to end: bucket empty 4 h, refill -> sized allowance, stand recovers.
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    sim_run(c, w, t, 3600000UL);
    w.bucket_ml = 0;
    sim_run(c, w, t, 4 * 3600000UL);
    w.refill_bucket();
    sim_run(c, w, t, 60000UL);
    CHECK(c.recovering() && c.recovery_limit() >= 6 && c.recovery_limit() <= 10, "allowance: 4 h dry spell sized ~6-10 runs");
    sim_run(c, w, t, 3600000UL);
    CHECK(c.state() != State::Lockout && c.stand_water(), "allowance: stand recovered without lockout");
  }

  {
    // Review finding: a flickering bucket sensor (4 s empty after each run) must
    // not keep resetting the no-progress count while the stand sensor is stuck dry.
    Sim s;
    uint32_t run_end = 0;
    bool was_on = false;
    s.world = [&](Sim &x) {
      if (was_on && !x.c.pump_on()) run_end = x.now;
      was_on = x.c.pump_on();
      Inputs in;
      in.stand_water = false;
      in.reservoir_water = !(x.c.runs_completed > 0 && !x.c.pump_on() && x.now - run_end < 4000);
      return in;
    };
    s.start();
    s.run(30 * 60000UL);
    CHECK(s.c.fault() == Fault::NoProgress, "flicker: bucket sensor flicker still ends in no-progress lockout");
    CHECK(s.c.runs_completed == s.c.cfg.max_no_progress, "flicker: stops after the normal 4 runs, not the hourly cap");
  }

  // 16. Reboots must not hand back pump time. A leaky stand (S1 keeps reading full,
  //     then dry) whose leak misses the floor probe is only stopped by the daily cap.
  {
    Controller c;
    float stand = 900;
    bool wet = true;
    uint32_t boot = 0, pumped = 0;
    c.begin(0);
    for (uint32_t t = 0; t < 24 * 3600000UL; t += 50) {
      if (t - boot >= 900000UL) {  // Reboots every 15 min, even mid-run
        const SavedCounters saved = c.snapshot(t);
        const Fault f = c.fault();
        c = Controller();
        c.begin(t);
        c.restore(saved, t);
        if (f != Fault::None) c.force_lockout(f, t);
        boot = t;
      }
      if (stand >= 870) wet = true;
      else if (stand < 800) wet = false;
      Inputs in;
      in.stand_water = wet;
      c.update(t, in);
      stand -= 1000.0f * 50 / 3600000;  // 1 L/h
      if (c.pump_on()) {
        stand += 1;
        pumped += 50;
      }
    }
    CHECK(c.state() == State::Lockout && c.fault() == Fault::DailyCap, "reboots: daily cap still locks out");
    CHECK(pumped <= c.cfg.daily_cap_ms + 100, "reboots: pump time within the daily cap");
  }
  {
    // Brownout loop: the board resets 200 ms into every run, stand stuck dry.
    Controller c;
    c.begin(0);
    uint32_t t = 0, runs = 0;
    for (; t < 3600000UL; t += 50) {
      c.update(t, dry());
      if (c.pump_on()) {
        const SavedCounters saved = c.snapshot(t);  // Written before the relay closes
        runs++;
        t += 200;
        c = Controller();
        c.begin(t);
        c.restore(saved, t);
      }
    }
    CHECK(c.fault() == Fault::NoProgress && runs == c.cfg.max_no_progress, "brownout loop: locks out after 4 starts");
  }
  {
    // Ordinary use with a nightly reboot never builds up to a false lockout.
    Controller c;
    TreeSim w;
    uint32_t t = 0;
    c.begin(t);
    for (int day = 0; day < 5; day++) {
      sim_run(c, w, t, 86400000UL);
      const SavedCounters saved = c.snapshot(t);
      c = Controller();
      c.begin(t);
      c.restore(saved, t);
    }
    CHECK(c.state() != State::Lockout && c.no_progress_runs <= 1, "reboots: normal days stay unlocked");
  }

  // 17. Long catch-up: more than an hour's cap. Pauses, finishes next hour, no lockout.
  auto catch_up = [](float short_ml, uint32_t &pumped, float &left) {
    Controller c;
    uint32_t t = 0;
    float stand = -short_ml;
    c.begin(t);
    Inputs in = dry();
    in.reservoir_water = false;
    for (; t < 10 * 3600000UL; t += 50) c.update(t, in);
    in.reservoir_water = true;
    uint32_t hour_max = 0;
    for (const uint32_t end = t + 3 * 3600000UL; t < end; t += 50) {
      in.stand_water = stand >= 0;
      c.update(t, in);
      if (c.pump_on()) {
        stand += 1;
        pumped += 50;
      }
      if (c.hour_runtime_ms > hour_max) hour_max = c.hour_runtime_ms;
    }
    left = stand < 0 ? -stand : 0;
    CHECK(hour_max <= c.cfg.hourly_cap_ms + 100, "catch-up: hourly cap still respected");
    return c.fault();
  };
  {
    uint32_t pumped = 0;
    float left = 0;
    CHECK(catch_up(1300, pumped, left) == Fault::None && left == 0, "catch-up: 1.3 L short recovers without lockout");
    pumped = 0;
    CHECK(catch_up(100000, pumped, left) == Fault::NoProgress, "catch-up: never fills -> no-progress lockout");
    CHECK(pumped * 20 / 1000 <= 1500 + 20, "catch-up: total still bounded by recovery_cap_ml (1.5 L)");
  }

  // 18. Auto watering off stops a run in progress; stop_run() (firmware upload) does too.
  {
    Sim s;
    s.world = [](Sim &x) {
      Inputs in = dry();
      in.auto_enabled = x.now < 4000;
      return in;
    };
    s.start();
    s.run(4000);
    CHECK(s.c.pump_on(), "auto off: pump was running");
    s.run(100);
    CHECK(!s.c.pump_on() && s.c.last_stop == StopReason::AutoOff, "auto off: stops the run at once");
    s.c.request_prime();
    s.run(31000);
    CHECK(s.c.pump_on() && s.c.run_is_prime(), "auto off: prime still works");
    s.c.stop_run(StopReason::Update, s.now);
    CHECK(!s.c.pump_on() && s.c.state() == State::Settling && s.c.last_stop == StopReason::Update,
          "firmware upload: pump off before the loop blocks");
  }

  // 19. The simulated sensor has hysteresis, so slow sim speeds don't false-lock.
  {
    Controller c;
    TreeSim w;
    c.begin(0);
    for (uint32_t t = 0; t < 86400000UL; t += 50) {
      c.update(t, w.inputs(true));
      w.step(t, 50, c.pump_on(), 20.0f);
    }
    CHECK(c.state() != State::Lockout && c.runs_completed > 5, "sim: 1x speed, 1 day, no false lockout");
  }

  // 20. Screen helpers.
  {
    std::array<uint32_t, 30> daily{};
    CHECK(std::isnan(bucket_days_left(10000, daily)), "days left: unknown without history");
    daily[0] = 1000;
    CHECK(bucket_days_left(10000, daily) == 10, "days left: one day of history");
    daily[2] = 2000;  // A dry day in between still counts as a day
    CHECK(bucket_days_left(10000, daily) == 10, "days left: averages over finished days");
    daily.fill(0);
    daily[20] = 500;
    CHECK(std::isnan(bucket_days_left(10000, daily)), "days left: ignores old history");
    CHECK(calibrated_flow(180, 9000) == 20, "calibrate: 180 mL in 9 s = 20 mL/s");
    CHECK(std::isnan(calibrated_flow(0, 9000)) && std::isnan(calibrated_flow(100, 0)) && std::isnan(calibrated_flow(9000, 3000)),
          "calibrate: rejects missing or implausible readings");
    CHECK(next_sleep_min(5, 1) == 10 && next_sleep_min(5, -1) == 2 && next_sleep_min(60, 1) == 0 && next_sleep_min(0, 1) == 0 &&
              next_sleep_min(0, -1) == 60 && next_sleep_min(1, -1) == 1 && next_sleep_min(7, 1) == 30,
          "screen sleep: steps through the choices");
    EventLog log;
    for (int i = 0; i < 20; i++) log.add(i, "x");
    CHECK(log.entries.size() == EventLog::KEEP && log.entries.front().when == 19, "events: newest first, bounded");
  }
  {
    Sim s;
    bool bucket = true, stand = true;
    s.world = [&](Sim &) {
      Inputs in = dry();
      in.stand_water = stand;
      in.reservoir_water = bucket;
      return in;
    };
    s.start();
    s.run(2000);
    auto says = [&](const char *want, bool auto_on = true) { return strstr(status_line(s.c, auto_on), want) != nullptr; };
    CHECK(says("All good"), "status: all good");
    CHECK(says("off", false), "status: auto off");
    stand = false;
    s.run(4000);
    CHECK(says("Watering"), "status: watering");
    bucket = false;
    s.run(4000);
    CHECK(says("empty"), "status: bucket empty");
    bucket = true;
    s.run(300000);
    CHECK(s.c.state() == State::Lockout && !strcmp(status_line(s.c, true), fault_text(s.c.fault())), "status: lockout reason");
  }

  printf(g_fail ? "\n%d FAILED\n" : "\nALL PASSED\n", g_fail);
  return g_fail;
}

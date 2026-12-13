// Host-side tests for esphome/tree_watering.h. Run: ./test/run.sh
#include <cstdio>
#include <functional>

#include "../esphome/tree_watering.h"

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
    CHECK(s.c.fault() == Fault::Leak, "clearing lockout while tray wet re-locks");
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

  printf(g_fail ? "\n%d FAILED\n" : "\nALL PASSED\n", g_fail);
  return g_fail;
}

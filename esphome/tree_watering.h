// Thirst-O-Matic tree watering safety controller.
//
// Plain C++ (no Arduino/ESPHome dependencies) so the same logic runs on the
// ESP32 and in the host-side unit tests (test/controller_test.cpp).
//
// All protection lives here, on the device. Wi-Fi or Home Assistant being down
// never disables a safety check.
//
// The leak input comes from a floor probe (an unplugged probe reads as a leak).
// The overflow input is optional; the current build has no overflow sensor and
// feeds it false. Protection then comes from the leak probe, the stand sensor,
// the no-progress lockout, and the hourly/daily runtime caps.
#pragma once

#include <cmath>
#include <cstdint>
#include <deque>   // event queue in tree-watering.yaml
#include <string>

namespace tree {

enum class State : uint8_t { Idle = 0, Pumping, Settling, Lockout };

enum class Fault : uint8_t {
  None = 0,
  Leak,             // Water at the floor leak probe
  Overflow,         // Overflow sensor tripped while pumping
  SensorConflict,  // Overflow says wet but the lower stand sensor says dry
  NoProgress,      // Pumped N times and the stand never read full
  HourlyCap,       // Pump runtime cap for the hour reached
  DailyCap,        // Pump runtime cap for the day reached
};

// Why the last pump run ended (for the event log).
enum class StopReason : uint8_t { None = 0, Full, TimeLimit, RuntimeCap, BucketEmpty, Lockout, AutoOff, Update };

inline const char *stop_reason_text(StopReason r) {
  switch (r) {
    case StopReason::Full:        return "stand full";
    case StopReason::TimeLimit:   return "time limit";
    case StopReason::RuntimeCap:  return "runtime cap";
    case StopReason::BucketEmpty: return "bucket empty";
    case StopReason::Lockout:     return "lockout";
    case StopReason::AutoOff:     return "auto watering off";
    case StopReason::Update:      return "firmware update";
    default:                      return "-";
  }
}

inline const char *state_name(State s) {
  switch (s) {
    case State::Idle:     return "Idle";
    case State::Pumping:  return "Pumping";
    case State::Settling: return "Settling";
    case State::Lockout:  return "Lockout";
  }
  return "Unknown";
}

inline const char *fault_text(Fault f) {
  switch (f) {
    case Fault::None:            return "None";
    case Fault::Leak:            return "Leak: water at the floor probe (or probe unplugged)";
    case Fault::Overflow:        return "Overflow sensor tripped while pumping";
    case Fault::SensorConflict: return "Sensor conflict: overflow wet, stand dry";
    case Fault::NoProgress:     return "Level not recovering (empty reservoir, pump/tube fault, or stuck sensor)";
    case Fault::HourlyCap:      return "Hourly pump runtime cap reached";
    case Fault::DailyCap:       return "Daily pump runtime cap reached";
  }
  return "Unknown";
}

struct Config {
  uint32_t debounce_ms = 3000;        // Stand/reservoir level must hold this long
  uint32_t overflow_debounce_ms = 500;
  uint32_t leak_debounce_ms = 1000;
  uint32_t max_run_ms = 5000;         // Longest single pump run
  uint32_t settle_ms = 30000;         // Wait after a run before re-checking
  uint8_t max_no_progress = 4;        // Runs in a row without reaching full -> lockout
  // Refill catch-up: while the bucket was empty the tree kept drinking, so the
  // stand may be far below the line. The no-progress limit after a refill is
  // sized from (empty time x drinking rate) / (water per run), within limits.
  float drink_ml_h = 150;             // Tree's drinking rate (YAML feeds "drank yesterday" / 24)
  float flow_ml_s = 20;               // Pump flow (YAML feeds the calibrated "Pump flow rate")
  float recovery_cap_ml = 1500;       // Catch-up allowance limit (worst-case overfill); never below max_no_progress runs
  uint32_t recovery_min_empty_ms = 600000;  // Shorter empty spells (sensor flicker, slosh) don't count as a refill
  uint32_t hourly_cap_ms = 60000;
  uint32_t daily_cap_ms = 300000;
  uint32_t prime_ms = 3000;           // Manual "prime pump" run length
};

// Sensor readings with polarity already resolved: true always means "water there".
struct Inputs {
  bool stand_water = true;
  bool overflow = false;
  bool reservoir_water = true;
  bool leak = false;
  bool auto_enabled = true;
};

// Safety counters that must outlive a reboot. Without them, a device that keeps
// rebooting (brownouts, crashes) would start every boot with fresh pump caps.
struct SavedCounters {
  uint32_t hour_runtime_ms = 0;
  uint32_t day_runtime_ms = 0;
  uint32_t hour_elapsed_ms = 0;  // How far into the cap windows we were, in
  uint32_t day_elapsed_ms = 0;   // SAVE_STEP_MS steps (rounded down: errs towards longer windows)
  uint8_t no_progress_runs = 0;
  uint8_t recovery_limit = 0;    // 0 = no refill catch-up in progress

  bool operator==(const SavedCounters &o) const {
    return hour_runtime_ms == o.hour_runtime_ms && day_runtime_ms == o.day_runtime_ms &&
           hour_elapsed_ms == o.hour_elapsed_ms && day_elapsed_ms == o.day_elapsed_ms &&
           no_progress_runs == o.no_progress_runs && recovery_limit == o.recovery_limit;
  }
  bool operator!=(const SavedCounters &o) const { return !(*this == o); }
};

class Debounced {
 public:
  void reset(bool v, uint32_t now) {
    raw_ = stable_ = v;
    changed_ = now;
  }
  bool update(bool raw, uint32_t now, uint32_t hold_ms) {
    if (raw != raw_) {
      raw_ = raw;
      changed_ = now;
    }
    if (raw_ != stable_ && now - changed_ >= hold_ms) stable_ = raw_;
    return stable_;
  }
  bool stable() const { return stable_; }
  bool raw() const { return raw_; }

 private:
  bool raw_ = false;
  bool stable_ = false;
  uint32_t changed_ = 0;
};

class Controller {
 public:
  Config cfg;

  // Start in a safe, "nothing to do" state: assume the stand is full until a
  // debounced reading proves otherwise.
  void begin(uint32_t now) {
    stand_.reset(true, now);
    overflow_.reset(false, now);
    reservoir_.reset(true, now);
    leak_.reset(false, now);
    hour_start_ = day_start_ = now;
    enter(State::Idle, now);
  }

  void update(uint32_t now, const Inputs &in) {
    stand_.update(in.stand_water, now, cfg.debounce_ms);
    overflow_.update(in.overflow, now, cfg.overflow_debounce_ms);
    const bool was_empty = !reservoir_.stable();
    reservoir_.update(in.reservoir_water, now, cfg.debounce_ms);
    if (!was_empty && !reservoir_.stable()) empty_since_ = now;
    if (was_empty && reservoir_.stable()) {  // Bucket refilled: size the catch-up
      empty_ms = now - empty_since_;
      // Only a real dry spell re-arms the allowance. A flickering bucket sensor
      // must not keep zeroing the no-progress count (stuck-dry stand sensor).
      if (empty_ms >= cfg.recovery_min_empty_ms) {
        recovery_limit_ = recovery_runs_for(empty_ms);
        recovering_ = true;
        no_progress_runs = 0;
      }
    }
    leak_.update(in.leak, now, cfg.leak_debounce_ms);
    roll_windows(now);

    if (state_ != State::Lockout) {
      // Hard interlocks, checked before anything else.
      if (leak_.stable()) return lockout(Fault::Leak, now);
      if (state_ == State::Pumping && in.overflow) return lockout(Fault::Overflow, now);
      if (overflow_.stable() && !stand_.stable()) return lockout(Fault::SensorConflict, now);
    }

    switch (state_) {
      case State::Idle: {
        bool want = (in.auto_enabled && !stand_.stable()) || prime_requested_;
        if (!want) break;
        if (!reservoir_.stable() || overflow_.stable()) {
          prime_requested_ = false;  // Nothing safe to do; wait.
          break;
        }
        // Normally already caught after the settle; this covers counts restored after a reboot.
        if (!prime_requested_ && no_progress_runs >= run_limit()) {
          recovering_ = false;
          return lockout(Fault::NoProgress, now);
        }
        if (hour_runtime_ms >= cfg.hourly_cap_ms) {
          // A long refill catch-up can need more than one hour's allowance. Wait for the
          // next window; the run limit (recovery_cap_ml) still bounds the total.
          if (recovering_ && day_runtime_ms < cfg.daily_cap_ms) {
            prime_requested_ = false;
            break;
          }
          return lockout(Fault::HourlyCap, now);
        }
        if (day_runtime_ms >= cfg.daily_cap_ms) return lockout(Fault::DailyCap, now);
        run_is_prime_ = prime_requested_;
        prime_requested_ = false;
        pump_ = true;
        runs_started++;
        enter(State::Pumping, now);
        break;
      }

      case State::Pumping: {
        uint32_t ran = now - since_;
        uint32_t limit = run_is_prime_ ? cfg.prime_ms : cfg.max_run_ms;
        bool full = !run_is_prime_ && in.stand_water;  // React to "full" without debounce
        bool cap = hour_runtime_ms + ran >= cfg.hourly_cap_ms || day_runtime_ms + ran >= cfg.daily_cap_ms;
        bool auto_off = !run_is_prime_ && !in.auto_enabled;
        if (full || cap || auto_off || ran >= limit || !reservoir_.stable()) {
          last_stop = full ? StopReason::Full
                      : !reservoir_.stable() ? StopReason::BucketEmpty
                      : cap ? StopReason::RuntimeCap
                      : auto_off ? StopReason::AutoOff
                      : StopReason::TimeLimit;
          stop_pump(now);
          enter(State::Settling, now);
        }
        break;
      }

      case State::Settling:
        if (now - since_ < cfg.settle_ms) break;
        if (!run_is_prime_) {
          if (stand_.stable()) {
            no_progress_runs = 0;
            recovering_ = false;
          } else if (++no_progress_runs >= run_limit()) {
            recovering_ = false;
            return lockout(Fault::NoProgress, now);
          }
        }
        enter(State::Idle, now);
        break;

      case State::Lockout:
        pump_ = false;
        break;
    }
  }

  void request_prime() {
    if (state_ != State::Lockout) prime_requested_ = true;
  }

  // Ends a run early from outside the control loop, e.g. before a firmware upload
  // blocks it. The run still counts towards the caps and the no-progress limit.
  void stop_run(StopReason why, uint32_t now) {
    if (state_ != State::Pumping) return;
    last_stop = why;
    stop_pump(now);
    enter(State::Settling, now);
  }

  // Counters to save. A run in progress is charged in full up front, and a run still
  // settling counts as "no progress", so a reboot can never hand back pump time.
  SavedCounters snapshot(uint32_t now) const {
    SavedCounters s;
    const uint32_t charge = pump_ ? (run_is_prime_ ? cfg.prime_ms : cfg.max_run_ms) : 0;
    s.hour_runtime_ms = hour_runtime_ms + charge;
    s.day_runtime_ms = day_runtime_ms + charge;
    s.hour_elapsed_ms = (now - hour_start_) / SAVE_STEP_MS * SAVE_STEP_MS;
    s.day_elapsed_ms = (now - day_start_) / SAVE_STEP_MS * SAVE_STEP_MS;
    const bool undecided = !run_is_prime_ && (state_ == State::Pumping || state_ == State::Settling);
    s.no_progress_runs = no_progress_runs + (undecided ? 1 : 0);
    s.recovery_limit = recovering_ ? recovery_limit_ : 0;
    return s;
  }

  // Call once after begin(). Time spent powered off is unknown and counts as zero.
  void restore(const SavedCounters &s, uint32_t now) {
    hour_runtime_ms = s.hour_runtime_ms;
    day_runtime_ms = s.day_runtime_ms;
    hour_start_ = now - s.hour_elapsed_ms;  // A window already over is cleared by the next update()
    day_start_ = now - s.day_elapsed_ms;
    no_progress_runs = s.no_progress_runs;
    recovery_limit_ = s.recovery_limit;
    recovering_ = s.recovery_limit > 0;
  }

  // Clears the lockout and runtime counters. If the fault condition is still
  // present (e.g. tray still wet) the next update() locks out again.
  void clear_lockout(uint32_t now) {
    if (state_ != State::Lockout) return;
    fault_ = Fault::None;
    no_progress_runs = 0;
    hour_runtime_ms = day_runtime_ms = 0;
    hour_start_ = day_start_ = now;
    run_is_prime_ = true;  // Skip no-progress accounting for this settle period
    enter(State::Settling, now);
  }

  // Used on boot to restore a lockout that was active before a power cycle.
  void force_lockout(Fault f, uint32_t now) { lockout(f, now); }

  bool pump_on() const { return pump_; }
  State state() const { return state_; }
  Fault fault() const { return fault_; }
  bool stand_water() const { return stand_.stable(); }
  bool overflow() const { return overflow_.stable(); }
  bool reservoir_empty() const { return !reservoir_.stable(); }
  bool leak() const { return leak_.stable(); }
  bool run_is_prime() const { return run_is_prime_; }
  bool recovering() const { return recovering_; }
  // Refill catch-up is waiting for the next hourly window.
  bool catch_up_paused() const {
    return recovering_ && state_ == State::Idle && !stand_.stable() && hour_runtime_ms >= cfg.hourly_cap_ms;
  }
  uint8_t recovery_limit() const { return recovery_limit_; }
  // Runs without progress allowed right now (higher while catching up after a refill).
  uint8_t run_limit() const { return recovering_ ? recovery_limit_ : cfg.max_no_progress; }
  uint32_t empty_ms = 0;  // How long the bucket was empty before the last refill

  // Runs allowed to catch up after the bucket was empty for empty_ms.
  uint8_t recovery_runs_for(uint32_t empty_ms) const {
    const float run_ml = cfg.flow_ml_s * cfg.max_run_ms / 1000.0f;
    if (run_ml <= 0) return cfg.max_no_progress;
    const float deficit_ml = cfg.drink_ml_h * empty_ms / 3600000.0f;
    float runs = std::ceil(1.25f * deficit_ml / run_ml) + 1;
    const float cap = std::floor(cfg.recovery_cap_ml / run_ml);
    if (runs > cap) runs = cap;
    if (runs < cfg.max_no_progress) runs = cfg.max_no_progress;
    if (runs > 250) runs = 250;
    return (uint8_t) runs;
  }
  StopReason last_stop = StopReason::None;

  // Monotonic counters for reporting.
  uint32_t runs_started = 0;
  uint32_t runs_completed = 0;
  uint32_t pumped_ms_total = 0;
  uint32_t last_run_ms = 0;
  uint8_t no_progress_runs = 0;
  uint32_t hour_runtime_ms = 0;
  uint32_t day_runtime_ms = 0;

 private:
  static constexpr uint32_t HOUR_MS = 3600000UL;
  static constexpr uint32_t DAY_MS = 86400000UL;
  static constexpr uint32_t SAVE_STEP_MS = 60000UL;  // Window position is saved in 1 min steps (flash wear)

  void enter(State s, uint32_t now) {
    state_ = s;
    since_ = now;
  }

  void stop_pump(uint32_t now) {
    if (!pump_) return;
    pump_ = false;
    uint32_t ran = now - since_;
    hour_runtime_ms += ran;
    day_runtime_ms += ran;
    pumped_ms_total += ran;
    last_run_ms = ran;
    runs_completed++;
  }

  void lockout(Fault f, uint32_t now) {
    if (pump_) last_stop = StopReason::Lockout;
    stop_pump(now);
    prime_requested_ = false;
    fault_ = f;
    enter(State::Lockout, now);
  }

  void roll_windows(uint32_t now) {
    if (now - hour_start_ >= HOUR_MS) {
      hour_start_ = now;
      hour_runtime_ms = 0;
    }
    if (now - day_start_ >= DAY_MS) {
      day_start_ = now;
      day_runtime_ms = 0;
    }
  }

  Debounced stand_, overflow_, reservoir_, leak_;
  State state_ = State::Idle;
  Fault fault_ = Fault::None;
  uint32_t since_ = 0;
  uint32_t hour_start_ = 0;
  uint32_t day_start_ = 0;
  bool pump_ = false;
  bool prime_requested_ = false;
  bool run_is_prime_ = false;
  bool recovering_ = false;  // Bucket was just refilled: recovery_limit_ applies
  uint8_t recovery_limit_ = 0;
  uint32_t empty_since_ = 0;
};

// Estimated bucket level. The bucket sensor only knows "empty", so the gauge
// counts water pumped since the last fill. Each time the bucket runs dry after
// a known fill, the measured usage becomes the new usable volume, which also
// absorbs any error in the pump flow-rate setting.
struct BucketGauge {
  float capacity_ml = 15000.0f;   // usable volume above the empty sensor
  float used_ml = 0.0f;           // pumped since the last fill
  bool fill_known = false;        // last reset was a real fill
  uint32_t refill_hold_ms = 60000;  // sensor must read wet this long to count as a refill
  bool learned = false;           // set by update() when capacity was re-learned

  // Seed the edge detector without treating the boot state as an event.
  void begin(bool empty_now) {
    was_empty_ = empty_now;
    pending_ = false;
  }

  void filled() {
    used_ml = 0.0f;
    fill_known = true;
    pending_ = false;
  }

  void pumped(float ml) {
    if (ml > 0) used_ml += ml;
  }

  enum Event { None = 0, RanEmpty = 1, Refilled = 2 };

  // Feed the debounced bucket-empty signal every loop.
  Event update(bool empty_now, uint32_t now) {
    learned = false;
    if (empty_now) {
      pending_ = false;
      if (!was_empty_) {
        was_empty_ = true;
        ran_empty();
        return RanEmpty;
      }
      return None;
    }
    if (was_empty_) {
      was_empty_ = false;
      pending_ = true;
      wet_since_ = now;
    }
    if (pending_ && now - wet_since_ >= refill_hold_ms) {
      filled();
      return Refilled;
    }
    return None;
  }

  // 0 when the sensor says empty; otherwise 1..100 (never 0 while water is seen).
  float level_pct(bool empty_now) const {
    if (empty_now) return 0.0f;
    if (capacity_ml <= 0) return 100.0f;
    float p = 100.0f * (1.0f - used_ml / capacity_ml);
    if (p > 100.0f) p = 100.0f;
    if (p < 1.0f) p = 1.0f;
    return p;
  }

  float remaining_ml(bool empty_now) const { return level_pct(empty_now) / 100.0f * capacity_ml; }

 private:
  void ran_empty() {
    // Learn only from a full fill-to-empty cycle, and reject wild values.
    if (fill_known && used_ml >= 0.25f * capacity_ml && used_ml <= 4.0f * capacity_ml) {
      capacity_ml = used_ml;
      learned = true;
    }
    used_ml = capacity_ml;
    fill_known = false;
  }

  bool was_empty_ = false;
  bool pending_ = false;
  uint32_t wet_since_ = 0;
};

// Simulation mode (tree-watering-sim.yaml): a simple physical model that
// stands in for the sensors so the whole chain (events, HA, Grafana) can be
// exercised on the bench. The real controller runs unchanged on its output.
struct TreeSim {
  // World
  float stand_ml = 900;          // Water in the stand bowl
  float stand_max_ml = 1500;     // Bowl overflows above this
  float sensor_line_ml = 800;    // S1 goes dry below this level...
  float sensor_hyst_ml = 20;     // ...and wet again this far above it
  float bucket_ml = 15000;
  float bucket_max_ml = 15000;
  float bucket_sensor_ml = 400;  // S2 reads "empty" below this
  float drink_ml_h = 150;        // Average drinking rate (varies over the day)
  float spilled_ml = 0;          // Overflowed past the bowl rim
  // Faults, toggled from HA
  bool leak = false;             // Water at the floor probe
  bool stand_stuck_dry = false;  // S1 always reads dry (cable cut / sensor fell off)
  bool pump_dead = false;        // Relay clicks but no water moves
  float speed = 10;              // Simulated seconds per real second

  // Advance the world by dt_ms of simulated time. t_ms = simulated clock.
  void step(uint32_t t_ms, uint32_t dt_ms, bool pump_on, float flow_ml_s) {
    const float dt = dt_ms / 1000.0f;
    // Drinks more in the warm afternoon, less at night: 0.4x .. 1.6x.
    const float day = (t_ms % 86400000UL) / 86400000.0f;
    const float k = 1.0f + 0.6f * sinf(2.0f * 3.14159265f * (day - 0.375f));
    stand_ml -= drink_ml_h * k * dt / 3600.0f;
    if (pump_on && !pump_dead && bucket_ml > 0) {
      float q = flow_ml_s * dt;
      if (q > bucket_ml) q = bucket_ml;
      bucket_ml -= q;
      stand_ml += q;
    }
    if (stand_ml < 0) stand_ml = 0;
    if (stand_ml > stand_max_ml) {
      spilled_ml += stand_ml - stand_max_ml;
      stand_ml = stand_max_ml;
    }
    if (stand_ml >= sensor_line_ml + sensor_hyst_ml) stand_wet_ = true;
    else if (stand_ml < sensor_line_ml) stand_wet_ = false;
  }

  Inputs inputs(bool auto_enabled) const {
    Inputs in;
    in.stand_water = !stand_stuck_dry && stand_wet_;
    in.reservoir_water = bucket_ml >= bucket_sensor_ml;
    in.leak = leak;
    in.auto_enabled = auto_enabled;
    return in;
  }

  void refill_bucket() { bucket_ml = bucket_max_ml; }

 private:
  bool stand_wet_ = true;
};

// Single instances used by the ESPHome lambdas.
inline Controller g_ctl;
inline BucketGauge g_bucket;
inline TreeSim g_sim;
inline uint32_t g_now = 0;  // Controller clock (simulated time in sim mode)

}  // namespace tree

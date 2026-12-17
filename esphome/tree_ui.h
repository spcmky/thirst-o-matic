// Text and number helpers for the touchscreen and the HA "Status" entity.
//
// Plain C++ like tree_watering.h, so test/controller_test.cpp covers it. Nothing
// here can start the pump. LVGL fonts are ASCII only: keep the strings ASCII.
#pragma once

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <string>

#include "tree_watering.h"

namespace tree {

// One plain sentence: what the controller is doing, or why it isn't pumping.
inline const char *status_line(const Controller &c, bool auto_on, bool calibrating = false) {
  if (c.state() == State::Lockout) return fault_text(c.fault());
  if (c.pump_on()) return c.run_is_prime() ? "Running the pump (prime)" : "Watering the tree";
  if (calibrating) return "Calibrating: auto watering paused";
  if (c.reservoir_empty()) return "Bucket is empty. Please refill it.";
  if (!auto_on) return c.stand_water() ? "Auto watering is off" : "Stand is low, but auto watering is off";
  if (c.state() == State::Settling) return "Letting the water settle";
  if (c.catch_up_paused()) return "Still filling: pump rests until next hour";
  return c.stand_water() ? "All good. The stand is full." : "Stand is low. Pump starts soon.";
}

// Average daily use over the last (up to 7) finished days, mL. daily[0] = yesterday.
// Empty days older than the first day with water don't count. NAN = no history yet.
template<typename Days> float recent_daily_ml(const Days &daily) {
  float sum = 0;
  int days = 0;
  for (int i = 0; i < 7 && i < (int) daily.size(); i++) {
    sum += daily[i];
    if (daily[i] > 0) days = i + 1;
  }
  return days ? sum / days : NAN;
}

template<typename Days> float bucket_days_left(float remaining_ml, const Days &daily) {
  const float per_day = recent_daily_ml(daily);
  return per_day > 0 && !std::isnan(remaining_ml) ? remaining_ml / per_day : NAN;
}

// Flow rate from a measuring-jug test. NAN = not enough to go on, or not plausible.
inline float calibrated_flow(float jug_ml, uint32_t pumped_ms) {
  if (pumped_ms < 1000 || jug_ml <= 0) return NAN;
  const float flow = jug_ml * 1000.0f / pumped_ms;
  return flow >= 1.0f && flow <= 200.0f ? flow : NAN;
}

// Screen sleep choices in minutes; 0 = never. Steps from any value to the next choice.
inline int next_sleep_min(int now_min, int dir) {
  static constexpr int STEPS[] = {1, 2, 5, 10, 30, 60, 0};
  static constexpr int N = 7;
  int i = 0;
  while (i < N - 1 && !(STEPS[i] >= now_min && now_min != 0)) i++;
  i += dir;
  return STEPS[i < 0 ? 0 : i >= N ? N - 1 : i];
}

// The last few events, for the History screen. Events raised outside the control
// loop (touch buttons) wait in `posted` until the loop logs and publishes them.
struct EventLog {
  struct Entry {
    uint32_t when;  // Unix time, 0 = clock not set yet
    std::string text;
  };
  static constexpr size_t KEEP = 8;
  std::deque<Entry> entries;  // Newest first
  std::deque<std::string> posted;

  void add(uint32_t when, const char *text) {
    entries.push_front({when, text});
    if (entries.size() > KEEP) entries.pop_back();
  }
  void post(const char *text) {
    if (posted.size() < 8) posted.emplace_back(text);
  }
};

inline EventLog g_events;

}  // namespace tree

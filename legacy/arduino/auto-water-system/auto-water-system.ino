// Christmas Tree Auto-Watering System - v2 (2026)
//
// Keeps the tree stand topped up from a reservoir.
//   Level sensor in the TREE STAND: HIGH = water present, LOW = needs water.
//   Relay drives a pump in the RESERVOIR.
//
// v2 changes:
//   - Fail-safe input (pull-up: disconnected sensor reads "full" -> no pumping)
//   - Debounced level readings (ignores slosh)
//   - Non-blocking loop; pump stops the moment the stand reads full
//   - Flood/dry-run protection: lockout if level never recovers after N cycles
//   - Hourly and daily pump-runtime caps
//   - Hardware watchdog, buzzer + LED alarm, log-on-change with heartbeat
//   - Reset button (optional) or power cycle clears lockout

#if defined(__AVR__)
#include <avr/wdt.h>
#endif

// ---------------- Pins ----------------
#define RELAY_PIN          2   // Pump relay
#define WATER_LEVEL_PIN    3   // CQRobot level sensor in tree stand
#define BUZZER_PIN         8   // Optional buzzer (set -1 to disable)
#define RESET_BUTTON_PIN   4   // Optional button to GND to clear lockout (-1 to disable)
#define STATUS_LED_PIN     LED_BUILTIN

#define PUMP_ON   LOW          // Active-low relay module
#define PUMP_OFF  HIGH

// ---------------- Tuning ----------------
const unsigned long LEVEL_DEBOUNCE_MS     = 3000UL;    // Level must be stable this long
const unsigned long PUMP_MAX_RUN_MS       = 5000UL;    // Max single pump run
const unsigned long SETTLE_MS             = 30000UL;   // Wait after a run for water to settle
const uint8_t       MAX_NO_PROGRESS_RUNS  = 4;         // Runs in a row without stand reading full -> lockout
const unsigned long HOURLY_RUNTIME_CAP_MS = 60000UL;   // Max pump-on time per hour window
const unsigned long DAILY_RUNTIME_CAP_MS  = 300000UL;  // Max pump-on time per 24h window
const unsigned long HEARTBEAT_MS          = 60000UL;   // Status log interval
const unsigned long LOOP_INTERVAL_MS      = 50UL;      // Sensor poll rate

const unsigned long HOUR_MS = 3600000UL;
const unsigned long DAY_MS  = 86400000UL;

// ---------------- State ----------------
enum State { IDLE, PUMPING, SETTLING, LOCKOUT };
const char* const STATE_NAMES[] = { "IDLE", "PUMPING", "SETTLING", "LOCKOUT" };

State state = IDLE;
unsigned long stateSince = 0;

bool levelOk = true;                 // Debounced: true = stand has water
int  lastRawLevel = HIGH;
unsigned long rawChangedAt = 0;

uint8_t noProgressRuns = 0;
unsigned long hourWindowStart = 0, hourRuntime = 0;
unsigned long dayWindowStart  = 0, dayRuntime  = 0;
unsigned long totalRuns = 0;
unsigned long lastHeartbeat = 0;
const char* lockoutReason = "";

// ---------------- Helpers ----------------
void pump(bool on) {
  digitalWrite(RELAY_PIN, on ? PUMP_ON : PUMP_OFF);
}

void setState(State s, unsigned long now) {
  state = s;
  stateSince = now;
  Serial.print(F("[state] "));
  Serial.println(STATE_NAMES[s]);
}

void enterLockout(const char* reason, unsigned long now) {
  pump(false);
  lockoutReason = reason;
  Serial.print(F("!!! LOCKOUT: "));
  Serial.println(reason);
  setState(LOCKOUT, now);
}

void updateLevel(unsigned long now) {
  int raw = digitalRead(WATER_LEVEL_PIN);
  if (raw != lastRawLevel) {
    lastRawLevel = raw;
    rawChangedAt = now;
  }
  // While pumping, react to "full" immediately (overfill matters more than slosh).
  bool stable   = (now - rawChangedAt) >= LEVEL_DEBOUNCE_MS;
  bool fastFull = (state == PUMPING && raw == HIGH);
  bool newOk    = (raw == HIGH);
  if ((stable || fastFull) && newOk != levelOk) {
    levelOk = newOk;
    Serial.println(levelOk ? F("[level] Stand OK") : F("[level] Stand LOW"));
  }
}

void rollWindows(unsigned long now) {
  if (now - hourWindowStart >= HOUR_MS) { hourWindowStart = now; hourRuntime = 0; }
  if (now - dayWindowStart  >= DAY_MS)  { dayWindowStart  = now; dayRuntime  = 0; }
}

void addRuntime(unsigned long ms) {
  hourRuntime += ms;
  dayRuntime  += ms;
}

void indicators(unsigned long now) {
  if (BUZZER_PIN >= 0) {
    // Short chirp every 10s while locked out.
    bool chirp = (state == LOCKOUT) && ((now % 10000UL) < 200UL);
    if (chirp) tone(BUZZER_PIN, 2000); else noTone(BUZZER_PIN);
  }
  // LED: fast blink = lockout, solid = pumping, slow blink = healthy
  if (state == LOCKOUT)      digitalWrite(STATUS_LED_PIN, (now / 250) % 2 == 0);
  else if (state == PUMPING) digitalWrite(STATUS_LED_PIN, HIGH);
  else                       digitalWrite(STATUS_LED_PIN, (now / 2000) % 2 == 0);
}

void heartbeat(unsigned long now) {
  if (now - lastHeartbeat < HEARTBEAT_MS) return;
  lastHeartbeat = now;
  Serial.print(F("[hb] state="));  Serial.print(STATE_NAMES[state]);
  Serial.print(F(" stand="));      Serial.print(levelOk ? F("OK") : F("LOW"));
  Serial.print(F(" runs="));       Serial.print(totalRuns);
  Serial.print(F(" noProgress=")); Serial.print(noProgressRuns);
  Serial.print(F(" hr_s="));       Serial.print(hourRuntime / 1000);
  Serial.print(F(" day_s="));      Serial.println(dayRuntime / 1000);
  if (state == LOCKOUT) {
    Serial.print(F("[hb] lockout reason: "));
    Serial.println(lockoutReason);
  }
}

// ---------------- Setup / Loop ----------------
void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  pump(false);                               // Pump OFF before anything else

  Serial.begin(9600);
  pinMode(WATER_LEVEL_PIN, INPUT_PULLUP);    // Broken wire -> HIGH -> "full" -> no pumping
  pinMode(STATUS_LED_PIN, OUTPUT);
  if (BUZZER_PIN >= 0)       pinMode(BUZZER_PIN, OUTPUT);
  if (RESET_BUTTON_PIN >= 0) pinMode(RESET_BUTTON_PIN, INPUT_PULLUP);

  unsigned long now = millis();
  lastRawLevel = digitalRead(WATER_LEVEL_PIN);
  rawChangedAt = now;
  levelOk = true;                            // Assume full until a debounced LOW
  hourWindowStart = dayWindowStart = now;

#if defined(__AVR__)
  wdt_enable(WDTO_2S);
#endif

  Serial.println(F("Christmas Tree Watering v2 started"));
  setState(IDLE, now);
}

void loop() {
#if defined(__AVR__)
  wdt_reset();
#endif
  unsigned long now = millis();

  updateLevel(now);
  rollWindows(now);

  switch (state) {
    case IDLE:
      if (!levelOk) {
        if (hourRuntime >= HOURLY_RUNTIME_CAP_MS) { enterLockout("hourly runtime cap (leak or stuck sensor?)", now); break; }
        if (dayRuntime  >= DAILY_RUNTIME_CAP_MS)  { enterLockout("daily runtime cap (leak or stuck sensor?)", now); break; }
        Serial.println(F("[pump] ON"));
        pump(true);
        totalRuns++;
        setState(PUMPING, now);
      }
      break;

    case PUMPING: {
      unsigned long ran = now - stateSince;
      if (levelOk || ran >= PUMP_MAX_RUN_MS) {
        pump(false);
        addRuntime(ran);
        Serial.print(F("[pump] OFF after "));
        Serial.print(ran);
        Serial.println(levelOk ? F(" ms (stand full)") : F(" ms (max run)"));
        setState(SETTLING, now);
      }
      break;
    }

    case SETTLING:
      if (now - stateSince >= SETTLE_MS) {
        if (levelOk) {
          noProgressRuns = 0;
        } else if (++noProgressRuns >= MAX_NO_PROGRESS_RUNS) {
          enterLockout("level not recovering (reservoir empty, pump/tube fault, or sensor stuck LOW)", now);
          break;
        }
        setState(IDLE, now);
      }
      break;

    case LOCKOUT:
      pump(false);
      if (RESET_BUTTON_PIN >= 0 && digitalRead(RESET_BUTTON_PIN) == LOW) {
        Serial.println(F("[reset] Lockout cleared by button"));
        noProgressRuns = 0;
        hourRuntime = dayRuntime = 0;
        hourWindowStart = dayWindowStart = now;
        setState(SETTLING, now);             // Settle before trusting the sensor again
      }
      break;
  }

  indicators(now);
  heartbeat(now);
  delay(LOOP_INTERVAL_MS);
}

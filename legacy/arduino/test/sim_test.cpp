#include "arduino_mock.h"
#include "build/sketch.cpp"
#include <cassert>
void reset(){ g_now=0; g_relay_on_ms=0; state=IDLE; noProgressRuns=0; totalRuns=0; hourRuntime=dayRuntime=0; lastHeartbeat=0; setup(); }
void run(unsigned long ms){ unsigned long end=g_now+ms; while(g_now<end) loop(); }
int fails=0;
#define CHECK(c,msg) do{ if(c) printf("PASS %s\n",msg); else {printf("FAIL %s\n",msg); fails++;} }while(0)
int main(){
  // 1: stand full -> never pumps
  g_sensor=[](unsigned long){return HIGH;}; reset(); run(10*60000);
  CHECK(totalRuns==0 && g_relay_on_ms==0, "full stand never pumps");
  // 2: disconnected sensor (pullup->HIGH) same as above: fail-safe
  // 3: stand low, fills after 2s of pumping -> pump stops early, no lockout
  { static unsigned long pumped=0; g_sensor=[&](unsigned long){ if(g_pins[2]==LOW) pumped+=50; return pumped>=2000?HIGH:LOW; };
    reset(); run(5*60000);
    CHECK(totalRuns==1 && state!=LOCKOUT && g_relay_on_ms<=2100, "fills and stops early on full"); }
  // 4: sensor stuck LOW -> lockout after 4 runs, pump capped
  g_sensor=[](unsigned long){return LOW;}; reset(); run(60*60000);
  CHECK(state==LOCKOUT && totalRuns==4, "stuck LOW sensor -> lockout after 4 runs");
  CHECK(g_relay_on_ms<=4*5050, "stuck LOW sensor total pump time bounded");
  CHECK(g_pins[2]==HIGH, "pump off in lockout");
  // 5: slosh (flicker every 500ms) never triggers pump
  g_sensor=[](unsigned long t){return (t/500)%2?LOW:HIGH;}; reset(); run(10*60000);
  CHECK(totalRuns==0, "slosh flicker debounced");
  // 6: tree drinks: goes LOW every 2h, refills in 1s, run 3 days -> no lockout
  { static unsigned long lastFill=0; static unsigned long acc=0;
    g_sensor=[&](unsigned long t){ if(g_pins[2]==LOW){acc+=50; if(acc>=1000){lastFill=t;acc=0;}} return (t-lastFill)<7200000UL?HIGH:LOW; };
    lastFill=0; acc=0; reset(); run(3UL*DAY_MS);
    printf("  3-day runs=%lu\n", totalRuns);
    CHECK(state!=LOCKOUT && totalRuns>=30, "normal 3-day operation, no false lockout"); }
  return fails;
}

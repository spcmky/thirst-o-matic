#include <cstdio>
#include <cstdint>
#include <functional>
#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define LED_BUILTIN 13
#define F(x) x
static unsigned long g_now=0; static int g_pins[32]; static std::function<int(unsigned long)> g_sensor;
static int g_relay_on_ms=0; static bool g_verbose=false;
unsigned long millis(){return g_now;}
void delay(unsigned long ms){ if(g_pins[2]==LOW) g_relay_on_ms+=ms; g_now+=ms; }
void pinMode(int,int){}
void digitalWrite(int p,int v){g_pins[p]=v;}
int digitalRead(int p){ if(p==3) return g_sensor(g_now); if(p==4) return HIGH; return g_pins[p]; }
void tone(int,int){} void noTone(int){}
struct S{ template<class T> void print(T v){ if(g_verbose) printv(v);} template<class T> void println(T v){ if(g_verbose){printv(v);printf("\n");}} void println(){if(g_verbose)printf("\n");}
 void begin(int){} void printv(const char*s){printf("%s",s);} void printv(unsigned long v){printf("%lu",v);} void printv(int v){printf("%d",v);} void printv(unsigned v){printf("%u",v);} } Serial;

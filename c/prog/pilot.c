/* SPDX-License-Identifier: GPL-3.0-only */
#include "universal/pilot_core.h"
#ifdef PILOT_HOST
#include <stdio.h>
static void con_out(const char *s) { fputs(s,stdout); }
static int con_key(void) { return getchar(); }
#else
#include <mv/syscall.h>
#include <string.h>
static void con_out(const char *s) { mv_print(s); }
static int con_key(void) { return mv_syscall(SYS_GETCHAR,0,0,0,0,0)&255; }
#endif
static int con_read(const char *prompt,char *buf,unsigned cap) {
    unsigned n=0;
    int over=0;
    con_out(prompt);
    for (;;) {
        int c=con_key();
        if(c<0 || c==27 || c==3) return -1;
        if(c==13 || c==10) break;
        if(c==8 || c==127) {
            if(n && !over) --n;
#ifndef PILOT_HOST
            con_out("\b \b");
#endif
            continue;
        }
        if(c<32 || c>126) continue;
        if(n+1>=cap) { over=1; continue; }
        buf[n++]=(char)c;
#ifndef PILOT_HOST
        char echo[2]={(char)c,0}; con_out(echo);
#endif
    }
    buf[n]=0;
#ifndef PILOT_HOST
    con_out("\r\n");
#endif
    if(over) { con_out("[LINE TOO LONG]\r\n"); return -2; }
    return (int)n;
}
#ifndef PILOT_HOST
static unsigned pos;
static char result_buf[128];
static void capture(const char *s) {
    while(*s && pos+1<sizeof result_buf) result_buf[pos++]=*s++;
    result_buf[pos]=0;
}
static int unused_read(const char *p,char *b,unsigned n) {
    (void)p;(void)b;(void)n;return -1;
}
static int selftest(void) {
    const char *lines[]={"C:A=99+2","T:#A","Q:99","T:#Z","E:"};
    count=sizeof lines/sizeof lines[0]; pos=0;
    for(unsigned i=0;i<count;++i) copy(program[i],lines[i]);
    Console c={capture,unused_read};execute(&c);
    if(strcmp(result_buf,"01\r\n64\r\n[END]\r\n")) {
        con_out("PILOT_FAIL\n");return 1;
    }
    con_out("PILOT_OK\n");return 0;
}
#endif
int main(void) {
#ifndef PILOT_HOST
    char args[512]={0};
    mv_getargs(args,sizeof args);
    if(strstr(args,"--selftest")) return selftest();
#endif
    Console c={con_out,con_read};return editor(&c);
}

/* SPDX-License-Identifier: GPL-3.0-only
 * HB PILOT portable core, derived from HB_PILOT commit 68caef1.
 * Copyright (c) 2026 James Temple. See repository NOTICE and GPLv3.
 */
#include <stdint.h>
#include <stddef.h>

#define LINES 24
#define WIDTH 64
#define DEPTH 16
typedef struct {
    void (*out)(const char *);
    int (*read)(const char *,char *,unsigned);
} Console;
static char program[LINES][WIDTH], answer[WIDTH], input[WIDTH];
static unsigned count, pc, depth, matched, vars[26], returns[DEPTH], seed;
static char strings[26][15];
static void copy(char *d,const char *s) { while ((*d++=*s++)) {} }
static int equal(const char *a,const char *b) {
    while (*a && *a==*b) { ++a; ++b; }
    return *a==*b;
}
static int idx(char c) { return c>='A' && c<='Z' ? c-'A' : -1; }
static int digit(char c) { return c>='0' && c<='9' ? c-'0' : -1; }
static void number(Console *c,unsigned n) {
    char s[3]; unsigned tens=0;
    while(n>=10) { n-=10; ++tens; }
    s[0]=(char)('0'+tens); s[1]=(char)('0'+n); s[2]=0; c->out(s);
}
static int operand(const char **p) {
    int i=idx(**p);
    if(i>=0) { ++*p; return (int)vars[i]; }
    i=digit(**p);
    if(i<0) return -1;
    ++*p;
    int j=digit(**p);
    if(j>=0) { ++*p; i=i*10+j; }
    return i;
}
static int label(char name) {
    for(unsigned i=0;i<count;++i)
        if(program[i][0]=='%' && program[i][1]==name && program[i][2]==':') return (int)i;
    return -1;
}
static int match(const char *p) {
    while(*p) {
        unsigned i=0;
        while(p[i] && p[i]!=',' && p[i]==answer[i]) ++i;
        if(i && (!p[i] || p[i]==',')) return 1;
        while(*p && *p!=',') ++p;
        if(*p) ++p;
    }
    return 0;
}
static void execute(Console *c) {
    pc=depth=matched=0; seed=165; answer[0]=0;
    for(unsigned i=0;i<26;++i) { vars[i]=0; strings[i][0]=0; }
    for(unsigned budget=0;budget<4096;++budget) {
        if(pc>=count) goto end;
        const char *p=program[pc++];
        if(*p=='%') { if(idx(p[1])<0 || p[2]!=':') goto bad; p+=3; if(!*p) continue; }
        char op=*p++;
        if(*p++!=':') goto bad;
        while(op=='Y' || op=='N') {
            if(matched!=(unsigned)(op=='Y')) { op=0; break; }
            if(!*p) goto bad;
            op=*p++; if(*p++!=':') goto bad;
        }
        if(!op) continue;
        int i,a,b,target; char oper;
        switch(op) {
        case 'T':
            while(*p) {
                if(*p=='#') { ++p; i=idx(*p); if(i<0) goto bad; ++p; number(c,vars[i]); }
                else if(*p=='$') { ++p; i=idx(*p); if(i<0) goto bad; ++p; c->out(strings[i]); }
                else { char s[2]={*p++,0}; c->out(s); }
            }
            c->out("\r\n"); break;
        case 'A':
            i=-1;
            if(*p) { if((*p!='#' && *p!='$') || (i=idx(p[1]))<0 || p[2]) goto bad; }
            int accepted=c->read("? ",input,WIDTH);
            if(accepted==-2) goto bad;
            if(accepted<0) goto end;
            if(*p=='$') {
                unsigned j=0; while(j<14 && input[j]) { strings[i][j]=input[j]; ++j; }
                strings[i][j]=0; break;
            }
            if(i>=0) {
                a=digit(input[0]); if(a<0) goto bad;
                if(input[1]) { b=digit(input[1]); if(b<0 || input[2]) goto bad; a=a*10+b; }
                vars[i]=(unsigned)a;
            } else {
                unsigned j=0; while(j<48 && input[j]) { answer[j]=input[j]; ++j; }
                answer[j]=0;
            }
            break;
        case 'M': matched=(unsigned)match(p); break;
        case 'B': case 'Z':
            i=idx(*p); if(i<0 || p[1]) goto bad;
            vars[i]=op=='Z'?0:(vars[i]==99?0:vars[i]+1); break;
        case 'J': case 'U':
            if(idx(*p)<0 || p[1] || (target=label(*p))<0) goto bad;
            if(op=='U') { if(depth==DEPTH) goto bad; returns[depth++]=pc; }
            pc=(unsigned)target; break;
        case 'R':
            if(*p || !depth) goto bad;
            pc=returns[--depth]; break;
        case 'C':
            i=idx(*p); if(i<0 || p[1]!='=') goto bad; p+=2;
            a=operand(&p); if(a<0) goto bad;
            if(*p) {
                oper=*p++; b=operand(&p); if(b<0 || *p) goto bad;
                if(oper=='+') a+=b;
                else if(oper=='-') a+=100-b;
                else if(oper=='*') a*=b;
                else if(oper=='/') {
                    if(!b) { c->out("DIVISION BY ZERO\r\n"); return; }
                    int q=0; while(a>=b) { a-=b; ++q; } a=q;
                } else goto bad;
            }
            while(a>=100) a-=100;
            vars[i]=(unsigned)a; break;
        case 'X':
            a=operand(&p); if(a<0 || !*p) goto bad;
            oper=*p++; b=operand(&p); if(b<0 || *p) goto bad;
            if(oper=='=') matched=a==b;
            else if(oper=='<') matched=a<b;
            else if(oper=='>') matched=a>b;
            else goto bad;
            break;
        case 'Q':
            a=digit(p[0]); if(a<0) goto bad;
            b=digit(p[1]); if(b<0 || p[2]) goto bad;
            a=a*10+b; if(!a) goto bad;
            do { seed=(seed>>1)^((seed&1)?0xb8:0); } while(seed>(unsigned)a);
            vars[25]=seed-1; break;
        case 'E': goto end;
        default: goto bad;
        }
    }
    c->out("[STEP LIMIT]\r\n"); return;
bad:
    c->out("[PILOT ERROR]\r\n"); return;
end:
    c->out("[END]\r\n");
}
static int editor(Console *c) {
    count=0;
    c->out("Honey Badger PILOT / MellivoraOS 1.0\r\nEnter source lines. /RUN /LIST /NEW /DROP /QUIT\r\n");
    for(;;) {
        int n=c->read("PILOT> ",input,WIDTH);
        if(n==-2) continue;
        if(n<0) return 0;
        if(n==0) continue;
        if(input[0]=='/') {
            if(equal(input,"/QUIT")) return 0;
            if(equal(input,"/RUN")) execute(c);
            else if(equal(input,"/NEW")) count=0;
            else if(equal(input,"/DROP")) { if(count) --count; }
            else if(equal(input,"/LIST")) {
                for(unsigned i=0;i<count;++i) { c->out(program[i]); c->out("\r\n"); }
            } else c->out("Commands: /RUN /LIST /NEW /DROP /QUIT\r\n");
        } else if(count==LINES) c->out("Program full (24 lines).\r\n");
        else copy(program[count++],input);
    }
}

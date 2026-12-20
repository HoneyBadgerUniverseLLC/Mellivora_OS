/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Honey Badger Universe LLC
 * Graphical framebuffer and console frontend for the shared TesseraGrid 64x64 engine.
 */
#include "universal/tessera_engine.h"
#include <stdio.h>
#include <string.h>
#ifdef TESSERA_HOST
static int key(void) { return getchar(); }
static void clear_screen(void) {}
#else
#include <mv/syscall.h>
static int key(void) { return mv_syscall(SYS_GETCHAR,0,0,0,0,0)&255; }
static void clear_screen(void) { mv_syscall(SYS_CLEAR,0,0,0,0,0); }
#endif
static tg_grid grid;
static tg_tracker tracker;
static void reset_repeat(void) {tg_track_reset(&tracker,&grid);}
static unsigned tracked_step(void) {tg_step(&grid);return tg_track_observe(&tracker,&grid);}
static void find_repeat(void) {
    for(unsigned i=0;i<64;++i) if(tracked_step()) break;
}
static unsigned cx,cy,rule;
static void glider(void) {
    tg_clear(&grid);
    tg_set(&grid,1,0,1);tg_set(&grid,2,1,1);
    tg_set(&grid,0,2,1);tg_set(&grid,1,2,1);tg_set(&grid,2,2,1);
}
static int selftest(void) {
    grid.wrap=0;tg_rule(&grid,0);glider();
    for(unsigned i=0;i<4;++i) tg_step(&grid);
    if(grid.generation!=4 || grid.population!=5 ||
       !tg_get(&grid,2,1)||!tg_get(&grid,3,2)||!tg_get(&grid,1,3)||
       !tg_get(&grid,2,3)||!tg_get(&grid,3,3)) return 1;
    tg_clear(&grid);tg_set(&grid,10,10,1);tg_set(&grid,11,10,1);tg_set(&grid,12,10,1);
    tg_step(&grid);
    if(grid.population!=3||!tg_get(&grid,11,9)||!tg_get(&grid,11,11)) return 1;
    puts("TESSERA_OK");return 0;
}
static void draw_console(void) {
    unsigned x0=(cx/32)*32,y0=(cy/16)*16;
    const char *names[]={"Life B3/S23","HighLife B36/S23","Seeds B2/S"};
    clear_screen();
    printf("TesseraGrid 64x64 | %s | %s\n",names[rule],grid.wrap?"wrap":"bounded");
    printf("Generation %u  Population %u  Cursor %u,%u\n",grid.generation,grid.population,cx,cy);
    for(unsigned y=y0;y<y0+16;++y) {
        char row[33];
        for(unsigned x=x0;x<x0+32;++x) {
            unsigned live=tg_get(&grid,x,y);
            row[x-x0]=x==cx&&y==cy?(live?'@':'+'):(live?'#':'.');
        }
        row[32]=0;puts(row);
    }
    puts("WASD/Arrows move | Space toggle | N step | G glider");
    puts("R random | C clear | B rule | T wrap | Q exit");
    puts("F find repeat (max 64 steps; 4-frame history, shift <= 1)");
    if(tracker.period) printf("Repeat period %u shift (%d,%d)\n",(unsigned)tracker.period,(int)tracker.dx,(int)tracker.dy);
}
#ifndef TESSERA_HOST
/* SYS_FRAMEBUF is a multi-register result ABI, unlike ordinary syscalls. */
static uint32_t *frame;
static unsigned fw,fh;
static int graphics_start(void) {
    unsigned a=SYS_FRAMEBUF,b=1,c=1024,d=768,s=32;
    __asm__ volatile("int $0x80" : "+a"(a),"+b"(b),"+c"(c),"+d"(d),"+S"(s) :: "memory","cc");
    if ((int)a<0) return 0;
    a=SYS_FRAMEBUF;b=0;
    __asm__ volatile("int $0x80" : "+a"(a),"+b"(b),"+c"(c),"+d"(d) :: "memory","cc");
    if (!a || (int)a<0 || b!=1024 || c!=768 || d!=32) {
        mv_syscall(SYS_FRAMEBUF,2,0,0,0,0);return 0;
    }
    frame=(uint32_t*)a;fw=b;fh=c;return 1;
}
static void rect(unsigned x,unsigned y,unsigned w,unsigned h,uint32_t color) {
    if (x>=fw || y>=fh) return;
    if (w>fw-x) w=fw-x;
    if (h>fh-y) h=fh-y;
    for(unsigned j=0;j<h;++j)
        for(unsigned i=0;i<w;++i) frame[(y+j)*fw+x+i]=color;
}
static void label(unsigned x,unsigned y,const char *str,uint32_t color) {
    mv_syscall(SYS_FRAMEBUF,3,x,y,(uint32_t)str,color);
}
static void draw_graphics(void) {
    const char *names[]={"Life B3/S23","HighLife B36/S23","Seeds B2/S"};
    char status[100];
    rect(0,0,fw,fh,0xE9EDF0);
    rect(24,16,976,42,0x244B56);
    label(40,29,"TesseraGrid  |  Cellular automata",0xFFFFFF);
    rect(24,68,642,642,0x64767B);
    for(unsigned y=0;y<64;++y) for(unsigned x=0;x<64;++x) {
        unsigned px=25+x*10,py=69+y*10;
        rect(px,py,9,9,tg_get(&grid,x,y)?0x227D68:0xF7F9F9);
        if(x==cx&&y==cy) {
            rect(px,py,9,2,0xD98228);rect(px,py+7,9,2,0xD98228);
            rect(px,py,2,9,0xD98228);rect(px+7,py,2,9,0xD98228);
        }
    }
    rect(690,68,310,642,0xFFFFFF);
    label(710,90,names[rule],0x244B56);
    label(710,116,grid.wrap?"Boundary: wrap":"Boundary: bounded",0x244B56);
    snprintf(status,sizeof status,"Generation: %u",grid.generation);label(710,155,status,0x244B56);
    snprintf(status,sizeof status,"Population: %u",grid.population);label(710,181,status,0x244B56);
    snprintf(status,sizeof status,"Cursor: %u,%u",cx,cy);label(710,207,status,0x244B56);
    label(710,254,"CONTROLS",0x244B56);
    label(710,286,"Arrows / WASD  Move",0x24363B);
    label(710,314,"Space          Toggle",0x24363B);
    label(710,342,"N              Step",0x24363B);
    label(710,370,"G              Glider",0x24363B);
    label(710,398,"R              Random",0x24363B);
    label(710,426,"C              Clear",0x24363B);
    label(710,454,"B              Rule",0x24363B);
    label(710,482,"T              Boundary",0x24363B);
    label(710,510,"F              Find repeat",0x24363B);
    label(710,538,"Q / Esc        Exit",0x24363B);
    label(710,580,"64 steps; 4-frame history",0x244B56);
    if(tracker.period) {
        snprintf(status,sizeof status,"Period %u shift (%d,%d)",(unsigned)tracker.period,(int)tracker.dx,(int)tracker.dy);
        label(710,606,status,0x244B56);
    }
    label(25,728,"64 x 64 cells  |  Green: alive  |  Amber: cursor",0x244B56);
    mv_syscall(SYS_FRAMEBUF,4,0,0,0,0);
}
#endif
#ifdef TESSERA_HOST
int main(int argc,char **argv) {
    if(argc!=2 || strcmp(argv[1],"--interactive")) return selftest();
#else
int main(void) {
    char args[512]={0};mv_getargs(args,sizeof args);
    if(strstr(args,"--selftest")) return selftest();
#endif
    rule=0;cx=cy=0;grid.wrap=0;tg_rule(&grid,rule);glider();reset_repeat();
    uint32_t seed=1;
#ifndef TESSERA_HOST
    int graphical=!strstr(args,"--text") && graphics_start();
#endif
    for(;;) {
        #ifndef TESSERA_HOST
        if(graphical) draw_graphics(); else
#endif
        draw_console();
        int c=key();
        if(c<0||c==27||c=='q'||c=='Q') break;
        if(c=='w'||c=='W'||c==0x80) cy=(cy+63)%64;
        else if(c=='s'||c=='S'||c==0x81) cy=(cy+1)%64;
        else if(c=='a'||c=='A'||c==0x82) cx=(cx+63)%64;
        else if(c=='d'||c=='D'||c==0x83) cx=(cx+1)%64;
        else if(c==' ') {tg_set(&grid,cx,cy,!tg_get(&grid,cx,cy));reset_repeat();}
        else if(c=='n'||c=='N') tracked_step();
        else if(c=='f'||c=='F') find_repeat();
        else if(c=='g'||c=='G') {glider();reset_repeat();}
        else if(c=='r'||c=='R') {tg_random(&grid,seed++);reset_repeat();}
        else if(c=='c'||c=='C') {tg_clear(&grid);reset_repeat();}
        else if(c=='b'||c=='B') {rule=(rule+1)%3;tg_rule(&grid,rule);reset_repeat();}
        else if(c=='t'||c=='T') {grid.wrap^=1;reset_repeat();}
    }
#ifndef TESSERA_HOST
    if(graphical) mv_syscall(SYS_FRAMEBUF,2,0,0,0,0);
#endif
    return 0;
}

/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Honey Badger Universe LLC
 * Bounded console frontend for the shared TesseraGrid 64x64 engine.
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
static void draw(void) {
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
}
int main(void) {
#ifdef TESSERA_HOST
    return selftest();
#else
    char args[512]={0};mv_getargs(args,sizeof args);
    if(strstr(args,"--selftest")) return selftest();
#endif
    rule=0;cx=cy=0;grid.wrap=0;tg_rule(&grid,rule);glider();
    uint32_t seed=1;
    for(;;) {
        draw();int c=key();
        if(c<0||c==27||c=='q'||c=='Q') break;
        if(c=='w'||c=='W'||c==0x80) cy=(cy+63)%64;
        else if(c=='s'||c=='S'||c==0x81) cy=(cy+1)%64;
        else if(c=='a'||c=='A'||c==0x82) cx=(cx+63)%64;
        else if(c=='d'||c=='D'||c==0x83) cx=(cx+1)%64;
        else if(c==' ') tg_set(&grid,cx,cy,!tg_get(&grid,cx,cy));
        else if(c=='n'||c=='N') tg_step(&grid);
        else if(c=='g'||c=='G') glider();
        else if(c=='r'||c=='R') tg_random(&grid,seed++);
        else if(c=='c'||c=='C') tg_clear(&grid);
        else if(c=='b'||c=='B') {rule=(rule+1)%3;tg_rule(&grid,rule);}
        else if(c=='t'||c=='T') grid.wrap^=1;
    }
    return 0;
}

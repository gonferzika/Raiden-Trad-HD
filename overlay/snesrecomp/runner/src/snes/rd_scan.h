#pragma once
#include "ppu.h"
/* Optional side channel: only the row being composited, never save-state data. */
typedef struct {
  uint8_t slot, u, v, size;
} RdObj;
typedef void RdScan(Ppu *,unsigned,const RdObj *,int,int,bool,unsigned,bool);
extern RdScan *rd_scan;
extern PpuZbufType rd_under[2][256];

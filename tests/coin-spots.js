// Where may a coin sit? Shared by tests/levels.test.js (the regression check)
// and by whoever edits levels.js next.
//
// A coin must not overlap anything that hits, shoves or slows the player:
// a coin under a crusher or inside a spinning arm cannot be collected without
// taking the hit. Surfaces you ride on purpose ARE allowed — pads, belts,
// islands, discs, fans, tiles, elevators — a coin above one is the reward.
'use strict';
const MARGIN = 0.5;     // metres of clear space wanted around a coin

function roadX(L){ return [Math.min(L.road[0][0], L.road[1][0]), Math.max(L.road[0][0], L.road[1][0])]; }

// one entry per hazard: {k, x0,x1,z0,z1} or {k, cx,cz,r}
function hazardZones(L){
  const out = [];
  const [rx0, rx1] = roadX(L);
  const rect = (k, x0, x1, z0, z1) => out.push({ k, x0: x0 - MARGIN, x1: x1 + MARGIN, z0: z0 - MARGIN, z1: z1 + MARGIN });
  const circle = (k, cx, cz, r) => out.push({ k, cx, cz, r: r + MARGIN });
  for(const o of L.obstacles){
    const cx = o.x || 0;
    switch(o.k){
      case 'mill':      rect(o.k, cx - o.r - 0.3, cx + o.r + 0.3, o.z - 0.24, o.z + 0.24); break;     // blade plane
      case 'roller':    rect(o.k, rx0, rx1, o.z - o.r*0.92, o.z + o.r*0.92); break;                     // sweeps the whole road
      case 'crusher':   rect(o.k, o.x[0], o.x[1], o.z - 1.15, o.z + 1.15); break;                      // slab + head overhang
      case 'pendulum':  rect(o.k, cx - (o.arm + 0.5)*0.841 - 0.98, cx + (o.arm + 0.5)*0.841 + 0.98, o.z - 0.98, o.z + 0.98); break;
      case 'rotator':   circle(o.k, cx, o.z, o.r + 0.24); break;                                     // arm + tip ball
      case 'bumper':    circle(o.k, o.x, o.z, o.r*0.85); break;
      case 'honey':     rect(o.k, cx - o.w/2, cx + o.w/2, o.z - o.d/2, o.z + o.d/2); break;
      case 'wall':      rect(o.k, cx - o.w/2, cx + o.w/2, o.z - o.d/2, o.z + o.d/2); break;
      case 'puncher': {
        // the glove only covers its own side of the road
        const reach = 0.3 + (o.len || 3.4) + 0.62;
        const x0 = o.side === -1 ? rx0 : rx1 - reach, x1 = o.side === -1 ? rx0 + reach : rx1;
        rect(o.k, x0, x1, o.z - 0.62, o.z + 0.62);
        break;
      }
    }
  }
  return out;
}

// the hazard a coin at (x, z) would sit in, or null when the spot is clear
function hazardAt(L, x, z){
  for(const h of hazardZones(L)){
    if(h.r !== undefined){
      if(Math.hypot(x - h.cx, z - h.cz) <= h.r) return h.k;
    } else if(x >= h.x0 && x <= h.x1 && z >= h.z0 && z <= h.z1){
      return h.k;
    }
  }
  return null;
}

module.exports = { hazardZones, hazardAt, MARGIN };

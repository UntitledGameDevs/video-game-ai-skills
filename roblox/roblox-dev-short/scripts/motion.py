"""Dependency-free 60 Hz movement helpers. Coordinates in studs, Z up, +Y forward."""
from math import sin, cos, pi, exp, hypot, floor, dist

def ease(x):
    s=max(0.,min(1.,x))
    return s*s*(3-2*s)

def road(t,speed,brake,stop):
    """Root Y. Arrive at zero with smoothly decelerating velocity."""
    if stop<=brake:
        raise ValueError("Brake must precede stop")
    if t>=stop:
        return 0.
    span=stop-brake
    dt=max(0.,t-brake)
    return -speed*(brake+.5*span-t+dt**3/span**2-.5*dt**4/span**3)

def foot(t,side,travel,period=44,stance=.55,width=.55,lift=.31,ground=None):
    """World-space sole target, plus normalized weight. Each foot holds still through stance."""
    if side not in (-1,1) or period<=0 or not 0<stance<1:
        raise ValueError("Check side, stride period and stance")
    phase=0 if side==1 else period*.5
    start=phase+period*floor((t-phase)/period)
    a=travel(start+period*stance*.5)
    b=travel(start+period*(1+stance*.5))
    u=(t-start)/period
    p=max(0.,(u-stance)/(1-stance))
    w=ease(p)
    drive=min(1.,abs(b-a)/(width*2))
    x=side*(width+.05*sin(pi*p)*drive)
    y=a+(b-a)*w
    z=(ground(x,y,t) if ground else 0.)+lift*sin(pi*p)**2*drive
    weight=1.-drive*ease(min(p,1-p)*5)
    return (x,y,z),weight

def surface(x,y,t,impulses):
    """Sum local, delayed spring responses. Each event is (frame,x,y,depth,radius)."""
    dz=0.
    for onset,cx,cy,depth,radius in impulses:
        d=hypot(x-cx,y-cy)/radius
        age=(t-onset)/60-d*.105
        if age>=0:
            dz-=depth*exp(-d*d*1.35-age*4.5)*sin(age*19)
    return dz

def wave(t,along,amplitude=1.,delay=1.,period=2.6):
    """Lateral and vertical offsets along a creature, from head 0 to tail 1."""
    phase=2*pi*(t/60-delay*along)/period
    a=amplitude*ease(along)
    return a*sin(phase),a*.43*cos(phase*.99)

def pin_error(samples):
    """Measure one planted interval. Input rows are (sole XYZ, target XYZ) from the evaluated rig."""
    if not samples:
        raise ValueError("Sample a full stance")
    return dict(max_xy=max(dist(a[:2],b[:2]) for a,b in samples),
                min_clearance=min(a[2]-b[2] for a,b in samples),
                max_clearance=max(a[2]-b[2] for a,b in samples))

"""Draws ../figures/shared-load-lock-moves.png: a concept, seen from above, not to scale. Run from this folder."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as Rc, FancyBboxPatch, Circle
fig,axs=plt.subplots(2,2,figsize=(13,11.4)); G="#d9dfe4"; E="#333"
steps=[("1. Robot sets the sample in from above.\nLid closes, lock pumps down.",dict(s=(0,0),y=-1.45,x=-1.45,gs=0,gt=0,lid=1)),
("2. Sputter gate opens. Arm 1 pushes\nthe sample in for its iron.",dict(s=(0,2.6),y=2.25,x=-1.45,gs=1,gt=0)),
("3. Arm 1 brings it back and lets go.\nGate closes, lock fills with argon.",dict(s=(0,0),y=-1.45,x=-1.45,gs=0,gt=0,ar=1)),
("4. Tube gate opens. Arm 2 pushes the sample\ninto the furnace, then backs out.",dict(s=(4.4,0),y=-1.45,x=4.05,gs=0,gt=1,ar=1))]
for ax,(t,k) in zip(axs.flat,steps):
    ax.add_patch(Rc((-1,-1),2,2,fc="#dff0e2" if k.get("ar") else "white",ec=E,lw=2))
    ax.add_patch(Rc((-1,1.5),2,2,fc=G,ec=E,lw=2)); ax.add_patch(Rc((1.5,-.45),4.3,.9,fc="#f6dccb",ec=E,lw=2))
    ax.text(-1.15,2.5,"Sputter\nchamber",ha="right",va="center",fontsize=13); ax.text(3.7,.62,"Growth tube",ha="center",va="bottom",fontsize=13)
    ax.text(-1.15,-.7,"Load lock",ha="right",va="center",fontsize=13)
    ax.add_patch(Rc((-.7,1.0),1.4,.5,fc="#eee",ec="#888")); ax.add_patch(Rc((1.0,-.7),.5,1.4,fc="#eee",ec="#888"))
    if not k["gs"]: ax.add_patch(Rc((-.7,1.17),1.4,.16,fc="#444"))
    if not k["gt"]: ax.add_patch(Rc((1.17,-.7),.16,1.4,fc="#444"))
    ax.add_patch(Rc((-.22,-3.6),.44,2.6,fc="#cfdbe6",ec="#6b8299")); ax.add_patch(Rc((-4.6,-.22),3.6,.44,fc="#cfdbe6",ec="#6b8299"))
    y,x=k["y"],k["x"]
    ax.plot([0,0],[-3.4 if y<0 else -1.6,y],color="#2b6ca3",lw=6,solid_capstyle="butt"); ax.plot([-4.4 if x<0 else -1.6,x],[0,0],color="#2b6ca3",lw=6,solid_capstyle="butt")
    ax.text(.4,-2.5,"Arm 1",fontsize=13,color="#2b6ca3",va="center"); ax.text(-3,.42,"Arm 2",fontsize=13,color="#2b6ca3",ha="center")
    sx,sy=k["s"]; ax.add_patch(Rc((sx-.3,sy-.3),.6,.6,fc="#d2352b",ec="#7a1610",zorder=5))
    ax.set_title(t,loc="left",fontsize=14.5,fontweight="bold"); ax.set_xlim(-4.8,6); ax.set_ylim(-3.8,3.7); ax.set_aspect("equal"); ax.axis("off")
fig.suptitle("Two motorized arms could move each sample without room air",x=.03,y=.985,ha="left",fontsize=20,fontweight="bold")
fig.text(.03,.015,"CONCEPT, seen from above, not to scale. Red: sample on its sled. Dark bars: closed gate valves. Green: argon. Pumps and the second sample spot are not shown.",fontsize=11,color="#666")
fig.subplots_adjust(left=.03,right=.98,top=.88,bottom=.05,hspace=.18,wspace=.05); fig.savefig("../figures/shared-load-lock-moves.png",dpi=140)

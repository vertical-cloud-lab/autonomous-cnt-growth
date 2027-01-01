"""Draws ../figures/two-seat-tray.png: a concept, seen from above, not to scale. Run from this folder."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as Rc
E="#333"; B="#2b6ca3"; RED="#d2352b"; BLK="#3a3a3a"
# s: shuttle center y (seats at +-.5); seats upper/lower: 'n' new, 'f' forest, None; tube content; rod: arm 2 tip x
S=[("1. New sample waits in the lower seat\nwhile the forest finishes growing.",dict(s=.5,up=None,lo="n",tube="f",rod=None,gt=0)),
("2. Arm 2 pulls the finished forest\nonto the empty upper seat.",dict(s=-.5,up="f",lo="n",tube=None,rod=-.35,gt=1)),
("3. Arm 1 shifts the tray by one seat.\nArm 2 pushes the new sample into the tube.",dict(s=.5,up="f",lo=None,tube="n",rod=3.6,gt=1)),
("4. Gate closes and growth starts. The forest\ncools, then the robot swaps it for a fresh one.",dict(s=.5,up="f",lo=None,tube="n",rod=None,gt=0))]
fig,axs=plt.subplots(2,2,figsize=(13,11.2))
def smp(ax,x,y,k):
    ax.add_patch(Rc((x-.33,y-.33),.66,.66,fc=RED if k=="n" else BLK,ec="black",zorder=6))
for ax,(t,k) in zip(axs.flat,S):
    ax.add_patch(Rc((-1.5,-1.6),3,3.2,fc="#dff0e2",ec=E,lw=2)); ax.add_patch(Rc((2,-.55),3.4,1.1,fc="#f6dccb",ec=E,lw=2))
    ax.add_patch(Rc((1.5,-.8),.5,1.6,fc="#eee",ec="#888")); ax.add_patch(Rc((-.9,1.6),1.8,.45,fc="#eee",ec="#888")); ax.add_patch(Rc((-.9,1.74),1.8,.17,fc="#444"))
    ax.text(0,2.2,"to sputter chamber",ha="center",fontsize=12,color="#555")
    if not k["gt"]: ax.add_patch(Rc((1.67,-.8),.17,1.6,fc="#444"))
    ax.add_patch(Rc((-.22,-3),.44,1.4,fc="#cfdbe6",ec="#6b8299")); ax.add_patch(Rc((-3.6,-.22),2.1,.44,fc="#cfdbe6",ec="#6b8299"))
    s=k["s"]; ax.plot([0,0],[-2.9,s-1],color=B,lw=6,solid_capstyle="butt",zorder=3)
    ax.add_patch(Rc((-.55,s-1),1.1,2,fc="#e8dcc0",ec="#8a7a50",lw=1.5,zorder=4))
    for sy,c in((s+.5,k["up"]),(s-.5,k["lo"])):
        ax.add_patch(Rc((-.4,sy-.4),.8,.8,fc="white",ec="#8a7a50",ls="--",zorder=5))
        if c: smp(ax,0,sy,c)
    if k["tube"]: smp(ax,4,0,k["tube"])
    r=k["rod"]; ax.plot([-3.5 if r is None else -2.6,-1.6 if r is None else r],[0,0],color=B,lw=6,solid_capstyle="butt",zorder=7)
    ax.text(.4,-2.4,"Arm 1 (holds the tray)",fontsize=12,color=B,va="center"); ax.text(-2.6,.42,"Arm 2",fontsize=12,color=B,ha="center"); ax.text(3.7,.7,"Growth tube",ha="center",va="bottom",fontsize=12)
    ax.text(-1.62,-1.35,"Load lock",ha="right",fontsize=12)
    ax.set_title(t,loc="left",fontsize=14,fontweight="bold"); ax.set_xlim(-3.8,5.6); ax.set_ylim(-3.1,2.6); ax.set_aspect("equal"); ax.axis("off")
fig.suptitle("A two-seat sliding tray swaps samples without stopping to pump",x=.03,y=.985,ha="left",fontsize=20,fontweight="bold")
fig.text(.03,.015,"CONCEPT, seen from above, not to scale. Red: new sample with its iron. Black: finished forest. Tan: tray. Green: argon. Dark bars: closed gate valves.",fontsize=11,color="#666")
fig.subplots_adjust(left=.03,right=.98,top=.88,bottom=.05,hspace=.2,wspace=.05); fig.savefig("../figures/two-seat-tray.png",dpi=140)

from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from attribution import read_fx,read_targets,attribution,aggregate

ROOT=Path(__file__).parent
def write(name,header,rows):
    with open(ROOT/"results"/name,"w",newline="",encoding="utf8") as file:
        w=csv.writer(file); w.writerow(header); w.writerows(rows)

def main():
    data=read_fx(ROOT/"data"/"fred_fx_2024_2025.csv"); targets=read_targets(ROOT/"data"/"monthly_weights.csv")
    rows=attribution(data,targets); summary=aggregate(rows)
    write("daily_attribution.csv",["date","model","portfolio_return","benchmark_return","portfolio_value","benchmark_value","EUR","GBP","JPY","cost"],rows)
    write("linked_attribution.csv",["model","portfolio_return","benchmark_return","EUR","GBP","JPY","cost","active_return","residual"],summary)
    plt.style.use("seaborn-v0_8-whitegrid")
    fig,ax=plt.subplots(2,1,figsize=(11,8),gridspec_kw={"height_ratios":[1.25,1]},layout="constrained")
    fig.get_layout_engine().set(rect=(.015,.05,.97,.94))
    c=["#174a7e","#df6c26","#2a9d8f"]
    for s,col in zip(summary,c):
        q=[r for r in rows if r[1]==s[0]]; ax[0].plot(np.arange(len(q)),[(r[4]-r[5])*100 for r in q],label=s[0],color=col,linewidth=2)
    q=[r for r in rows if r[1]==summary[0][0]]
    ticks=[i for i in range(len(q)) if i==0 or q[i][0][:7]!=q[i-1][0][:7]]
    ax[0].set_xticks(ticks,[q[i][0][5:7] for i in ticks])
    ax[0].set_title("Cumulative active return relative to equal weight",loc="left",weight="bold")
    ax[0].set_ylabel("Percentage points"); ax[0].set_xlabel("Month of 2025");ax[0].axhline(0,color="black",linewidth=.7);ax[0].legend(frameon=False,ncol=3,loc="best")
    x=np.arange(len(summary))
    for j,(key,color) in enumerate(zip(["EUR","GBP","JPY","Cost"],["#174a7e","#e8a23d","#2a9d8f","#b64242"])):
        ax[1].bar(x+(j-1.5)*.16,[s[3+j]*100 for s in summary],width=.16,label=key,color=color)
    ax[1].scatter(x,[s[7]*100 for s in summary],label="Total active",color="#111",marker="D",s=60,zorder=4)
    ax[1].set_xticks(x,[s[0] for s in summary])
    ax[1].set_title("Geometrically linked contributions (Carino)",loc="left",weight="bold")
    ax[1].set_ylim(-.7,3.2); ax[1].set_ylabel("Percentage points");ax[1].axhline(0,color="black",linewidth=.7);ax[1].legend(frameon=False,ncol=5,loc="upper left")
    fig.suptitle("2025 performance attribution | historical FX returns, hypothetical weights",fontsize=15,weight="bold")
    fig.text(.028,.012,"Source: Federal Reserve H.10 via FRED; Project 04 rebalance weights. Costs assumed; no currency carry.",fontsize=8)
    for ext in ("svg","png"):fig.savefig(ROOT/"results"/f"attribution.{ext}",dpi=170,bbox_inches="tight")
    for s in summary: print(s)

if __name__=="__main__":main()


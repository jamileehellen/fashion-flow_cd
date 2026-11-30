"""Versões para projeção das curvas e matrizes calculadas no notebook."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

def figuras_editoriais(raiz):
    destino=raiz/'results/figures'
    medidas=pd.read_csv(raiz/'results/tables/model_comparison_test.csv').set_index('modelo')
    pontos=pd.read_csv(raiz/'results/tables/roc_teste.csv')
    nomes=['KNN','Árvore de Decisão','Random Forest','MLP']
    fundo='#FAF9F7'
    cmap=LinearSegmentedColormap.from_list('fashionflow',['#F6F3EE','#B3A094','#6B473E'])
    with plt.rc_context({'font.size':12,'axes.facecolor':fundo,'figure.facecolor':fundo,'axes.spines.top':False,'axes.spines.right':False}):
        f,axes=plt.subplots(2,2,figsize=(6.6,4.8),layout='constrained')
        for ax,nome in zip(axes.flat,nomes):
            tn,fp,fn,tp=medidas.loc[nome,['TN','FP','FN','TP']].astype(int)
            mat=np.array([[tn,fp],[fn,tp]])
            ax.imshow(mat,vmin=0,vmax=367,cmap=cmap,aspect='auto')
            ax.set_xticks([0,1],['Menor','Alta']);ax.set_yticks([0,1],['Menor','Alta'])
            ax.set_xlabel('Prevista',fontsize=10);ax.set_ylabel('Real',fontsize=10)
            ax.tick_params(length=0,labelsize=10); ax.set_title(nome,fontsize=14,loc='left')
            for (linha,col),v in np.ndenumerate(mat):
                ax.text(col,linha,str(v),ha='center',va='center',fontsize=18,color='white' if v>200 else '#1D1D1D')
        f.savefig(destino/'matrizes_editorial.png',dpi=190);plt.close(f)
        fig,ax=plt.subplots(figsize=(6.3,4.4),layout='constrained')
        for nome,cor,ls in zip(nomes,['#92856B','#466667','#754034','#252525'],[':','--','-','-.']):
            curva=pontos[pontos.modelo==nome]
            ax.plot(curva.fpr,curva.tpr,ls,color=cor,lw=2.1,label=nome+'  '+f'{medidas.loc[nome,"AUC"]:.3f}'.replace('.',','))
        ax.plot([0,1],[0,1],color='#B7ADA2',ls='--',lw=1.2)
        ax.set(xlim=(0,1),ylim=(0,1.02),xlabel='Taxa de falsos positivos',ylabel='Sensibilidade (recall)')
        ax.grid(alpha=.15);ax.legend(loc='lower right',title='Modelo e AUC',frameon=False,fontsize=11)
        fig.savefig(destino/'roc_editorial.png',dpi=190);plt.close(fig)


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
        for modelos,colunas,arquivo in [(nomes,2,'matrizes_editorial.png'),(nomes+['Dummy majoritária','Todos positivos'],3,'matrizes_relatorio.png')]:
            f,axes=plt.subplots(2,colunas,figsize=(3.3*colunas,4.8),layout='constrained')
            for ax,nome in zip(axes.flat,modelos):
                tn,fp,fn,tp=medidas.loc[nome,['TN','FP','FN','TP']].astype(int)
                mat=np.array([[tn,fp],[fn,tp]])
                ax.imshow(mat,vmin=0,vmax=367,cmap=cmap,aspect='auto')
                ax.set_xticks([0,1],['Menor','Alta']);ax.set_yticks([0,1],['Menor','Alta'])
                ax.set_xlabel('Prevista',fontsize=10);ax.set_ylabel('Real',fontsize=10)
                ax.tick_params(length=0,labelsize=10); ax.set_title({'Dummy majoritária':'Sempre menor','Todos positivos':'Sempre alta'}.get(nome,nome),fontsize=14,loc='left')
                for (linha,col),v in np.ndenumerate(mat):
                    ax.text(col,linha,str(v),ha='center',va='center',fontsize=18,color='white' if v>=263 else '#1D1D1D')
            f.savefig(destino/arquivo,dpi=190);plt.close(f)
        fig,ax=plt.subplots(figsize=(6.3,4.4),layout='constrained')
        for nome,cor,ls in zip(nomes,['#92856B','#466667','#754034','#252525'],[':','--','-','-.']):
            curva=pontos[pontos.modelo==nome]
            ax.plot(curva.fpr,curva.tpr,ls,color=cor,lw=2.1,label=nome+'  '+f'{medidas.loc[nome,"AUC"]:.3f}'.replace('.',','))
        ax.plot([0,1],[0,1],color='#B7ADA2',ls='--',lw=1.2)
        ax.set(xlim=(0,1),ylim=(0,1.02),xlabel='Taxa de falsos positivos',ylabel='Sensibilidade')
        from matplotlib.ticker import FuncFormatter
        formato=FuncFormatter(lambda valor,pos: f'{valor:.1f}'.replace('.',','))
        ax.xaxis.set_major_formatter(formato)
        ax.yaxis.set_major_formatter(formato)
        ax.grid(alpha=.15);ax.legend(loc='lower right',title='Modelo e AUC',frameon=False,fontsize=11)
        fig.savefig(destino/'roc_editorial.png',dpi=190);fig.set_size_inches(8.8,3.05)
        ax.legend(loc='center left',bbox_to_anchor=(1.01,.50),title='Modelo e AUC',frameon=False,fontsize=12)
        fig.savefig(destino/'roc_relatorio.png',dpi=230)
        plt.close(fig)


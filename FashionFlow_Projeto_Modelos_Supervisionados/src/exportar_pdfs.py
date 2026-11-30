"""Exporta os editáveis com LibreOffice, usando perfil temporário e saída atômica."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTOS = [
    ROOT / 'reports' / 'Relatorio_analitico_FashionFlow.docx',
    ROOT / 'presentation' / 'FashionFlow_apresentacao.pptx',
]

def exportar(executavel, documentos):
    with tempfile.TemporaryDirectory(prefix='fashionflow_pdf_') as trabalho:
        diretorio = Path(trabalho)
        perfil = (diretorio / 'perfil').resolve().as_uri()
        for origem in documentos:
            subprocess.run([str(executavel), '-env:UserInstallation='+perfil, '--headless',
                            '--convert-to','pdf','--outdir',str(diretorio),str(origem)],
                           check=True,timeout=180)
            pdf = diretorio / (origem.stem+'.pdf')
            if not pdf.is_file() or pdf.stat().st_size < 500:
                raise RuntimeError(f'O PDF de {origem.name} não foi produzido.')
            saida = origem.with_suffix('.pdf')
            temporario = saida.with_suffix('.pdf.tmp')
            shutil.copyfile(pdf,temporario)
            temporario.replace(saida)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--soffice',default=shutil.which('soffice.com') or shutil.which('soffice'))
    args=parser.parse_args()
    if not args.soffice: parser.error('Indique o caminho do LibreOffice com --soffice.')
    exportar(args.soffice,DOCUMENTOS)


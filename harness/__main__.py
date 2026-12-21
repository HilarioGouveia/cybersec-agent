import argparse
import os
import sys
from .engine import Session,SKILLS


def main():
    parser=argparse.ArgumentParser(description='CyberSec Harness: execução declarativa de Skills')
    parser.add_argument('--provider',choices=['dry-run','ollama','openai-compatible','groq'],default=os.getenv('CYBERSEC_PROVIDER','dry-run'))
    parser.add_argument('--model',default=os.getenv('CYBERSEC_MODEL',''))
    parser.add_argument('--endpoint',default=os.getenv('CYBERSEC_ENDPOINT') or None,help='URL completa do endpoint de chat; padrão do provedor')
    parser.add_argument('--skill',choices=sorted(SKILLS))
    parser.add_argument('--ask',help='Envia solicitação e sai')
    parser.add_argument('--show-skills',action='store_true')
    args=parser.parse_args()
    if args.show_skills:
        for skill in SKILLS: print(skill)
        return 0
    session=Session(args.provider,args.model,args.endpoint)
    if args.ask is not None:
        try:
            selected,answer=session.ask(args.ask,args.skill)
            print('Skills:',', '.join(selected) if selected else '(geral)')
            print(answer)
            return 0
        except (ValueError,RuntimeError) as e:
            print('Erro:',e,file=sys.stderr)
            return 1
    print('CyberSec Harness | provedor:',args.provider,'| /sair para encerrar')
    while True:
        try: text=input('Você> ')
        except (EOFError,KeyboardInterrupt):
            print(); return 0
        if text.strip() in ('/sair','/exit'): return 0
        if not text.strip(): continue
        try:
            selected,answer=session.ask(text,args.skill)
            print('Skills:',', '.join(selected) if selected else '(geral)')
            print('Agente>',answer,'\n')
        except (ValueError,RuntimeError) as e:
            print('Erro:',e,file=sys.stderr)


if __name__=='__main__': raise SystemExit(main())

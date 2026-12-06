#!/usr/bin/env python3
"""Guardia contra MP4 inéditos en repos públicos (GENERAL). No borra nada ni cambia visibilidad.
  guardia_publica.py hook REPO_PUBLICO      → hook pre-commit: falla si se añade un .mp4 cuyo episodio no está en publicados.json
  guardia_publica.py informe REPO_PUBLICO   → lista los .mp4 ya presentes que NO constan como publicados
publicados.json (en la raíz del repo público): {"episodios": ["01", "02", ...]}; solo lo edita una persona al confirmar la publicación real.
Instalar: cp este archivo a REPO_PUBLICO/.git/hooks/pre-commit con la línea  python3 ruta/guardia_publica.py hook .  (o core.hooksPath)."""
import json, os, re, subprocess, sys


def permitidos(repo):
    f = os.path.join(repo, 'publicados.json')
    return set(json.load(open(f))['episodios']) if os.path.exists(f) else set()


def ep(path):
    m = re.match(r'(\d+)-', path.split('/')[0]); return m.group(1).zfill(2) if m else None


if __name__ == '__main__':
    modo, repo = sys.argv[1], sys.argv[2]; ok = permitidos(repo)
    if modo == 'hook':
        nuevos = subprocess.run(['git', '-C', repo, 'diff', '--cached', '--name-only', '--diff-filter=AM'], capture_output=True, text=True).stdout.split()
        mal = [n for n in nuevos if n.lower().endswith('.mp4') and ep(n) not in ok]
        if mal: sys.exit('BLOQUEADO: MP4 de episodios no confirmados como publicados (irían a un repo PÚBLICO):\n  ' + '\n  '.join(mal) + '\nGuárdalos en el almacén privado (almacen.py) y confirma en publicados.json solo cuando estén publicados de verdad.')
    else:
        fs = subprocess.run(['git', '-C', repo, 'ls-files'], capture_output=True, text=True).stdout.split()
        mal = [n for n in fs if n.lower().endswith('.mp4') and ep(n) not in ok]
        print(f'{len(mal)} MP4 en el repo público sin confirmar como publicados:'); [print(' ', n) for n in mal]

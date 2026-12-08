"""Gerador diario do @profjacsoel.
Uso:  python3 ferramentas/gerar.py SLOT [--teste] [--reemitir] [--sem-push]
SLOT: pt_feed (9h, imagem Portugues) | pt_video (12h, reel Portugues) | geo_video (18h, reel Geografia MA)
Imprime um JSON com o que o Claude deve publicar pelo Windsor. Nao publica nada.
"""
import sys, os, json, random, subprocess, datetime, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
REPO = 'profjacsoel/ig-posts'
RAW = f'https://raw.githubusercontent.com/{REPO}/main/'

LEG = {
 'pt_feed': ("Siga @profjacsoel para o gabarito comentado.\n\nVamos responder questão? Qual alternativa correta?\nComente sua resposta aqui embaixo.\n\n"
             "#concursopublico #português #concursosma #profjacsoel"),
 'pt_video': ("Siga @profjacsoel para o gabarito comentado.\n\nQuestão relâmpago de Português! Você tem 15 segundos.\nComente a letra da sua resposta aqui embaixo.\n\n"
              "#concursopublico #português #concursosma #profjacsoel #reels"),
 'geo_video': ("Siga @profjacsoel para o gabarito comentado.\n\nGeografia e História do Maranhão: você tem 15 segundos!\nComente a letra da sua resposta aqui embaixo.\n\n"
               "#concursounificadoma #geografiadomaranhão #historiadomaranhão #concursosma #profjacsoel"),
}
AREA = {'pt_feed': 'PORTUGUÊS', 'pt_video': 'PORTUGUÊS', 'geo_video': 'GEOGRAFIA E HISTÓRIA DO MARANHÃO'}

def hoje():
    fuso = datetime.timezone(datetime.timedelta(hours=-3))
    return datetime.datetime.now(fuso).date().isoformat()

def run(*a, **k):
    return subprocess.run(a, check=True, capture_output=True, text=True, **k).stdout.strip()

def esperar_url(url, tentativas=12, pausa=10):
    """Espera o arquivo ficar publico no GitHub (cache do raw pode atrasar)."""
    import urllib.request, time
    for i in range(tentativas):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=20)
            if r.status == 200: return True
        except Exception:
            pass
        time.sleep(pausa)
    return False

def main():
    slot = sys.argv[1]
    teste = '--teste' in sys.argv
    reemitir = '--reemitir' in sys.argv
    sem_push = '--sem-push' in sys.argv or teste
    caminho_estado = os.path.join(RAIZ, 'estado.json')
    est = json.load(open(caminho_estado))
    s = est['slots'][slot]
    data = hoje()
    if not teste:
        if data < s['inicio']:
            print(json.dumps({'acao': 'aguardar', 'motivo': f"este slot só começa em {s['inicio']}"}, ensure_ascii=False)); return
        if s.get('ultima_data') == data and not reemitir:
            print(json.dumps({'acao': 'ja_gerado_hoje', 'dica': 'use --reemitir para repetir a mesma questão'}, ensure_ascii=False)); return
    banco = json.load(open(os.path.join(RAIZ, 'banco', f"{s['banco']}.json")))
    por_id = {q['id']: q for q in banco}
    fila = est['filas'][s['banco']]
    if reemitir and s.get('ultima_data') == data:
        qid = s['ultima_id']; numero = s['numero'] - 1 if slot == 'pt_feed' else None
        gab_pend = s.get('gabarito_ontem')
    else:
        if fila['pos'] >= len(fila['ordem']):
            print(json.dumps({'acao': 'banco_esgotado', 'banco': s['banco']}, ensure_ascii=False)); return
        qid = fila['ordem'][fila['pos']]
        if teste and '--item' in sys.argv: qid = sys.argv[sys.argv.index('--item') + 1]
        numero = s['numero'] if slot == 'pt_feed' else None
        gab_pend = s.get('gabarito_pendente')
    item = por_id[qid]
    pasta_rel = f"publicados/{data}/{slot}" if not teste else None
    pasta = os.path.join(RAIZ, pasta_rel) if pasta_rel else '/tmp/amostra_' + slot
    os.makedirs(pasta, exist_ok=True)
    import pergunta_img
    if slot == 'pt_feed':
        pergunta_img.pergunta(item, numero, 'PORTUGUÊS', os.path.join(pasta, 'questao.jpg'))
        pergunta_img.gabarito(item, numero, 'PORTUGUÊS', os.path.join(pasta, 'gabarito.jpg'))
        midia, tipo = 'questao.jpg', 'imagem'
    else:
        import reel
        reel.gerar(item, AREA[slot], os.path.join(pasta, 'reel.mp4'))
        pergunta_img.gabarito(item, None, AREA[slot], os.path.join(pasta, 'gabarito.jpg'), tag='GABARITO DO REEL')
        midia, tipo = 'reel.mp4', 'video'
    json.dump(item, open(os.path.join(pasta, 'questao.json'), 'w'), ensure_ascii=False, indent=1)
    out = {'acao': 'publicar', 'slot': slot, 'tipo': tipo, 'questao_id': qid, 'data': data,
           'gabarito_correto': item['gab'], 'legenda': LEG[slot], 'pasta_local': pasta}
    if teste:
        out['acao'] = 'teste'; print(json.dumps(out, ensure_ascii=False)); return
    # estado
    if not (reemitir and s.get('ultima_data') == data):
        fila['pos'] += 1
        s['gabarito_ontem'] = gab_pend
        s['gabarito_pendente'] = f"{pasta_rel}/gabarito.jpg"
        if slot == 'pt_feed': s['numero'] += 1
        s['ultima_data'] = data; s['ultima_id'] = qid
    json.dump(est, open(caminho_estado, 'w'), ensure_ascii=False, indent=1)
    sha = None
    if not sem_push:
        os.chdir(RAIZ)
        run('git', 'add', '-A')
        run('git', '-c', 'user.name=Prof Jacsoel', '-c', 'user.email=contatos.professorjacsoel@gmail.com', 'commit', '-m', f'{slot} {data} {qid}')
        run('git', 'push', 'origin', 'HEAD:main')
        sha = run('git', 'rev-parse', 'HEAD')
    out['midia_url'] = RAW + f'{pasta_rel}/{midia}'
    out['url_publica_ok'] = esperar_url(out['midia_url'])
    if sha: out['midia_url_cdn'] = f'https://cdn.jsdelivr.net/gh/{REPO}@{sha}/{pasta_rel}/{midia}'
    out['gabarito_de_hoje_url'] = RAW + f'{pasta_rel}/gabarito.jpg'
    out['story_gabarito_anterior_url'] = (RAW + gab_pend) if gab_pend else None
    out['alt_text'] = 'Questão de concurso com cinco alternativas de A a E.'
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()

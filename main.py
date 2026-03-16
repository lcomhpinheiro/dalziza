import os
import subprocess
import yt_dlp
import time

PASTA = "./Downloads"
ARQUIVO_LINKS = "./links.txt"

os.makedirs(PASTA, exist_ok=True)


def converter_normalizar_repetir(entrada, saida):

    comando = [
        "ffmpeg",
        "-i", entrada,
        "-filter_complex",
        "[0:a]loudnorm=I=-16:TP=-1.5:LRA=11[a];[a][a]concat=n=2:v=0:a=1",
        "-vn",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "192k",
        saida,
        "-y"
    ]

    subprocess.run(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def baixar_audio(link):

    tentativas = 3

    for tentativa in range(1, tentativas + 1):

        print(f"Baixando: {link}  (tentativa {tentativa}/{tentativas})")

        ydl_opts = {
            "outtmpl": os.path.join(PASTA, "%(title)s [%(id)s].%(ext)s"),
            "format": "bestaudio/best",
            "noplaylist": False,
            "quiet": False,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(link, download=True)
                arquivo = ydl.prepare_filename(info)

            if os.path.exists(arquivo):
                return arquivo, info

        except Exception as e:
            print(f"Erro na tentativa {tentativa}: {e}")

        time.sleep(1)

    print(f"FALHA ao baixar: {link}")
    return None, None



def processar_link(link):

    arquivo, info = baixar_audio(link)
    if not arquivo:
        return None

    mp3 = os.path.splitext(arquivo)[0] + ".mp3"

    print("Convertendo, normalizando e duplicando...")
    converter_normalizar_repetir(arquivo, mp3)

    if arquivo != mp3 and os.path.exists(arquivo):
        os.remove(arquivo)

    print(f"Finalizado: {mp3}")

    return {
        "titulo": info.get("title", "???"),
        "id": info.get("id", "???"),
        "arquivo": os.path.abspath(mp3),
        "link": link,
    }


def ler_links():

    if not os.path.exists(ARQUIVO_LINKS):
        print(f"Arquivo {ARQUIVO_LINKS} não encontrado")
        return []

    with open(ARQUIVO_LINKS, "r", encoding="utf-8") as f:
        links = [linha.strip() for linha in f if linha.strip()]

    return links


def baixar_lista(links):

    resultados = []
    falhas = []

    for link in links:
        r = processar_link(link)

        if r:
            resultados.append(r)
        else:
            falhas.append(link)

    log_path = os.path.join(PASTA, "log.txt")

    with open(log_path, "w", encoding="utf-8") as log:

        log.write("LOG DOS ARQUIVOS GERADOS\n")
        log.write("==========================\n\n")

        for i, item in enumerate(resultados, start=1):

            log.write(f"{i} - {item['arquivo']}\n")
            log.write(f"     Título: {item['titulo']}\n")
            log.write(f"     ID:     {item['id']}\n")
            log.write(f"     Link:   {item['link']}\n\n")

        if falhas:
            log.write("\n\nFALHAS:\n")
            for f in falhas:
                log.write(f" - {f}\n")

    print("\nLog gerado em:", log_path)

    print("\n==============================")
    print("PROCESSO FINALIZADO")
    print(f"Sucesso: {len(resultados)}/{len(links)}")
    print(f"Falhas: {len(falhas)}")

    if falhas:
        print("\nLinks que falharam:")
        for f in falhas:
            print(" -", f)

    print("==============================\n")

if __name__ == "__main__":

    lista_de_links = ler_links()

    if not lista_de_links:
        print("Nenhum link encontrado.")
    else:
        baixar_lista(lista_de_links)
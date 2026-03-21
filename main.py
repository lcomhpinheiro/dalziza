import os
import subprocess
import yt_dlp
import time

def perguntar_config():


    pasta = "./Downloads"
    arquivo_links = "./links"

    converter = input("Converter para MP3? (s/n): ").lower() == "s"
    normalizar = input("Normalizar áudio? (s/n): ").lower() == "s"
    repetir = input("Repetir áudio 2x? (s/n): ").lower() == "s"

    apagar = input("Apagar arquivo original? (s/n): ").lower() == "s"
    playlist = input("Baixar playlist inteira? (s/n): ").lower() == "s"

    bitrate = input("Bitrate (default: 192k): ").strip() or "192k"

    return {
        "pasta": pasta,
        "arquivo_links": arquivo_links,
        "converter": converter,
        "normalizar": normalizar,
        "repetir": repetir,
        "apagar": apagar,
        "playlist": playlist,
        "bitrate": bitrate
    }

def montar_filtro(config):
    filtros = []

    if config["normalizar"]:
        filtros.append("loudnorm=I=-16:TP=-1.5:LRA=11")

    filtro_base = ",".join(filtros) if filtros else "anull"

    if config["repetir"]:
        return f"[0:a]{filtro_base}[a];[a][a]concat=n=2:v=0:a=1"

    return f"[0:a]{filtro_base}"


def converter_audio(entrada, saida, config):
    comando = [
        "ffmpeg",
        "-i", entrada,
        "-filter_complex", montar_filtro(config),
        "-vn",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", config["bitrate"],
        saida,
        "-y"
    ]

    subprocess.run(comando, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def baixar_audio(link, config):
    for tentativa in range(3):

        ydl_opts = {
            "outtmpl": os.path.join(config["pasta"], "%(title)s [%(id)s].%(ext)s"),
            "format": "bestaudio/best",
            "noplaylist": not config["playlist"],
            "quiet": True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(link, download=True)
                arquivo = ydl.prepare_filename(info)

            if os.path.exists(arquivo):
                return arquivo, info

        except:
            time.sleep(1)

    return None, None

def processar_link(link, config):
    arquivo, info = baixar_audio(link, config)
    if not arquivo:
        return None

    arquivo_final = arquivo

    if config["converter"]:
        mp3 = os.path.splitext(arquivo)[0] + ".mp3"

        converter_audio(arquivo, mp3, config)

        if config["apagar"] and os.path.exists(arquivo):
            os.remove(arquivo)

        arquivo_final = mp3

    return {
        "titulo": info.get("title", "???"),
        "arquivo": os.path.abspath(arquivo_final),
        "link": link,
    }


def ler_links(path):
    if not os.path.exists(path):
        return []

    with open(path, "r", encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip()]


if __name__ == "__main__":
    config = perguntar_config()

    os.makedirs(config["pasta"], exist_ok=True)

    links = ler_links(config["arquivo_links"])

    if not links:
        print("Nenhum link encontrado.")
    else:
        sucesso = 0

        for link in links:
            if processar_link(link, config):
                sucesso += 1

        print(f"\nFinalizado: {sucesso}/{len(links)}")
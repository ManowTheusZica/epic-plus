# -*- coding: utf-8 -*-
"""
Epic Plus - Seletor de Dificuldade
Coloque este arquivo na MESMA pasta dos 4 arquivos EpicPlus_*.bytes.
Rode com duplo clique ou: python Seletor_Dificuldade.py

Ele troca o arquivo de balancing do jogo pela dificuldade escolhida,
guardando backup do que estava antes.
"""
import os
import shutil
import hashlib
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

AQUI = os.path.dirname(os.path.abspath(__file__))
NOME_JOGO = "live_SerializedBalancingDataContainer_3.0.1.bytes"

PERFIS = [
    ("FACIL", "EpicPlus_FACIL.bytes",
     "Moedas x20 | XP x5 | porco dourado 95% | curva de XP -50%",
     "Para quem quer ver o jogo inteiro rapido. Nada de grind."),
    ("NORMAL", "EpicPlus_NORMAL.bytes",
     "Moedas x10 | XP x5 | porco dourado 85% | curva de XP -40%",
     "O equilibrio do mod: progresso rapido sem virar passeio."),
    ("DIFICIL", "EpicPlus_DIFICIL.bytes",
     "Moedas x3 | XP x2 | porco dourado 50% | curva de XP -20%",
     "Cada moeda pesa. Voce vai pensar antes de gastar."),
    ("DESAFIO", "EpicPlus_DESAFIO.bytes",
     "Moedas x1 | XP x1 | porco dourado 30% | curva de XP original",
     "Economia original do jogo. Skins e calendario continuam liberados."),
]

CAMINHOS_COMUNS = [
    r"C:\Program Files (x86)\Steam\steamapps\common\Angry Birds Epic\EpicPlus_Data\StreamingAssets\local",
    r"C:\Program Files\Steam\steamapps\common\Angry Birds Epic\EpicPlus_Data\StreamingAssets\local",
    r"D:\Steam\steamapps\common\Angry Birds Epic\EpicPlus_Data\StreamingAssets\local",
    r"D:\SteamLibrary\steamapps\common\Angry Birds Epic\EpicPlus_Data\StreamingAssets\local",
    r"E:\SteamLibrary\steamapps\common\Angry Birds Epic\EpicPlus_Data\StreamingAssets\local",
]


def hash_arq(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


class App:
    def __init__(self, raiz):
        self.raiz = raiz
        raiz.title("Epic Plus - Seletor de Dificuldade")
        raiz.configure(bg="#0f1218")
        raiz.geometry("720x620")
        raiz.resizable(False, False)

        self.pasta = tk.StringVar(value=self.detectar_pasta())
        self.escolha = tk.StringVar(value="NORMAL")

        tk.Label(raiz, text="EPIC PLUS", bg="#0f1218", fg="#f5b32d",
                 font=("Segoe UI", 22, "bold")).pack(pady=(18, 2))
        tk.Label(raiz, text="escolha a dificuldade e clique em instalar",
                 bg="#0f1218", fg="#8d97a8", font=("Segoe UI", 9)).pack()

        frame = tk.Frame(raiz, bg="#0f1218")
        frame.pack(fill="x", padx=24, pady=16)

        self.botoes = []
        for nome, arquivo, resumo, desc in PERFIS:
            cor = {"FACIL": "#4ade80", "NORMAL": "#f5b32d",
                   "DIFICIL": "#e8622c", "DESAFIO": "#c0392b"}[nome]
            cartao = tk.Frame(frame, bg="#161b24", highlightthickness=1,
                              highlightbackground="#232a37")
            cartao.pack(fill="x", pady=5)

            rb = tk.Radiobutton(cartao, text=nome, variable=self.escolha, value=nome,
                                bg="#161b24", fg=cor, selectcolor="#0f1218",
                                activebackground="#161b24", activeforeground=cor,
                                font=("Segoe UI", 12, "bold"), anchor="w",
                                command=self.atualizar)
            rb.pack(anchor="w", padx=12, pady=(9, 0))
            tk.Label(cartao, text=resumo, bg="#161b24", fg="#dfe6f0",
                     font=("Consolas", 8), anchor="w").pack(anchor="w", padx=38)
            tk.Label(cartao, text=desc, bg="#161b24", fg="#8d97a8",
                     font=("Segoe UI", 8), anchor="w").pack(anchor="w", padx=38, pady=(0, 9))
            self.botoes.append(rb)

        tk.Label(raiz, text="Pasta do jogo (StreamingAssets\\local):",
                 bg="#0f1218", fg="#8d97a8", font=("Segoe UI", 9)).pack(anchor="w", padx=24, pady=(6, 2))

        linha = tk.Frame(raiz, bg="#0f1218")
        linha.pack(fill="x", padx=24)
        tk.Entry(linha, textvariable=self.pasta, bg="#161b24", fg="#dfe6f0",
                 insertbackground="#dfe6f0", relief="flat",
                 font=("Consolas", 8)).pack(side="left", fill="x", expand=True, ipady=6)
        tk.Button(linha, text="...", command=self.escolher_pasta, bg="#232a37", fg="#dfe6f0",
                  relief="flat", width=4).pack(side="left", padx=(6, 0))

        self.status = tk.Label(raiz, text="", bg="#0f1218", fg="#8d97a8",
                               font=("Segoe UI", 9), wraplength=660, justify="left")
        self.status.pack(pady=(10, 0))

        tk.Button(raiz, text="INSTALAR DIFICULDADE", command=self.instalar,
                  bg="#f5b32d", fg="#1a1205", relief="flat",
                  font=("Segoe UI", 12, "bold"), height=2).pack(fill="x", padx=24, pady=12)

        self.log = tk.Text(raiz, height=6, bg="#0a0c11", fg="#9fb0c8", relief="flat",
                           font=("Consolas", 8))
        self.log.pack(fill="both", expand=True, padx=24, pady=(0, 18))
        self.log.insert("end", "pronto.\n")

        self.atualizar()

    def detectar_pasta(self):
        for p in CAMINHOS_COMUNS:
            if os.path.isdir(p):
                return p
        return ""

    def escolher_pasta(self):
        p = filedialog.askdirectory(title="Escolha a pasta StreamingAssets/local do jogo")
        if p:
            self.pasta.set(p)
            self.atualizar()

    def escrever(self, txt):
        self.log.insert("end", txt + "\n")
        self.log.see("end")

    def atualizar(self):
        pasta = self.pasta.get().strip()
        alvo = os.path.join(pasta, NOME_JOGO) if pasta else ""
        if alvo and os.path.isfile(alvo):
            try:
                h = hash_arq(alvo)
            except Exception:
                h = ""
            achado = "arquivo diferente do mod"
            for nome, arq, _, _ in PERFIS:
                origem = os.path.join(AQUI, arq)
                if os.path.isfile(origem):
                    try:
                        if hash_arq(origem) == h:
                            achado = nome
                            break
                    except Exception:
                        pass
            self.status.config(text="Instalado agora: %s" % achado, fg="#4ade80")
        elif pasta:
            self.status.config(text="Pasta existe, mas o arquivo do jogo nao foi encontrado nela.", fg="#e8622c")
        else:
            self.status.config(text="Escolha a pasta do jogo.", fg="#e8622c")

    def instalar(self):
        nome = self.escolha.get()
        origem = None
        for n, arq, _, _ in PERFIS:
            if n == nome:
                origem = os.path.join(AQUI, arq)
        if not origem or not os.path.isfile(origem):
            messagebox.showerror("Arquivo faltando",
                                 "Nao achei %s nesta pasta.\n\nO .py tem que ficar junto dos 4 .bytes." % nome)
            return
        pasta = self.pasta.get().strip()
        if not pasta or not os.path.isdir(pasta):
            messagebox.showerror("Pasta invalida", "Escolha a pasta StreamingAssets/local do jogo.")
            return

        alvo = os.path.join(pasta, NOME_JOGO)
        try:
            if os.path.isfile(alvo):
                marcador = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                backup = os.path.join(pasta, NOME_JOGO + ".backup_" + marcador)
                shutil.copy2(alvo, backup)
                self.escrever("backup: " + os.path.basename(backup))
            shutil.copy2(origem, alvo)
            self.escrever("instalado: " + nome)
            self.atualizar()
            messagebox.showinfo("Pronto",
                                "Dificuldade %s instalada.\n\nFeche e abra o jogo para valer.\n"
                                "Backup guardado na mesma pasta." % nome)
        except PermissionError:
            messagebox.showerror("Arquivo em uso",
                                 "O jogo parece estar aberto (ou falta permissao de administrador).\n"
                                 "Feche o jogo e tente de novo.")
            self.escrever("ERRO: arquivo em uso. Feche o jogo.")
        except Exception as e:
            messagebox.showerror("Erro", str(e))
            self.escrever("ERRO: " + str(e))


if __name__ == "__main__":
    raiz = tk.Tk()
    App(raiz)
    raiz.mainloop()

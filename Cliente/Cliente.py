"""
cliente.py - Envio de arquivo via socket TCP (Atividade Avaliativa 2)

Uso:
    python cliente.py <ip-do-servidor> <arquivo>

O que faz:
    Conecta ao servidor (porta 5000), envia o nome, o tamanho e o hash
    SHA-256 do arquivo, envia o conteúdo e aguarda a resposta do servidor.

Protocolo (ordem em que o cliente envia os dados):
    1) 4 bytes: tamanho do cabeçalho (struct "!I", inteiro sem sinal, big-endian)
    2) Cabeçalho em UTF-8, no formato: nome|tamanho|hash
         - nome:    só o nome do arquivo (sem caminho)
         - tamanho: tamanho do arquivo em bytes
         - hash:    SHA-256 do arquivo em hexadecimal
    3) Conteúdo do arquivo: exatamente <tamanho> bytes, sem marcador de fim

Resposta esperada do servidor (texto UTF-8):
    "OK"   -> hash conferiu e o arquivo foi salvo
    "ERRO" -> hash diferente, arquivo descartado
"""

import sys
import os
import hashlib
import socket
import struct

PORTA = 5000


def calcular_hash(caminho):
    sha256 = hashlib.sha256()
    with open(caminho, "rb") as f:
        while bloco := f.read(4096):
            sha256.update(bloco)
    return sha256.hexdigest()

def main():
    if len(sys.argv) != 3:
        print("Uso: python3 Cliente.py <ip-do-servidor> <arquivo>")
        sys.exit(1)

    ip_servidor = sys.argv[1]
    caminho_arquivo = sys.argv[2]

    if not os.path.isfile(caminho_arquivo):
        print(f"Erro: arquivo '{caminho_arquivo}' não encontrado.")
        sys.exit(1)

    nome = os.path.basename(caminho_arquivo)
    tamanho = os.path.getsize(caminho_arquivo)
    hash_arquivo = calcular_hash(caminho_arquivo) 

    print(f"Servidor: {ip_servidor}")
    print(f"Arquivo: {nome} ({tamanho} bytes)")
    print(f"SHA-256: {hash_arquivo}")

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
            cliente.connect((ip_servidor, PORTA))
            print("Conectado ao servidor!")

            cabecalho = f"{nome}|{tamanho}|{hash_arquivo}".encode("utf-8")
            cliente.sendall(struct.pack("!I", len(cabecalho)))
            cliente.sendall(cabecalho)
            print("Metadados enviados.")

            with open(caminho_arquivo, "rb") as f:
                while bloco := f.read(4096):
                    cliente.sendall(bloco)
            print("Arquivo enviado.")

            resposta = cliente.recv(1024).decode("utf-8")
            if resposta == "OK":
                print("Servidor confirmou: hash conferiu e o arquivo foi salvo.")
            elif resposta == "ERRO":
                print("Servidor informou erro: o hash não confere, arquivo descartado.")
            else: 
                print("O servidor fechou a conexão sem responder.")


    except ConnectionRefusedError:
        print("Erro: o servidor recusou a conexão.")
        sys.exit(1)
    except socket.gaierror:
        print(f"Erro: não foi possível encontrar o servidor '{ip_servidor}'")
        sys.exit(1)


if __name__ == "__main__":
    main()
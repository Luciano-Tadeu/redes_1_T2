"""
servidor.py - Recebimento de arquivo via socket TCP (Atividade Avaliativa 2)

Uso:
    python3 Servidor.py

O que faz:
    Espera conexões na porta 5000, recebe o arquivo enviado pelo cliente,
    calcula o hash SHA-256 do conteúdo recebido, compara com o hash enviado
    pelo cliente e só então salva o arquivo no diretório do servidor.
    Atende uma conexão por vez (sem threads).

Protocolo (ordem em que o servidor recebe os dados):
    1) 4 bytes: tamanho do cabeçalho (struct "!I", inteiro sem sinal, big-endian)
    2) Cabeçalho em UTF-8, no formato: nome|tamanho|hash
    3) Conteúdo do arquivo: exatamente <tamanho> bytes

Resposta enviada ao cliente (texto UTF-8):
    "OK"   -> hash conferiu e o arquivo foi salvo
    "ERRO" -> hash diferente, arquivo descartado
"""

import os
import hashlib
import socket
import struct

HOST = "0.0.0.0"   # aceita conexões de qualquer interface de rede
PORTA = 5000
TAM_BLOCO = 4096
DIRETORIO = os.path.dirname(os.path.abspath(__file__))


def receber_exato(conexao, n):
    """recv(n) pode devolver menos de n bytes: repete até completar."""
    dados = b""
    while len(dados) < n:
        pedaco = conexao.recv(min(TAM_BLOCO, n - len(dados)))
        if not pedaco:
            raise ConnectionError("Conexão encerrada antes do fim da transferência.")
        dados += pedaco
    return dados


def tratar_cliente(conexao, endereco):
    print(f"\nConexão recebida de {endereco[0]}:{endereco[1]}")

    # 1) 4 bytes com o tamanho do cabeçalho
    tam_cabecalho = struct.unpack("!I", receber_exato(conexao, 4))[0]

    # 2) Cabeçalho "nome|tamanho|hash"
    cabecalho = receber_exato(conexao, tam_cabecalho).decode("utf-8")
    nome, tamanho, hash_cliente = cabecalho.rsplit("|", 2)
    nome = os.path.basename(nome)  # impede caminhos como ../../arquivo
    tamanho = int(tamanho)

    print(f"Arquivo: {nome} ({tamanho} bytes)")
    print(f"Hash recebido do cliente:   {hash_cliente}")

    # 3) Conteúdo do arquivo, calculando o hash enquanto recebe
    sha256 = hashlib.sha256()
    partes = []
    restante = tamanho
    while restante > 0:
        bloco = conexao.recv(min(TAM_BLOCO, restante))
        if not bloco:
            raise ConnectionError("Conexão encerrada antes do fim do arquivo.")
        sha256.update(bloco)
        partes.append(bloco)
        restante -= len(bloco)

    hash_calculado = sha256.hexdigest()
    print(f"Hash calculado no servidor: {hash_calculado}")

    # Compara os hashes e só então salva
    if hash_calculado == hash_cliente:
        destino = os.path.join(DIRETORIO, nome)
        with open(destino, "wb") as f:
            for parte in partes:
                f.write(parte)
        print(f"Hashes iguais. Arquivo salvo em: {destino}")
        conexao.sendall("OK".encode("utf-8"))
    else:
        print("Hashes diferentes! Arquivo descartado.")
        conexao.sendall("ERRO".encode("utf-8"))


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((HOST, PORTA))
        servidor.listen(1)
        print(f"Servidor aguardando conexões na porta {PORTA}... (Ctrl+C para encerrar)")

        try:
            while True:
                conexao, endereco = servidor.accept()  # uma conexão por vez
                with conexao:
                    try:
                        tratar_cliente(conexao, endereco)
                    except Exception as e:
                        print(f"Erro na transferência: {e}")
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()

"""
Dicas para o servidor:
    - Ler os 4 primeiros bytes, depois o cabeçalho, depois o arquivo.
    - recv(n) pode devolver menos de n bytes: repetir até completar a quantidade.
    - Calcular o SHA-256 do que foi recebido e comparar com o hash do cabeçalho.
"""
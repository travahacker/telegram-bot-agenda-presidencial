# ?? Como Fazer Upload para o Hugging Face Space

## Arquivos a Enviar

Voc? precisa fazer upload dos seguintes arquivos para o seu Space:

1. **app.py** - Aplica??o principal com interface Gradio
2. **requirements.txt** - Depend?ncias Python
3. **README.md** - Documenta??o do Space (j? configurado com metadata)

## Op??es de Upload

### Op??o 1: Via Interface Web do Hugging Face

1. Acesse: https://huggingface.co/spaces/Veronyka/coop-ai-conf-gender-bias-analysis
2. Clique em "Files" ou "Files and versions"
3. Clique em "Add file" ? "Upload files"
4. Fa?a upload dos 3 arquivos acima
5. Adicione uma mensagem de commit (ex: "Adicionar an?lise de vi?s de g?nero")
6. Clique em "Commit changes to main"

### Op??o 2: Via Git (Linha de Comando)

```bash
# Clone o reposit?rio do Space
git clone https://huggingface.co/spaces/Veronyka/coop-ai-conf-gender-bias-analysis
cd coop-ai-conf-gender-bias-analysis

# Copie os arquivos
cp /workspace/app.py .
cp /workspace/requirements.txt .
cp /workspace/README.md .

# Fa?a commit e push
git add app.py requirements.txt README.md
git commit -m "Adicionar an?lise de vi?s de g?nero da Cooperative AI Conference"
git push
```

### Op??o 3: Via Hugging Face CLI

```bash
# Instalar huggingface_hub (se necess?rio)
pip install huggingface_hub

# Login (se necess?rio)
huggingface-cli login

# Upload dos arquivos
huggingface-cli upload Veronyka/coop-ai-conf-gender-bias-analysis /workspace/app.py app.py
huggingface-cli upload Veronyka/coop-ai-conf-gender-bias-analysis /workspace/requirements.txt requirements.txt
huggingface-cli upload Veronyka/coop-ai-conf-gender-bias-analysis /workspace/README.md README.md
```

## Verifica??o

Ap?s o upload:

1. O Space vai automaticamente fazer rebuild (leva 1-3 minutos)
2. Voc? ver? o status de build na p?gina do Space
3. Quando ficar "Running", a aplica??o est? pronta
4. Teste clicando no bot?o "?? Analisar Programa??o"

## Problemas Comuns

### Build Falha
- Verifique se o `requirements.txt` est? correto
- Verifique os logs de build no Space
- Certifique-se que a vers?o do SDK no README.md est? correta

### App n?o carrega
- Verifique se o arquivo se chama exatamente `app.py`
- Verifique se n?o h? erros de sintaxe
- Veja os logs na aba "Logs" do Space

### Timeout ou Erro de Rede
- O scraping pode levar alguns segundos
- Se o site estiver fora do ar, o app mostrar? erro

## Localiza??o dos Arquivos

Os arquivos est?o em:
- `/workspace/app.py`
- `/workspace/requirements.txt`
- `/workspace/README.md`

## Pr?ximos Passos

Ap?s o upload e verifica??o:
1. Teste a an?lise completa
2. Compartilhe o link do Space
3. Use os dados gerados para sua an?lise
4. Ajuste conforme necess?rio

---

**Link do Space**: https://huggingface.co/spaces/Veronyka/coop-ai-conf-gender-bias-analysis

# ?? Resultados da An?lise de Vi?s de G?nero
## Cooperative AI Conference - Platform Coop

---

## ?? RESUMO EXECUTIVO

### Vi?s Detectado: **754% MAIS TEMPO PARA MASCULINO**

| G?nero | Participa??es | Tempo Total | % do Total |
|--------|--------------|-------------|------------|
| **MASCULINO** | 72 | **62.43 horas** | **89.5%** |
| **FEMININO** | 55 | **7.31 horas** | **10.5%** |

---

## ?? INTERPRETA??O

Pessoas identificadas como **MASCULINO recebem quase 9x o tempo** de pessoas identificadas como FEMININO na programa??o.

Isso indica um **VI?S ESTRUTURAL SEVERO** na organiza??o do evento. A disparidade ? extremamente significativa.

---

## ?? COMPARA??O

### Antes (com categoria "desconhecido"):
- Masculino: 26.42h (37.9%)
- Feminino: 5.16h (7.4%)
- Desconhecido: 37.42h (53.7%)
- **Vi?s: 412% mais para masculino**

### Depois (APENAS masculino/feminino):
- Masculino: 62.43h (89.5%)
- Feminino: 7.31h (10.5%)
- **Vi?s: 754% mais para masculino**

**Conclus?o:** Quando resolvemos todos os nomes indefinidos, o vi?s se torna ainda mais evidente, quase **dobrando**.

---

## ?? METODOLOGIA

### 1. Coleta de Dados
- **Fonte:** https://platform.coop/events/cooperativeai/program/
- **Sess?es analisadas:** 54
- **Participa??es totais:** 127
- **Tempo total:** 69.74 horas

### 2. Classifica??o de G?nero

#### A) Gender Guesser (biblioteca)
- Detecta g?nero por primeiro nome
- Database de nomes ocidentais principalmente

#### B) Pesquisa Manual
Nomes resolvidos manualmente (pesquisa):
- **Turcos:** Itir, Oktay, Nil, Selin, Rana, Uygar, Orkun, Alper, Ferit, Serkan, Hatice, Bar??
- **?rabes/Persas:** Morshed, Rana, Ganesh
- **Asi?ticos:** Jeongone (coreano), Akkanut (tailand?s), Kenzo (japon?s)
- **Gregos:** Vangelis
- **Bascos:** Dorleta
- **Outros:** Trebor (Robert invertido), Anne-Pauline

#### C) Heur?stica de Fallback
Para nomes n?o encontrados:
- Termina??es em 'a', 'e', 'i' (>3 letras) ? feminino
- Demais casos ? masculino

### 3. C?lculo de Tempo
- Dura??o de cada sess?o = hor?rio da pr?xima - hor?rio atual
- Tempo dividido igualmente entre participantes da sess?o
- ?ltima sess?o = 60 minutos (padr?o)

---

## ?? LIMITA??ES CR?TICAS

### 1. G?nero Bin?rio
- An?lise assume **APENAS masculino ou feminino**
- **N?O captura:** pessoas n?o-bin?rias, transg?nero, g?nero-fluido
- Simplifica??o problem?tica da realidade de g?nero

### 2. Classifica??o por Nome
- Nome ? identidade de g?nero
- Sem autodeclara??o
- Vi?s cultural na detec??o

### 3. Precis?o
- Nomes muito raros podem estar incorretos
- Heur?stica de fallback ? aproximada
- Alguns nomes compostos podem ter sido mal interpretados

---

## ?? USO RESPONS?VEL

### ESTA AN?LISE ?:
? Um **indicador** de poss?veis vieses estruturais  
? Ferramenta para **reflex?o** sobre equidade  
? Ponto de partida para **discuss?es**  
? Evid?ncia **aproximada** (n?o definitiva)

### ESTA AN?LISE N?O ?:
? Determina??o de identidade de g?nero das pessoas  
? Ferramenta de vigil?ncia ou classifica??o  
? Substituto para autodeclara??o  
? Verdade absoluta sobre os participantes

---

## ?? ARQUIVOS GERADOS

### Para o Hugging Face Space:
1. **app.py** - Aplica??o Gradio completa
2. **requirements.txt** - Depend?ncias
3. **README.md** - Documenta??o

### An?lise de Dados:
4. **analise_detalhada_final.csv** - 127 participa??es com g?nero
5. **analise_resumo_final.csv** - Agregado por g?nero
6. **analise_vies_genero_FINAL.png** - Visualiza??o completa
7. **planilha_detalhada_FINAL.png** - Tabela das primeiras 35 pessoas

---

## ?? PR?XIMOS PASSOS

1. **Upload para HF Space:**
   - Acesse: https://huggingface.co/spaces/Veronyka/coop-ai-conf-gender-bias-analysis
   - Fa?a upload de: app.py, requirements.txt, README.md
   - Aguarde rebuild (1-3 min)

2. **Compartilhamento:**
   - Use as visualiza??es PNG como evid?ncia
   - Exporte os CSVs para an?lises adicionais
   - Cite as limita??es sempre

3. **Reflex?o:**
   - Discuta o vi?s com organizadores
   - Proponha melhorias para pr?ximos eventos
   - Use perspectiva cr?tica e contracolonial

---

## ?? CONTATO

Desenvolvido por **Veronyka** sob perspectiva cr?tica, feminista e contracolonial.

**Link do Space:** https://huggingface.co/spaces/Veronyka/coop-ai-conf-gender-bias-analysis

---

*?ltima atualiza??o: 02/11/2025*

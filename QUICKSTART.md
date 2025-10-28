# ⚡ Quick Start Guide

## Primeiros Passos Rápidos

### 1. Instalar Dependências (1 minuto)

```bash
pip install -r requirements.txt
```

**Se der erro no Linux:**
```bash
sudo apt-get install python3-tk scrot
pip install -r requirements.txt
```

---

### 2. Preparar Templates de Pokémon (5 minutos)

Você precisa capturar sprites dos pokémons do jogo:

**Pokémons necessários:**
- magikarp.png
- poliwag.png
- staryu.png
- goldeen.png
- remoraid.png
- horsea.png
- pokemon_morto.png

**Como capturar:**

1. Abra o jogo Pokemon OT
2. Encontre cada pokémon na tela
3. Tire um print da tela
4. Use uma ferramenta de edição de imagem para recortar **apenas** o sprite do pokémon
5. Salve na pasta `templates/` com o nome exato listado acima
6. Formato: PNG, tamanho recomendado 50x50 a 100x100 pixels

**Dica:** Use ferramentas como:
- Windows: Paint, Snipping Tool, Snip & Sketch
- Linux: GIMP, Krita, Shutter
- Online: Photopea.com

---

### 3. Executar o Bot (10 segundos)

```bash
python bot.py
```

Uma janela Tkinter vai abrir com a interface do bot.

---

### 4. Testar Modo Pesca Primeiro (Mais Simples)

1. Clique em **"🎣 Iniciar Pesca"**
2. O bot vai pressionar Shift+Z, aguardar, e pressionar novamente
3. Observe os logs para ver se está funcionando
4. Se funcionar, você verá mensagens verdes de sucesso

**Se não funcionar:**
- Verifique se Shift+Z é o atalho correto no jogo
- Ajuste as hotkeys no código se necessário (linha ~30 do bot.py)

---

### 5. Testar Modo Ataque

1. Certifique-se de ter os templates na pasta `templates/`
2. Clique em **"⚔️ Iniciar Ataque"**
3. Observe os logs:
   - Se aparecer "Template carregado" em verde = templates foram encontrados
   - Se aparecer "Pokemon detectado" em amarelo = detecção está funcionando
   - Se não detectar nada = ajustar limiar de confiança

**Ajustes comuns necessários:**

Edite `bot.py` linha ~25:
```python
LIMIAR_CONFIANCA = 0.65  # Tente 0.50 se não detectar
```

Valores recomendados:
- 0.50 - 0.60: Mais detecções (pode ter falsos positivos)
- 0.65 - 0.70: Balanceado (padrão)
- 0.75 - 0.85: Mais preciso (pode não detectar alguns)

---

### 6. Controles do Bot

| Botão | Ação |
|-------|------|
| ⚔️ Iniciar Ataque | Começa modo de farming automático |
| 🎣 Iniciar Pesca | Começa ciclo de pesca automática |
| ⏸️ Pausar | Pausa temporariamente (não perde sessão) |
| 🛑 Parar | Finaliza bot e mostra estatísticas |
| 📊 Stats | Mostra janela com estatísticas detalhadas |

---

### 7. Verificar Logs

**Na Interface:**
- Logs aparecem em tempo real na caixa de texto inferior
- Cores indicam tipo de ação (verde=sucesso, vermelho=erro, etc)

**Em Arquivo:**
- Todo log é salvo em `bot_log_YYYYMMDD_HHMMSS.txt`
- Abra com qualquer editor de texto

---

## ⚙️ Configurações Essenciais

Todas no início de `bot.py` (~linhas 20-35):

```python
# Se seu jogo tem resolução diferente
RESOLUCAO = (1366, 768)
AREA_JOGO = (0, 0, 1366, 768)

# Se detecção não funciona bem
LIMIAR_CONFIANCA = 0.65  # Diminua para 0.50 se não detectar

# Se skills são muito rápidas/lentas
COOLDOWN_SKILL = 0.5  # Aumente para 1.0 se muito rápido

# Se hotkey de skill é diferente
HOTKEY_SKILL_PADRAO = '1'  # Troque para '2', '3', etc

# Se hotkey de pesca é diferente
HOTKEY_PESCA = ['shift', 'z']  # Troque se usar outro atalho
```

---

## 🐛 Problemas Comuns

### Bot não detecta pokémons

**Solução 1:** Diminuir limiar de confiança
```python
LIMIAR_CONFIANCA = 0.50  # Era 0.65
```

**Solução 2:** Capturar templates melhores
- Tire screenshots mais claros
- Recorte apenas o sprite, sem fundo
- Teste com diferentes pokémons

**Solução 3:** Verificar se templates estão na pasta correta
```bash
ls templates/
# Deve mostrar: magikarp.png, poliwag.png, etc
```

---

### Bot clica no lugar errado

**Causa:** Resolução do jogo diferente de 1366x768

**Solução:** Ajustar `AREA_JOGO` no bot.py
```python
# Exemplo para jogo em 1920x1080
RESOLUCAO = (1920, 1080)
AREA_JOGO = (0, 0, 1920, 1080)
```

---

### PyAutoGUI não funciona (Linux)

**Solução:**
```bash
sudo apt-get install scrot xdotool
```

---

### Erro: "No module named 'cv2'"

**Solução:**
```bash
pip install opencv-python
```

---

### Erro: "No module named 'tkinter'"

**Solução (Linux):**
```bash
sudo apt-get install python3-tk
```

---

## 📊 Entendendo as Estatísticas

**Pokémons derrotados:** Total de pokémons que você matou

**Loots coletados:** Quantas vezes detectou e clicou em corpo morto

**Pescas realizadas:** Ciclos completos de pesca (Shift+Z x2)

**Skills usadas:** Quantas vezes cada tecla de skill foi pressionada

---

## 🎯 Próximos Passos

1. ✅ Testar bot em área segura primeiro
2. ✅ Ajustar timings conforme necessário
3. ✅ Calibrar limiar de confiança
4. ✅ Monitorar logs para identificar problemas
5. ✅ Fazer backup dos templates que funcionam bem

---

## 💡 Dicas Profissionais

**Para melhor detecção:**
- Capture templates em área bem iluminada do jogo
- Evite incluir sombras ou efeitos visuais
- Teste com um pokémon primeiro antes de adicionar todos
- Mantenha resolução do jogo consistente

**Para melhor performance:**
- Feche programas desnecessários
- Use modo janela (não fullscreen) para facilitar testes
- Monitore primeiro, ajuste depois

**Para segurança:**
- SEMPRE supervisione o bot rodando
- Não deixe rodando sem supervisão por longos períodos
- Use delays realistas para não ser óbvio

---

## 📞 Precisa de Ajuda?

1. Verifique a seção de **Resolução de Problemas** no README.md
2. Revise os logs em `bot_log_*.txt` para entender o erro
3. Abra uma issue no GitHub com:
   - Descrição do problema
   - Logs relevantes
   - Sua configuração (OS, Python version, etc)

---

**Bom farming! 🎮**

# 🤖 Pokemon OT Bot

Bot de automação para servidor Pokemon OT pessoal com mapa customizado (estilo PXG). Suporta farming automático e pesca com detecção inteligente via template matching.

## ⚠️ Aviso Legal

Este bot foi desenvolvido para uso pessoal em servidor privado que **permite automação**. Use por sua própria conta e risco. O autor não se responsabiliza por bans ou problemas decorrentes do uso inadequado.

---

## 🚀 Funcionalidades

### ⚔️ Modo Ataque
- Detecção automática de 6 pokémons alvo via OpenCV
- Sistema de template matching com limiar de confiança configurável
- Clique automático no pokémon mais próximo
- Uso automático de skills (hotkey configurável)
- Detecção e coleta automática de loot após morte
- Estatísticas em tempo real de derrotas e loots

**Pokémons Suportados:**
- Magikarp
- Poliwag
- Staryu
- Goldeen
- Remoraid
- Horsea

### 🎣 Modo Pesca
- Automação completa do ciclo de pesca
- Hotkey: `Shift+Z` (início) → aguarda → `Shift+Z` (coleta)
- Tempo de espera aleatório (3-8s) para simular comportamento humano
- Contador de pescas realizadas

### 📊 Sistema de Estatísticas
- Pokémons derrotados
- Loots coletados
- Pescas realizadas
- Skills usadas (por tecla)
- Tempo total de sessão

### 📋 Sistema de Logs
- Logs coloridos em tempo real na interface
- Exportação automática para arquivo `.txt` com timestamp
- Cores por tipo de ação:
  - 🟢 Verde: Sucesso
  - 🔴 Vermelho: Erro
  - 🟡 Amarelo: Ataques
  - 🟣 Magenta: Pesca
  - 🔵 Cyan: Coleta de loot
  - ⚪ Branco: Info

### 🎮 Interface Gráfica
- Interface Tkinter moderna e responsiva
- Controles: Iniciar Ataque, Iniciar Pesca, Pausar, Parar
- Visualização de status em tempo real
- Estatísticas rápidas no topo da janela
- Área de logs com scroll automático

---

## 📦 Instalação

### 1. Pré-requisitos

**Python 3.8+** instalado no sistema.

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip python3-tk
sudo apt-get install scrot  # Para PyAutoGUI funcionar no Linux
```

**Windows:**
- Baixar Python de [python.org](https://www.python.org/downloads/)
- Marcar "Add Python to PATH" durante instalação

### 2. Clonar Repositório

```bash
git clone https://github.com/seu-usuario/pokemon-bot.git
cd pokemon-bot
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

**Dependências instaladas:**
- `pyautogui` - Automação de mouse e teclado
- `Pillow` - Processamento de imagens
- `opencv-python` - Template matching e visão computacional
- `numpy` - Operações numéricas

### 4. Configurar Templates

Você precisa fornecer imagens dos pokémons para detecção:

1. Entre no jogo e tire screenshots dos pokémons alvo
2. Recorte apenas o sprite do pokémon (remova fundo)
3. Salve na pasta `templates/` com os nomes exatos:
   - `magikarp.png`
   - `poliwag.png`
   - `staryu.png`
   - `goldeen.png`
   - `remoraid.png`
   - `horsea.png`
   - `pokemon_morto.png` (sprite de pokémon morto)

**Dicas para templates:**
- Tamanho recomendado: 50x50 a 100x100 pixels
- Formato: PNG (preferencialmente com transparência)
- Tire em área bem iluminada do jogo
- Evite incluir sombras ou elementos do cenário

---

## 🎮 Como Usar

### Iniciar o Bot

```bash
python bot.py
```

### Interface

1. **Iniciar Ataque (⚔️)**
   - Clique no botão "Iniciar Ataque"
   - Bot começará a procurar pokémons na tela
   - Clicará automaticamente e usará skill
   - Coletará loot após morte

2. **Iniciar Pesca (🎣)**
   - Clique no botão "Iniciar Pesca"
   - Bot pressionará Shift+Z para iniciar
   - Aguardará tempo aleatório (3-8s)
   - Pressionará Shift+Z novamente para coletar

3. **Pausar (⏸️)**
   - Pausa temporariamente sem perder sessão
   - Clique novamente para retomar

4. **Parar (🛑)**
   - Finaliza o bot completamente
   - Exibe estatísticas finais
   - Salva logs em arquivo

5. **Stats (📊)**
   - Exibe janela com estatísticas detalhadas
   - Pode ser visualizado a qualquer momento

### Logs

Todos os logs são salvos automaticamente em:
```
bot_log_YYYYMMDD_HHMMSS.txt
```

Exemplo: `bot_log_20241028_143052.txt`

---

## ⚙️ Configurações

Todas as configurações podem ser ajustadas no início do arquivo `bot.py`:

```python
# Resolução e área de jogo
RESOLUCAO = (1366, 768)
AREA_JOGO = (0, 0, 1366, 768)

# Template matching
LIMIAR_CONFIANCA = 0.65  # 0.0 a 1.0 (65% confiança)

# Timings
COOLDOWN_SKILL = 0.5  # Segundos entre skills
TEMPO_ESPERA_MORTE = 2.0  # Aguardar pokémon morrer
TEMPO_ESPERA_PESCA_MIN = 3.0  # Mínimo para pesca
TEMPO_ESPERA_PESCA_MAX = 8.0  # Máximo para pesca

# Hotkeys
HOTKEY_SKILL_PADRAO = '1'  # Tecla para skill padrão
```

### Ajustar Limiar de Confiança

Se o bot **não detecta pokémons**:
- Diminua `LIMIAR_CONFIANCA` para `0.55` ou `0.50`

Se o bot **detecta coisas erradas**:
- Aumente `LIMIAR_CONFIANCA` para `0.70` ou `0.75`

---

## 🐛 Resolução de Problemas

### Bot não detecta pokémons

**Problema:** Template matching não encontra nada

**Soluções:**
1. Verificar se templates estão na pasta `templates/`
2. Verificar se nomes dos arquivos estão corretos (sem espaços, minúsculas)
3. Diminuir `LIMIAR_CONFIANCA` no código
4. Tirar novos screenshots dos pokémons em melhor qualidade
5. Verificar se resolução do jogo está em 1366x768

### PyAutoGUI não funciona no Linux

**Problema:** `pyautogui.click()` não clica

**Solução:**
```bash
sudo apt-get install scrot xdotool
```

### Bot muito rápido ou muito lento

**Solução:** Ajustar os timings no código:
- `COOLDOWN_SKILL` - Tempo entre skills
- `TEMPO_ESPERA_MORTE` - Tempo para pokémon morrer
- `DELAY_ENTRE_ACOES` - Delay geral entre ações

### Erro "ModuleNotFoundError"

**Solução:** Reinstalar dependências:
```bash
pip install --upgrade -r requirements.txt
```

### Tkinter não encontrado (Linux)

**Solução:**
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch
sudo pacman -S tk
```

---

## 🛠️ Estrutura do Projeto

```
pokemon-bot/
├── bot.py                    # Código principal do bot
├── requirements.txt          # Dependências Python
├── README.md                 # Este arquivo
├── templates/                # Templates para detecção
│   ├── README.md
│   ├── magikarp.png
│   ├── poliwag.png
│   ├── staryu.png
│   ├── goldeen.png
│   ├── remoraid.png
│   ├── horsea.png
│   └── pokemon_morto.png
└── bot_log_*.txt            # Arquivos de log (gerados automaticamente)
```

---

## 🔮 Funcionalidades Futuras

Planejado para próximas versões:

- [ ] **Machine Learning para Cooldowns** - Sistema que aprende cooldown de cada pokémon
- [ ] **Sistema de Poções** - Detectar HP baixo e usar poção automaticamente
- [ ] **Sistema de Captura** - Tentar capturar pokémons específicos
- [ ] **Pathfinding** - Movimentação automática entre locais de farm
- [ ] **Interface de Configuração** - Ajustar todas as configs via GUI
- [ ] **Multi-target** - Detectar múltiplos pokémons simultaneamente
- [ ] **Profiles** - Salvar configurações diferentes para cada local

---

## 📝 Código de Conduta

Este bot foi criado para:
- ✅ Uso pessoal em servidor privado
- ✅ Aprendizado de automação e visão computacional
- ✅ Reduzir tarefas repetitivas

**Não use para:**
- ❌ Servidores que proíbem bots
- ❌ Ganhar vantagem injusta sobre outros jogadores
- ❌ Violação de termos de serviço

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto é de código aberto para fins educacionais. Use com responsabilidade.

---

## 📧 Contato

Para dúvidas ou sugestões, abra uma issue no GitHub.

---

## 🙏 Agradecimentos

- **OpenCV** - Template matching robusto
- **PyAutoGUI** - Automação multiplataforma
- **Tkinter** - Interface gráfica nativa

---

**Desenvolvido com ❤️ para automação inteligente de Pokemon OT**

🎮 Bom farming! 🎮

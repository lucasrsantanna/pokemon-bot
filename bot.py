#!/usr/bin/env python3
"""
Pokemon OT Bot - Automated farming and fishing bot
Supports attack mode and fishing mode with template matching
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import pyautogui
import cv2
import numpy as np
from PIL import Image, ImageGrab
import time
import threading
import os
from datetime import datetime
from pathlib import Path
import random

# =============================================================================
# CONFIGURAÇÕES GLOBAIS
# =============================================================================

# Resolução e área de jogo
RESOLUCAO = (1366, 768)
AREA_JOGO = (0, 0, 1366, 768)  # (x1, y1, x2, y2)

# Template matching
LIMIAR_CONFIANCA = 0.65
POKEMON_ALVO = ['magikarp', 'poliwag', 'staryu', 'goldeen', 'remoraid', 'horsea']

# Timings
COOLDOWN_SKILL = 0.5
TEMPO_ESPERA_MORTE = 2.0
TEMPO_ESPERA_PESCA_MIN = 3.0
TEMPO_ESPERA_PESCA_MAX = 8.0
DELAY_ENTRE_ACOES = 0.1

# Hotkeys
HOTKEY_SKILL_PADRAO = '1'
HOTKEY_PESCA = ['shift', 'z']

# Cores para logs
CORES_LOG = {
    'sucesso': '#00FF00',
    'erro': '#FF0000',
    'ataque': '#FFFF00',
    'pesca': '#FF00FF',
    'loot': '#00FFFF',
    'info': '#FFFFFF'
}


# =============================================================================
# CLASSE PRINCIPAL DO BOT
# =============================================================================

class PokemonBot:
    """Classe principal do bot com modos de ataque e pesca"""

    def __init__(self):
        # Estado do bot
        self.rodando = False
        self.pausado = False
        self.modo_atual = None  # 'ataque' ou 'pesca'
        self.thread_bot = None

        # Estatísticas
        self.stats = {
            'pokemons_derrotados': 0,
            'loots_coletados': 0,
            'pescas_realizadas': 0,
            'skills_usadas': {},
            'tempo_inicio': None
        }

        # Templates carregados
        self.templates = {}
        self.templates_path = Path('templates')

        # Sistema de logs
        self.log_file = None
        self.log_callback = None  # Callback para atualizar UI

        # Carregar templates
        self.carregar_templates()

    def carregar_templates(self):
        """Carrega todos os templates de imagem necessários"""
        if not self.templates_path.exists():
            self.log_mensagem(f"❌ Pasta 'templates' não encontrada!", 'erro')
            return False

        templates_necessarios = POKEMON_ALVO + ['pokemon_morto']

        for nome in templates_necessarios:
            caminho = self.templates_path / f"{nome}.png"
            if caminho.exists():
                template = cv2.imread(str(caminho), cv2.IMREAD_COLOR)
                if template is not None:
                    self.templates[nome] = template
                    self.log_mensagem(f"✓ Template carregado: {nome}.png", 'sucesso')
                else:
                    self.log_mensagem(f"⚠ Erro ao carregar: {nome}.png", 'erro')
            else:
                self.log_mensagem(f"⚠ Template não encontrado: {nome}.png", 'erro')

        return len(self.templates) > 0

    def iniciar_log_arquivo(self):
        """Cria arquivo de log com timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = open(f"bot_log_{timestamp}.txt", 'w', encoding='utf-8')
        self.log_mensagem("="*60, 'info')
        self.log_mensagem("🤖 Pokemon OT Bot - Sessão Iniciada", 'info')
        self.log_mensagem(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 'info')
        self.log_mensagem("="*60, 'info')

    def log_mensagem(self, mensagem, tipo='info'):
        """Registra mensagem no arquivo e chama callback da UI"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        msg_completa = f"[{timestamp}] {mensagem}"

        # Escrever no arquivo
        if self.log_file:
            self.log_file.write(msg_completa + '\n')
            self.log_file.flush()

        # Chamar callback da UI
        if self.log_callback:
            self.log_callback(msg_completa, tipo)

    def capturar_tela(self, area=None):
        """Captura screenshot da área especificada"""
        try:
            if area is None:
                area = AREA_JOGO

            screenshot = ImageGrab.grab(bbox=area)
            return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        except Exception as e:
            self.log_mensagem(f"❌ Erro ao capturar tela: {str(e)}", 'erro')
            return None

    def detectar_template(self, tela, template_nome, limiar=None):
        """
        Detecta template na tela usando template matching
        Retorna: (x, y, confianca) ou None se não encontrado
        """
        if template_nome not in self.templates:
            return None

        if limiar is None:
            limiar = LIMIAR_CONFIANCA

        template = self.templates[template_nome]
        resultado = cv2.matchTemplate(tela, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(resultado)

        if max_val >= limiar:
            # Calcular centro do template
            h, w = template.shape[:2]
            x = max_loc[0] + w // 2
            y = max_loc[1] + h // 2
            return (x, y, max_val)

        return None

    def encontrar_pokemon_mais_proximo(self, tela):
        """
        Procura por qualquer pokemon alvo na tela
        Retorna: (nome, x, y, confianca) ou None
        """
        melhor_match = None
        melhor_confianca = 0

        for pokemon in POKEMON_ALVO:
            resultado = self.detectar_template(tela, pokemon)
            if resultado and resultado[2] > melhor_confianca:
                melhor_confianca = resultado[2]
                melhor_match = (pokemon, resultado[0], resultado[1], resultado[2])

        return melhor_match

    def clicar_posicao(self, x, y):
        """Clica em uma posição específica da tela"""
        try:
            pyautogui.click(x, y)
            time.sleep(DELAY_ENTRE_ACOES)
            return True
        except Exception as e:
            self.log_mensagem(f"❌ Erro ao clicar: {str(e)}", 'erro')
            return False

    def usar_skill(self, tecla=None):
        """Usa uma skill pelo hotkey"""
        if tecla is None:
            tecla = HOTKEY_SKILL_PADRAO

        try:
            pyautogui.press(tecla)

            # Atualizar estatísticas
            if tecla not in self.stats['skills_usadas']:
                self.stats['skills_usadas'][tecla] = 0
            self.stats['skills_usadas'][tecla] += 1

            time.sleep(COOLDOWN_SKILL)
            return True
        except Exception as e:
            self.log_mensagem(f"❌ Erro ao usar skill: {str(e)}", 'erro')
            return False

    def pressionar_hotkey_pesca(self):
        """Pressiona Shift+Z para pesca"""
        try:
            pyautogui.hotkey('shift', 'z')
            time.sleep(DELAY_ENTRE_ACOES)
            return True
        except Exception as e:
            self.log_mensagem(f"❌ Erro ao pressionar hotkey: {str(e)}", 'erro')
            return False

    # =========================================================================
    # MODO ATAQUE
    # =========================================================================

    def modo_ataque(self):
        """Loop principal do modo de ataque"""
        self.log_mensagem("⚔️ MODO ATAQUE INICIADO", 'ataque')

        while self.rodando and self.modo_atual == 'ataque':
            # Verificar pausa
            while self.pausado and self.rodando:
                time.sleep(0.1)

            if not self.rodando:
                break

            try:
                # 1. Capturar tela
                tela = self.capturar_tela()
                if tela is None:
                    time.sleep(0.5)
                    continue

                # 2. Procurar pokemon
                pokemon_encontrado = self.encontrar_pokemon_mais_proximo(tela)

                if pokemon_encontrado:
                    nome, x, y, conf = pokemon_encontrado
                    self.log_mensagem(
                        f"→ Pokemon detectado: {nome.upper()} "
                        f"em ({x}, {y}) - Confiança: {conf:.2f}",
                        'ataque'
                    )

                    # 3. Clicar no pokemon
                    if self.clicar_posicao(x, y):
                        self.log_mensagem(f"✓ Clicou em {nome.upper()}", 'sucesso')

                        # 4. Usar skill
                        if self.usar_skill():
                            self.log_mensagem(f"→ Skill usada em {nome.upper()}", 'ataque')

                            # 5. Aguardar morte
                            time.sleep(TEMPO_ESPERA_MORTE)

                            # 6. Tentar coletar loot
                            if self.coletar_loot():
                                self.stats['pokemons_derrotados'] += 1
                                self.log_mensagem(
                                    f"✓ {nome.upper()} derrotado! "
                                    f"Total: {self.stats['pokemons_derrotados']}",
                                    'sucesso'
                                )
                else:
                    # Nenhum pokemon encontrado
                    time.sleep(0.5)

            except Exception as e:
                self.log_mensagem(f"❌ Erro no modo ataque: {str(e)}", 'erro')
                time.sleep(1)

        self.log_mensagem("⚔️ MODO ATAQUE FINALIZADO", 'ataque')

    def coletar_loot(self):
        """Detecta corpo morto e coleta loot"""
        try:
            # Aguardar um pouco para corpo aparecer
            time.sleep(0.5)

            # Capturar tela novamente
            tela = self.capturar_tela()
            if tela is None:
                return False

            # Detectar corpo morto
            corpo = self.detectar_template(tela, 'pokemon_morto')

            if corpo:
                x, y, conf = corpo
                self.log_mensagem(
                    f"→ Corpo detectado em ({x}, {y}) - Coletando loot...",
                    'loot'
                )

                if self.clicar_posicao(x, y):
                    self.stats['loots_coletados'] += 1
                    self.log_mensagem(
                        f"✓ Loot coletado! Total: {self.stats['loots_coletados']}",
                        'loot'
                    )
                    return True
            else:
                self.log_mensagem("⚠ Corpo não detectado - pulando coleta", 'erro')

            return False

        except Exception as e:
            self.log_mensagem(f"❌ Erro ao coletar loot: {str(e)}", 'erro')
            return False

    # =========================================================================
    # MODO PESCA
    # =========================================================================

    def modo_pesca(self):
        """Loop principal do modo de pesca"""
        self.log_mensagem("🎣 MODO PESCA INICIADO", 'pesca')

        while self.rodando and self.modo_atual == 'pesca':
            # Verificar pausa
            while self.pausado and self.rodando:
                time.sleep(0.1)

            if not self.rodando:
                break

            try:
                # 1. Pressionar Shift+Z para iniciar pesca
                self.log_mensagem("🎣 Iniciando pesca (Shift+Z)...", 'pesca')
                if not self.pressionar_hotkey_pesca():
                    time.sleep(1)
                    continue

                # 2. Aguardar tempo aleatório (simular humano)
                tempo_espera = random.uniform(
                    TEMPO_ESPERA_PESCA_MIN,
                    TEMPO_ESPERA_PESCA_MAX
                )
                self.log_mensagem(
                    f"⏳ Aguardando {tempo_espera:.1f}s...",
                    'pesca'
                )
                time.sleep(tempo_espera)

                # 3. Pressionar Shift+Z novamente para "puxar"
                self.log_mensagem("🎣 Puxando pesca (Shift+Z)...", 'pesca')
                if self.pressionar_hotkey_pesca():
                    self.stats['pescas_realizadas'] += 1
                    self.log_mensagem(
                        f"✓ Pesca concluída! Total: {self.stats['pescas_realizadas']}",
                        'sucesso'
                    )

                # 4. Pequeno delay antes do próximo ciclo
                time.sleep(1)

            except Exception as e:
                self.log_mensagem(f"❌ Erro no modo pesca: {str(e)}", 'erro')
                time.sleep(2)

        self.log_mensagem("🎣 MODO PESCA FINALIZADO", 'pesca')

    # =========================================================================
    # CONTROLES DO BOT
    # =========================================================================

    def iniciar(self, modo):
        """Inicia o bot no modo especificado"""
        if self.rodando:
            self.log_mensagem("⚠ Bot já está rodando!", 'erro')
            return False

        # Iniciar log
        self.iniciar_log_arquivo()

        # Configurar estado
        self.rodando = True
        self.pausado = False
        self.modo_atual = modo
        self.stats['tempo_inicio'] = time.time()

        # Iniciar thread
        if modo == 'ataque':
            self.thread_bot = threading.Thread(target=self.modo_ataque, daemon=True)
        elif modo == 'pesca':
            self.thread_bot = threading.Thread(target=self.modo_pesca, daemon=True)
        else:
            self.log_mensagem(f"❌ Modo inválido: {modo}", 'erro')
            return False

        self.thread_bot.start()
        self.log_mensagem(f"✓ Bot iniciado em modo: {modo.upper()}", 'sucesso')
        return True

    def pausar(self):
        """Pausa o bot temporariamente"""
        if not self.rodando:
            return False

        self.pausado = not self.pausado

        if self.pausado:
            self.log_mensagem("⏸ Bot PAUSADO", 'info')
        else:
            self.log_mensagem("▶ Bot RETOMADO", 'info')

        return self.pausado

    def parar(self):
        """Para o bot completamente"""
        if not self.rodando:
            return False

        self.log_mensagem("🛑 Parando bot...", 'info')
        self.rodando = False
        self.pausado = False

        # Aguardar thread finalizar
        if self.thread_bot and self.thread_bot.is_alive():
            self.thread_bot.join(timeout=5)

        # Exibir estatísticas finais
        self.exibir_estatisticas_finais()

        # Fechar arquivo de log
        if self.log_file:
            self.log_file.close()
            self.log_file = None

        self.log_mensagem("✓ Bot parado com sucesso", 'sucesso')
        return True

    def exibir_estatisticas_finais(self):
        """Exibe estatísticas da sessão"""
        self.log_mensagem("="*60, 'info')
        self.log_mensagem("📊 ESTATÍSTICAS DA SESSÃO", 'info')
        self.log_mensagem("="*60, 'info')

        if self.stats['tempo_inicio']:
            tempo_total = time.time() - self.stats['tempo_inicio']
            minutos = int(tempo_total // 60)
            segundos = int(tempo_total % 60)
            self.log_mensagem(f"⏱️ Tempo total: {minutos}m {segundos}s", 'info')

        self.log_mensagem(
            f"⚔️ Pokémons derrotados: {self.stats['pokemons_derrotados']}",
            'info'
        )
        self.log_mensagem(
            f"💰 Loots coletados: {self.stats['loots_coletados']}",
            'info'
        )
        self.log_mensagem(
            f"🎣 Pescas realizadas: {self.stats['pescas_realizadas']}",
            'info'
        )

        if self.stats['skills_usadas']:
            self.log_mensagem("🔥 Skills usadas:", 'info')
            for tecla, quantidade in self.stats['skills_usadas'].items():
                self.log_mensagem(f"   - Tecla {tecla}: {quantidade}x", 'info')

        self.log_mensagem("="*60, 'info')

    def obter_estatisticas(self):
        """Retorna dicionário com estatísticas atuais"""
        return self.stats.copy()


# =============================================================================
# INTERFACE GRÁFICA (TKINTER)
# =============================================================================

class BotUI:
    """Interface gráfica para controle do bot"""

    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Pokemon OT Bot")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # Instanciar bot
        self.bot = PokemonBot()
        self.bot.log_callback = self.adicionar_log

        # Criar interface
        self.criar_widgets()

        # Configurar fechamento
        self.root.protocol("WM_DELETE_WINDOW", self.fechar_aplicacao)

    def criar_widgets(self):
        """Cria todos os widgets da interface"""

        # Frame superior - Controles
        frame_controles = tk.Frame(self.root, padx=10, pady=10)
        frame_controles.pack(fill=tk.X)

        # Título
        label_titulo = tk.Label(
            frame_controles,
            text="🤖 Pokemon OT Bot",
            font=("Arial", 16, "bold")
        )
        label_titulo.pack()

        # Frame de botões
        frame_botoes = tk.Frame(frame_controles)
        frame_botoes.pack(pady=10)

        # Botões de controle
        self.btn_ataque = tk.Button(
            frame_botoes,
            text="⚔️ Iniciar Ataque",
            command=self.iniciar_ataque,
            width=15,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold")
        )
        self.btn_ataque.grid(row=0, column=0, padx=5)

        self.btn_pesca = tk.Button(
            frame_botoes,
            text="🎣 Iniciar Pesca",
            command=self.iniciar_pesca,
            width=15,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold")
        )
        self.btn_pesca.grid(row=0, column=1, padx=5)

        self.btn_pausar = tk.Button(
            frame_botoes,
            text="⏸️ Pausar",
            command=self.pausar_bot,
            width=15,
            state=tk.DISABLED
        )
        self.btn_pausar.grid(row=0, column=2, padx=5)

        self.btn_parar = tk.Button(
            frame_botoes,
            text="🛑 Parar",
            command=self.parar_bot,
            width=15,
            bg="#f44336",
            fg="white",
            state=tk.DISABLED
        )
        self.btn_parar.grid(row=0, column=3, padx=5)

        self.btn_stats = tk.Button(
            frame_botoes,
            text="📊 Stats",
            command=self.mostrar_estatisticas,
            width=15
        )
        self.btn_stats.grid(row=0, column=4, padx=5)

        # Label de status
        self.label_status = tk.Label(
            frame_controles,
            text="Status: Parado",
            font=("Arial", 12),
            fg="gray"
        )
        self.label_status.pack(pady=5)

        # Frame de estatísticas rápidas
        frame_stats = tk.Frame(frame_controles)
        frame_stats.pack(pady=5)

        self.label_stats = tk.Label(
            frame_stats,
            text="⚔️ Derrotados: 0 | 💰 Loots: 0 | 🎣 Pescas: 0",
            font=("Arial", 10)
        )
        self.label_stats.pack()

        # Separador
        tk.Frame(self.root, height=2, bg="gray").pack(fill=tk.X, padx=10)

        # Frame de logs
        frame_logs = tk.Frame(self.root, padx=10, pady=10)
        frame_logs.pack(fill=tk.BOTH, expand=True)

        label_logs = tk.Label(
            frame_logs,
            text="📋 Logs do Bot:",
            font=("Arial", 11, "bold")
        )
        label_logs.pack(anchor=tk.W)

        # Área de texto com scroll
        self.text_logs = scrolledtext.ScrolledText(
            frame_logs,
            wrap=tk.WORD,
            width=80,
            height=20,
            bg="black",
            fg="white",
            font=("Consolas", 9)
        )
        self.text_logs.pack(fill=tk.BOTH, expand=True)

        # Configurar tags de cores
        for nome, cor in CORES_LOG.items():
            self.text_logs.tag_config(nome, foreground=cor)

        # Timer para atualizar stats
        self.atualizar_stats_periodicamente()

    def adicionar_log(self, mensagem, tipo='info'):
        """Adiciona mensagem ao log com cor apropriada"""
        self.text_logs.insert(tk.END, mensagem + '\n', tipo)
        self.text_logs.see(tk.END)

    def atualizar_stats_periodicamente(self):
        """Atualiza estatísticas na UI periodicamente"""
        if self.bot.rodando:
            stats = self.bot.obter_estatisticas()
            self.label_stats.config(
                text=f"⚔️ Derrotados: {stats['pokemons_derrotados']} | "
                     f"💰 Loots: {stats['loots_coletados']} | "
                     f"🎣 Pescas: {stats['pescas_realizadas']}"
            )

        # Agendar próxima atualização
        self.root.after(1000, self.atualizar_stats_periodicamente)

    def iniciar_ataque(self):
        """Inicia modo de ataque"""
        if self.bot.iniciar('ataque'):
            self.label_status.config(text="Status: ATAQUE ATIVO ✓", fg="green")
            self.btn_ataque.config(state=tk.DISABLED)
            self.btn_pesca.config(state=tk.DISABLED)
            self.btn_pausar.config(state=tk.NORMAL)
            self.btn_parar.config(state=tk.NORMAL)

    def iniciar_pesca(self):
        """Inicia modo de pesca"""
        if self.bot.iniciar('pesca'):
            self.label_status.config(text="Status: PESCA ATIVA ✓", fg="blue")
            self.btn_ataque.config(state=tk.DISABLED)
            self.btn_pesca.config(state=tk.DISABLED)
            self.btn_pausar.config(state=tk.NORMAL)
            self.btn_parar.config(state=tk.NORMAL)

    def pausar_bot(self):
        """Pausa/retoma o bot"""
        pausado = self.bot.pausar()

        if pausado:
            self.label_status.config(text="Status: PAUSADO ⏸️", fg="orange")
            self.btn_pausar.config(text="▶️ Retomar")
        else:
            modo = self.bot.modo_atual.upper()
            self.label_status.config(text=f"Status: {modo} ATIVO ✓", fg="green")
            self.btn_pausar.config(text="⏸️ Pausar")

    def parar_bot(self):
        """Para o bot completamente"""
        if self.bot.parar():
            self.label_status.config(text="Status: Parado", fg="gray")
            self.btn_ataque.config(state=tk.NORMAL)
            self.btn_pesca.config(state=tk.NORMAL)
            self.btn_pausar.config(state=tk.DISABLED, text="⏸️ Pausar")
            self.btn_parar.config(state=tk.DISABLED)

    def mostrar_estatisticas(self):
        """Exibe janela com estatísticas detalhadas"""
        stats = self.bot.obter_estatisticas()

        # Calcular tempo
        tempo_str = "0m 0s"
        if stats['tempo_inicio']:
            tempo_total = time.time() - stats['tempo_inicio']
            minutos = int(tempo_total // 60)
            segundos = int(tempo_total % 60)
            tempo_str = f"{minutos}m {segundos}s"

        # Montar mensagem
        msg = f"""
📊 ESTATÍSTICAS DA SESSÃO

⏱️ Tempo de execução: {tempo_str}

⚔️ Pokémons derrotados: {stats['pokemons_derrotados']}
💰 Loots coletados: {stats['loots_coletados']}
🎣 Pescas realizadas: {stats['pescas_realizadas']}

🔥 Skills usadas:
"""

        if stats['skills_usadas']:
            for tecla, qtd in stats['skills_usadas'].items():
                msg += f"   - Tecla {tecla}: {qtd}x\n"
        else:
            msg += "   Nenhuma skill usada ainda\n"

        messagebox.showinfo("Estatísticas", msg)

    def fechar_aplicacao(self):
        """Fecha a aplicação com segurança"""
        if self.bot.rodando:
            resposta = messagebox.askyesno(
                "Confirmar",
                "O bot ainda está rodando. Deseja realmente sair?"
            )
            if resposta:
                self.bot.parar()
                self.root.destroy()
        else:
            self.root.destroy()


# =============================================================================
# PONTO DE ENTRADA
# =============================================================================

def main():
    """Função principal"""
    print("="*60)
    print("🤖 Pokemon OT Bot")
    print("="*60)
    print("Iniciando interface gráfica...")

    # Verificar pasta de templates
    if not Path('templates').exists():
        print("⚠️ AVISO: Pasta 'templates' não encontrada!")
        print("Criando pasta...")
        Path('templates').mkdir(exist_ok=True)

    # Iniciar UI
    root = tk.Tk()
    app = BotUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

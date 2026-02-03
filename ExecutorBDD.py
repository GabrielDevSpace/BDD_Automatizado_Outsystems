import sys
import os
import subprocess
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import webbrowser
from datetime import datetime
import importlib.util

# ==============================
# CONFIGURAÇÃO
# ==============================

ENTRIES = []
stop_execution = False
PLAYWRIGHT_INSTALADO = None
TEMPO_INICIO_EXECUCAO = None

# ==============================
# VERIFICAR PLAYWRIGHT
# ==============================

def verificar_playwright():
    """Verifica se Playwright está instalado - versão melhorada"""
    global PLAYWRIGHT_INSTALADO
    
    if PLAYWRIGHT_INSTALADO is not None:
        return PLAYWRIGHT_INSTALADO
    
    try:
        spec = importlib.util.find_spec("playwright")
        if spec is None:
            PLAYWRIGHT_INSTALADO = False
            return False
        
        from playwright.sync_api import sync_playwright
        PLAYWRIGHT_INSTALADO = True
        return True
        
    except ImportError:
        PLAYWRIGHT_INSTALADO = False
        return False
    except Exception:
        PLAYWRIGHT_INSTALADO = False
        return False

# ==============================
# INSTALAR PLAYWRIGHT
# ==============================

def instalar_playwright_dialog():
    """Diálogo para instalar Playwright"""
    
    resposta = messagebox.askyesno(
        "Instalar Playwright",
        "O Playwright não está instalado.\n\n"
        "É necessário para executar os testes BDD.\n\n"
        "Deseja instalar agora?\n"
        "(Isto requer conexão com internet e pode levar alguns minutos)"
    )
    
    if not resposta:
        return False
    
    return instalar_playwright()

def instalar_playwright():
    """Instala o Playwright com feedback visual"""
    
    progress_window = tk.Toplevel(root)
    progress_window.title("Instalando Playwright")
    progress_window.geometry("400x250")
    progress_window.resizable(False, False)
    
    progress_window.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (400 // 2)
    y = (root.winfo_screenheight() // 2) - (250 // 2)
    progress_window.geometry(f"400x250+{x}+{y}")
    
    tk.Label(progress_window, text="Instalando Playwright...", 
             font=("Arial", 12, "bold")).pack(pady=20)
    
    status_label = tk.Label(progress_window, text="Iniciando...")
    status_label.pack(pady=5)
    
    progress_var = tk.DoubleVar()
    progress_bar = ttk.Progressbar(progress_window, variable=progress_var, maximum=100)
    progress_bar.pack(pady=10, padx=20, fill=tk.X)
    
    log_text = scrolledtext.ScrolledText(progress_window, height=6, width=50)
    log_text.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
    
    def adicionar_log(texto):
        log_text.insert(tk.END, texto + "\n")
        log_text.see(tk.END)
        progress_window.update()
    
    def executar_instalacao():
        nonlocal progress_var, status_label
        
        try:
            status_label.config(text="Atualizando pip...")
            progress_var.set(10)
            adicionar_log("Atualizando pip...")
            
            cmd_update_pip = [
                sys.executable, "-m", "pip", "install", "--upgrade", "pip",
                "--trusted-host", "pypi.org",
                "--trusted-host", "files.pythonhosted.org",
                "--trusted-host", "pypi.python.org",
                "--user",
                "--quiet"
            ]
            
            result = subprocess.run(cmd_update_pip, capture_output=True, text=True, timeout=120)
            if result.returncode == 0:
                adicionar_log("✅ pip atualizado")
            else:
                adicionar_log(f"⚠️ pip não atualizado: {result.stderr[:100]}")
            
            status_label.config(text="Instalando pacote playwright...")
            progress_var.set(30)
            adicionar_log("Instalando playwright...")
            
            cmd_playwright = [
                sys.executable, "-m", "pip", "install",
                "playwright",
                "--trusted-host", "pypi.org",
                "--trusted-host", "files.pythonhosted.org",
                "--trusted-host", "pypi.python.org",
                "--user",
                "--quiet"
            ]
            
            adicionar_log(f"Executando: {' '.join(cmd_playwright)}")
            
            result = subprocess.run(cmd_playwright, capture_output=True, text=True, timeout=300)
            
            if result.returncode != 0:
                adicionar_log(f"Erro: {result.stderr[:200]}")
                
                adicionar_log("Tentando instalação sem --user...")
                cmd_playwright_alt = [
                    sys.executable, "-m", "pip", "install",
                    "playwright",
                    "--trusted-host", "pypi.org",
                    "--trusted-host", "files.pythonhosted.org",
                    "--trusted-host", "pypi.python.org",
                    "--quiet"
                ]
                
                result = subprocess.run(cmd_playwright_alt, capture_output=True, text=True, timeout=300)
                
                if result.returncode != 0:
                    adicionar_log(f"Erro na tentativa alternativa: {result.stderr[:200]}")
                    messagebox.showerror("Erro", "Falha ao instalar playwright")
                    progress_window.destroy()
                    return False
            
            adicionar_log("✅ Playwright instalado")
            
            status_label.config(text="Instalando beautifulsoup4...")
            progress_var.set(50)
            adicionar_log("Instalando beautifulsoup4...")
            
            cmd_bs4 = [
                sys.executable, "-m", "pip", "install",
                "beautifulsoup4",
                "--trusted-host", "pypi.org",
                "--trusted-host", "files.pythonhosted.org",
                "--trusted-host", "pypi.python.org",
                "--user",
                "--quiet"
            ]
            
            result = subprocess.run(cmd_bs4, capture_output=True, text=True, timeout=120)
            
            if result.returncode != 0:
                adicionar_log(f"Aviso: {result.stderr[:200]}")
                cmd_bs4_alt = [
                    sys.executable, "-m", "pip", "install",
                    "beautifulsoup4",
                    "--trusted-host", "pypi.org",
                    "--trusted-host", "files.pythonhosted.org",
                    "--trusted-host", "pypi.python.org",
                    "--quiet"
                ]
                result = subprocess.run(cmd_bs4_alt, capture_output=True, text=True, timeout=120)
                adicionar_log("⚠️ BeautifulSoup4 pode ter tido problemas na instalação")
            else:
                adicionar_log("✅ BeautifulSoup4 instalado")
            
            status_label.config(text="Instalando navegador Chromium...")
            progress_var.set(75)
            adicionar_log("Instalando Chromium...")
            
            cmd_browser = [sys.executable, "-m", "playwright", "install", "chromium"]
            result = subprocess.run(cmd_browser, capture_output=True, text=True, timeout=300)
            
            if result.returncode != 0:
                adicionar_log(f"Erro: {result.stderr[:200]}")
                
                adicionar_log("Tentando instalar todos os browsers...")
                cmd_all = [sys.executable, "-m", "playwright", "install"]
                result = subprocess.run(cmd_all, capture_output=True, text=True, timeout=400)
                
                if result.returncode != 0:
                    adicionar_log(f"Aviso: {result.stderr[:200]}")
                    adicionar_log("⚠️ Navegadores podem não estar instalados, mas continuando...")
                else:
                    adicionar_log("✅ Navegadores instalados")
            else:
                adicionar_log("✅ Chromium instalado")
            
            status_label.config(text="Verificando instalação...")
            progress_var.set(90)
            time.sleep(1)
            
            adicionar_log("Testando importação...")
            try:
                from playwright.sync_api import sync_playwright
                adicionar_log("✅ Importação bem-sucedida")
            except ImportError as e:
                adicionar_log(f"❌ Erro na importação: {str(e)}")
                progress_var.set(100)
                progress_window.destroy()
                return False
            
            global PLAYWRIGHT_INSTALADO
            PLAYWRIGHT_INSTALADO = verificar_playwright()
            
            progress_var.set(100)
            time.sleep(1)
            
            if PLAYWRIGHT_INSTALADO:
                adicionar_log("✅ Instalação completa!")
                messagebox.showinfo("Sucesso", "Playwright instalado com sucesso!")
                progress_window.destroy()
                return True
            else:
                adicionar_log("❌ Falha na verificação final")
                messagebox.showerror("Erro", "Instalação pode ter falhado")
                progress_window.destroy()
                return False
                
        except subprocess.TimeoutExpired:
            adicionar_log("❌ Timeout na instalação")
            messagebox.showerror("Timeout", "Instalação demorou muito tempo")
            progress_window.destroy()
            return False
        except Exception as e:
            adicionar_log(f"❌ Erro inesperado: {str(e)}")
            messagebox.showerror("Erro", f"Erro inesperado: {str(e)}")
            progress_window.destroy()
            return False
    
    install_thread = threading.Thread(target=executar_instalacao)
    install_thread.daemon = True
    install_thread.start()
    
    progress_window.grab_set()
    root.wait_window(progress_window)
    
    return PLAYWRIGHT_INSTALADO or False

# ==============================
# DETECTOR DE NAVEGADOR
# ==============================

def find_chrome():
    """Encontra navegador instalado"""
    paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    
    for path in paths:
        if os.path.exists(path):
            return path
    
    return None

# ==============================
# EXECUTOR PLAYWRIGHT
# ==============================

def executar_url_playwright(url, chrome_path=None):
    """Executa uma URL com Playwright"""
    
    if not verificar_playwright():
        return {
            "success": False,
            "error": "Playwright não instalado. Instale primeiro."
        }
    
    try:
        from playwright.sync_api import sync_playwright
        from bs4 import BeautifulSoup
        
        with sync_playwright() as p:
            options = {'headless': True, 'timeout': 130000}
            if chrome_path and os.path.exists(chrome_path):
                options['executable_path'] = chrome_path
            
            browser = p.chromium.launch(**options)
            page = browser.new_page()
            
            try:
                tempo_inicio = time.time()
                
                page.goto(url, wait_until='networkidle', timeout=120000)
                
                start = time.time()
                final_html = None
                
                while time.time() - start < 120:
                    if stop_execution:
                        break
                    
                    html = page.content()
                    
                    if 'ScenarioSuccess' in html or 'bddfmetadata' in html:
                        final_html = html
                        break
                    
                    try:
                        elements = page.query_selector_all('div, bddfmetadata')
                        if len(elements) > 0:
                            for elem in elements[:5]:
                                text = elem.text_content() or ""
                                if 'Scenario' in text or 'cenário' in text.lower():
                                    final_html = html
                                    break
                            if final_html:
                                break
                    except:
                        pass
                    
                    time.sleep(0.5)
                
                tempo_total = time.time() - tempo_inicio
                
                if tempo_total >= 120:
                    return {
                        "success": False,
                        "error": "⏱️ Timed-Out - BDD com sinais de baixa performance (>120s)",
                        "tempo_execucao": tempo_total
                    }
                
                if final_html:
                    soup = BeautifulSoup(final_html, 'html.parser')
                    
                    cenarios = []
                    erros_detalhados = []
                    
                    scenario_divs = soup.find_all('div', {'class': 'Box'})
                    
                    for box in scenario_divs:
                        nome_elem = box.select_one('.Heading6, h1, h2, h3, h4, h5, h6')
                        nome = nome_elem.text.strip() if nome_elem else "Cenário"
                        
                        meta_success = box.find('bddfmetadata', {'name': 'ScenarioSuccess'})
                        sucesso = meta_success and meta_success.get('value') == 'True'
                        
                        erros_cenario = []
                        if not sucesso:
                            etapas_sections = {
                                'Given': box.find('div', id=lambda x: x and 'wtGiven' in x),
                                'When': box.find('div', id=lambda x: x and 'wtWhen' in x),
                                'Then': box.find('div', id=lambda x: x and 'wtThen' in x)
                            }
                            
                            for etapa_nome, etapa_div in etapas_sections.items():
                                if not etapa_div:
                                    continue
                                
                                elementos_red = etapa_div.find_all(class_=lambda x: x and ('Red' in x))
                                mensagens_erro = etapa_div.find_all('bddfstepmessage')
                                imgs_erro = etapa_div.find_all('img', {'src': lambda x: x and 'redcheck.png' in x})
                                asserts_fail = etapa_div.find_all('bddfmetadata', {'name': 'Asserts', 'value': lambda x: x and 'F' in x})
                                
                                if elementos_red or mensagens_erro or imgs_erro or asserts_fail:
                                    mensagem_erro = None
                                    
                                    if mensagens_erro:
                                        mensagem_erro = mensagens_erro[0].get_text(strip=True)
                                    
                                    if not mensagem_erro and elementos_red:
                                        for elem_red in elementos_red:
                                            for texto in elem_red.stripped_strings:
                                                texto_str = str(texto)
                                                if len(texto_str) > 20 and any(palavra in texto_str.lower() for palavra in 
                                                    ['assert', 'failed', 'expected', 'error', 'falhou']):
                                                    mensagem_erro = texto_str
                                                    break
                                            if mensagem_erro:
                                                break
                                    
                                    if not mensagem_erro:
                                        for texto in etapa_div.stripped_strings:
                                            texto_str = str(texto)
                                            if len(texto_str) > 15 and any(palavra in texto_str.lower() for palavra in 
                                                ['assert', 'expected', 'obtained', 'failed', 'error']):
                                                mensagem_erro = texto_str
                                                break
                                    
                                    if not mensagem_erro:
                                        desc_elem = etapa_div.find('div', {'bddstepdescription': ''})
                                        if desc_elem:
                                            mensagem_erro = f"Falha na verificação: {desc_elem.get_text(strip=True)}"
                                        else:
                                            mensagem_erro = f"Falha detectada na etapa {etapa_nome}"
                                    
                                    erros_cenario.append({
                                        'etapa': etapa_nome,
                                        'mensagem': mensagem_erro
                                    })
                        
                        cenarios.append({
                            'scenario': nome,
                            'success': sucesso,
                            'erros': erros_cenario
                        })
                        
                        if not sucesso and erros_cenario:
                            for erro in erros_cenario:
                                erros_detalhados.append({
                                    'scenario': nome,
                                    'etapa': erro['etapa'],
                                    'mensagem': erro['mensagem']
                                })
                    
                    return {
                        "success": True,
                        "cenarios": cenarios,
                        "erros_detalhados": erros_detalhados,
                        "html": final_html,
                        "tempo_execucao": tempo_total
                    }
                else:
                    return {
                        "success": False,
                        "error": "⏱️ Timed-Out - BDD com sinais de baixa performance (>120s)",
                        "tempo_execucao": tempo_total
                    }
                    
            except Exception as e:
                erro_str = str(e).lower()
                if 'timeout' in erro_str or 'timed out' in erro_str:
                    return {
                        "success": False,
                        "error": "⏱️ Timed-Out - BDD com sinais de baixa performance (>120s)"
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Erro: {str(e)[:200]}"
                    }
            finally:
                browser.close()
                
    except Exception as e:
        erro_str = str(e).lower()
        if 'timeout' in erro_str or 'timed out' in erro_str:
            return {
                "success": False,
                "error": "⏱️ Timed-Out - BDD com sinais de baixa performance (>120s)"
            }
        else:
            return {
                "success": False,
                "error": f"Falha: {str(e)[:200]}"
            }

# ==============================
# EXECUTOR PRINCIPAL
# ==============================

def executar_todos():
    """Executa todos os links"""
    global stop_execution, TEMPO_INICIO_EXECUCAO
    
    TEMPO_INICIO_EXECUCAO = datetime.now()
    
    if not verificar_playwright():
        if not instalar_playwright_dialog():
            root.after(0, lambda: lbl_status.config(text="Playwright necessário"))
            return
    
    chrome_path = find_chrome()
    
    if not chrome_path:
        if not messagebox.askyesno("Aviso", 
            "Chrome/Edge não encontrado. Continuar com Chromium?"):
            return
    
    resultados = []
    
    for idx, url in enumerate(ENTRIES):
        if stop_execution:
            break
        
        nome = url.split('/')[-1].replace('.aspx', '')
        
        # Atualiza status e marca como "em execução" (amarelo)
        root.after(0, lambda idx=idx, nome=nome: [
            lbl_status.config(text=f"{idx+1}/{len(ENTRIES)}: {nome}"),
            atualizar_status_link(idx, 'running')
        ])
        
        # Executa
        resultado = executar_url_playwright(url, chrome_path)
        resultado['url'] = url
        resultado['nome'] = nome
        resultado['hora'] = datetime.now().strftime("%H:%M:%S")
        
        resultados.append(resultado)
        
        # Atualiza interface com status final
        root.after(0, atualizar_resultados, resultados, idx)
        
        time.sleep(0.3)
    
    # Finaliza
    root.after(0, finalizar_execucao, resultados)

# ==============================
# FUNÇÕES DE ATUALIZAÇÃO DE STATUS
# ==============================

def atualizar_status_link(idx, status):
    """Atualiza o check colorido do link"""
    # Mapeia status para símbolo e cor
    symbols = {
        'pending': ('☐', 'gray'),      # Check vazio cinza
        'running': ('⧗', 'orange'),    # Ampulheta laranja
        'success': ('✓', 'green'),     # Check verde
        'timeout': ('⚠', 'orange'),    # Aviso laranja
        'error': ('✗', 'red')          # X vermelho
    }
    
    symbol, color = symbols.get(status, ('☐', 'gray'))
    nome = ENTRIES[idx].split('/')[-1].replace('.aspx', '')
    
    # Atualiza a linha correspondente no text widget
    txt_links.delete(f"{idx+1}.0", f"{idx+1}.end")
    
    # Insere o símbolo com cor
    txt_links.insert(f"{idx+1}.0", f"{symbol} ", f"check_{color}")
    # Insere o nome sem cor especial
    txt_links.insert(f"{idx+1}.end", nome)

def atualizar_resultados(resultados, idx_atual):
    """Atualiza apenas erros e timeouts nos resultados"""
    txt_resultados.delete('1.0', tk.END)
    
    # Contador de falhas
    falhas_count = 0
    timeout_count = 0
    
    for idx, r in enumerate(resultados):
        # Determina o status e atualiza o check
        if r.get('success'):
            cenarios = r.get('cenarios', [])
            if cenarios and all(c['success'] for c in cenarios):
                # Sucesso completo - check verde
                root.after(0, lambda i=idx: atualizar_status_link(i, 'success'))
            else:
                # Tem falhas - check vermelho
                root.after(0, lambda i=idx: atualizar_status_link(i, 'error'))
                falhas_count += 1
                
                # Exibe APENAS erros
                erros_detalhados = r.get('erros_detalhados', [])
                txt_resultados.insert(tk.END, f"❌ {r['nome']} - FALHA\n", 'fail')
                
                if erros_detalhados:
                    for erro in erros_detalhados:
                        txt_resultados.insert(tk.END, f"   Scenario: {erro['scenario']}\n")
                        txt_resultados.insert(tk.END, f"   Action: {erro['etapa']}\n")
                        txt_resultados.insert(tk.END, f"   Mensagem: {erro['mensagem'][:100]}{'...' if len(erro['mensagem']) > 100 else ''}\n")
                        txt_resultados.insert(tk.END, f"   Horario: [{r.get('hora', '')}]\n\n")
                else:
                    falhas = [c['scenario'] for c in cenarios if not c['success']]
                    if falhas:
                        txt_resultados.insert(tk.END, f"   Falhas: {', '.join(falhas[:2])}\n")
                        txt_resultados.insert(tk.END, f"   [{r.get('hora', '')}]\n\n")
        else:
            # Erro ou timeout
            error_msg = r.get('error', '?')
            is_timeout = 'timeout' in error_msg.lower() or 'timed-out' in error_msg.lower()
            
            if is_timeout:
                root.after(0, lambda i=idx: atualizar_status_link(i, 'timeout'))
                timeout_count += 1
            else:
                root.after(0, lambda i=idx: atualizar_status_link(i, 'error'))
                falhas_count += 1
            
            # Exibe APENAS timeouts e erros
            txt_resultados.insert(tk.END, f"⚠️ {r['nome']} - {error_msg}\n", 'error')
            txt_resultados.insert(tk.END, f"   [{r.get('hora', '')}]\n\n")
    
    txt_resultados.see(tk.END)
    
    # Atualiza contador no título
    txt_resultados.master.master.config(text=f"Resultados (Falhas: {falhas_count} | Timeouts: {timeout_count})")

# ==============================
# INTERFACE
# ==============================

def extrair_nome_link(url):
    """Extrai o nome do link entre última / e .aspx"""
    try:
        # Pega a última parte após /
        ultima_parte = url.split('/')[-1]
        # Remove .aspx
        nome = ultima_parte.replace('.aspx', '')
        return nome
    except:
        return url

def importar_txt():
    global ENTRIES
    filepath = filedialog.askopenfilename(filetypes=[("TXT", "*.txt")])
    if filepath:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                conteudo = f.read()
                links = []
                for linha in conteudo.split('\n'):
                    linha = linha.strip()
                    if linha:
                        if ',' in linha:
                            links.extend([l.strip() for l in linha.split(',') if l.strip()])
                        else:
                            links.append(linha)
                
                ENTRIES = links
                
                # Limpa e popula com checks cinza
                txt_links.delete('1.0', tk.END)
                for link in links:
                    nome = extrair_nome_link(link)
                    txt_links.insert(tk.END, "☐ ", "check_gray")
                    txt_links.insert(tk.END, f"{nome}\n")
                
                messagebox.showinfo("Sucesso", f"{len(links)} Entries importados!")
                lbl_status.config(text=f"Pronto: {len(links)} Entries")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro: {str(e)}")

def iniciar():
    global stop_execution
    
    if not ENTRIES:
        messagebox.showwarning("Aviso", "Importe um arquivo TXT primeiro")
        return
    
    stop_execution = False
    btn_iniciar.config(state=tk.DISABLED)
    btn_parar.config(state=tk.NORMAL)
    btn_importar.config(state=tk.DISABLED)
    
    # Limpa resultados
    txt_resultados.delete('1.0', tk.END)
    
    # Reseta todos os checks para cinza
    txt_links.delete('1.0', tk.END)
    for link in ENTRIES:
        nome = extrair_nome_link(link)
        txt_links.insert(tk.END, "☐ ", "check_gray")
        txt_links.insert(tk.END, f"{nome}\n")
    
    # Inicia thread
    thread = threading.Thread(target=executar_todos)
    thread.daemon = True
    thread.start()

def parar():
    global stop_execution
    stop_execution = True
    btn_parar.config(state=tk.DISABLED)

def finalizar_execucao(resultados):
    btn_iniciar.config(state=tk.NORMAL)
    btn_parar.config(state=tk.DISABLED)
    btn_importar.config(state=tk.NORMAL)
    
    if resultados:
        sucessos = sum(1 for r in resultados if r.get('success') and 
                      all(c['success'] for c in r.get('cenarios', [])))
        total = len(resultados)
        
        lbl_status.config(text=f"Concluído: {sucessos}/{total} sucessos")
        
        if messagebox.askyesno("Concluído", 
            f"Execução finalizada!\nSucessos: {sucessos}/{total}\n\nSalvar relatório?"):
            salvar_relatorio(resultados)
    else:
        lbl_status.config(text="Cancelado")

# ==============================
# SALVAR RELATÓRIO
# ==============================

def salvar_relatorio(resultados):
    filepath = filedialog.asksaveasfilename(
        defaultextension=".html",
        filetypes=[("HTML", "*.html")]
    )
    
    if not filepath:
        return
    
    total_entries = len(resultados)
    
    total_cenarios = 0
    cenarios_falha = 0
    cenarios_timeout = 0
    cenarios_sucesso = 0
    
    entries_falhas = []
    entries_timeout = []
    entries_sucesso = []
    
    tempo_fim_execucao = datetime.now()
    if TEMPO_INICIO_EXECUCAO:
        tempo_total = tempo_fim_execucao - TEMPO_INICIO_EXECUCAO
        segundos_totais = int(tempo_total.total_seconds())
        minutos = segundos_totais // 60
        segundos = segundos_totais % 60
        tempo_total_str = f"{minutos:02d}:{segundos:02d}"
    else:
        tempo_total_str = "N/A"
    
    for resultado in resultados:
        nome = resultado['nome']
        url = resultado['url']
        erros_detalhados = resultado.get('erros_detalhados', [])
        
        if resultado.get('success'):
            cenarios = resultado.get('cenarios', [])
            total_cenarios_entry = len(cenarios)
            total_cenarios += total_cenarios_entry
            
            if cenarios:
                falhas_entry = [c for c in cenarios if not c['success']]
                if falhas_entry:
                    cenarios_falha += len(falhas_entry)
                    cenarios_sucesso += (total_cenarios_entry - len(falhas_entry))
                    
                    erros_entry = []
                    for erro in erros_detalhados:
                        erros_entry.append({
                            'scenario': erro['scenario'],
                            'etapa': erro['etapa'],
                            'mensagem': erro['mensagem']
                        })
                    
                    entries_falhas.append({
                        'nome': nome,
                        'url': url,
                        'hora': resultado.get('hora', ''),
                        'total_cenarios': total_cenarios_entry,
                        'cenarios_falha': len(falhas_entry),
                        'cenarios_sucesso': total_cenarios_entry - len(falhas_entry),
                        'lista_falhas': [c['scenario'] for c in falhas_entry],
                        'erros_detalhados': erros_entry
                    })
                else:
                    cenarios_sucesso += total_cenarios_entry
                    entries_sucesso.append({
                        'nome': nome,
                        'url': url,
                        'hora': resultado.get('hora', ''),
                        'total_cenarios': total_cenarios_entry,
                        'cenarios_sucesso': total_cenarios_entry
                    })
            else:
                entries_sucesso.append({
                    'nome': nome,
                    'url': url,
                    'hora': resultado.get('hora', ''),
                    'total_cenarios': 0,
                    'cenarios_sucesso': 0
                })
        else:
            error_msg = resultado.get('error', 'Erro desconhecido')
            is_timeout = 'timeout' in error_msg.lower() or 'Timeout' in error_msg
            
            if is_timeout:
                cenarios_timeout += 1
                entries_timeout.append({
                    'nome': nome,
                    'url': url,
                    'hora': resultado.get('hora', ''),
                    'erro': error_msg,
                    'tipo': 'TIMEOUT'
                })
            else:
                cenarios_timeout += 1
                entries_timeout.append({
                    'nome': nome,
                    'url': url,
                    'hora': resultado.get('hora', ''),
                    'erro': error_msg,
                    'tipo': 'ERRO'
                })
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Relatório BDD Detalhado</title>
    <style>
        body {{ 
            font-family: 'Segoe UI', Arial, sans-serif; 
            margin: 30px; 
            background-color: #f8f9fa;
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }}
        
        h1 {{ 
            color: #2c3e50; 
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 25px;
        }}
        
        .summary-box {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 8px;
            margin-bottom: 30px;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 15px;
        }}
        
        .summary-item {{
            text-align: center;
            padding: 15px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 6px;
        }}
        
        .summary-number {{
            font-size: 32px;
            font-weight: bold;
            display: block;
            margin-bottom: 5px;
        }}
        
        .summary-label {{
            font-size: 14px;
            opacity: 0.9;
        }}
        
        .section-title {{
            color: #2c3e50;
            margin: 30px 0 15px 0;
            padding-bottom: 8px;
            border-bottom: 2px solid #eee;
            font-size: 20px;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }}
        
        th {{
            background-color: #2c3e50;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #eee;
            vertical-align: top;
        }}
        
        tr:hover {{
            background-color: #f8f9fa;
        }}
        
        .status-fail {{ 
            color: #e74c3c; 
            font-weight: bold;
        }}
        
        .status-timeout {{ 
            color: #f39c12; 
            font-weight: bold;
        }}
        
        .status-success {{ 
            color: #27ae60; 
            font-weight: bold;
        }}
        
        .badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
            margin-right: 5px;
        }}
        
        .badge-fail {{ background: #e74c3c; color: white; }}
        .badge-timeout {{ background: #f39c12; color: white; }}
        .badge-success {{ background: #27ae60; color: white; }}
        
        .error-details {{
            font-size: 12px;
            color: #7f8c8d;
            margin-top: 5px;
            font-style: italic;
        }}
        
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            text-align: center;
            color: #7f8c8d;
            font-size: 12px;
        }}
        
        .timestamp {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 6px;
            margin-bottom: 20px;
            text-align: center;
            border-left: 4px solid #3498db;
        }}
        
        .cenario-count {{
            display: inline-block;
            background: #e3f2fd;
            padding: 2px 8px;
            border-radius: 10px;
            font-size: 12px;
            margin-left: 5px;
        }}
        
        .falha-item {{
            color: #e74c3c;
            font-size: 13px;
            margin: 2px 0;
        }}
        
        .erro-detalhado {{
            background-color: #fff5f5;
            border-left: 4px solid #e74c3c;
            padding: 10px;
            margin: 8px 0;
            border-radius: 4px;
            font-size: 13px;
        }}
        
        .etapa-label {{
            display: inline-block;
            background-color: #e74c3c;
            color: white;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
            margin-right: 8px;
        }}
        
        .mensagem-erro {{
            color: #c0392b;
            font-family: monospace;
            font-size: 12px;
            margin-top: 5px;
            word-break: break-word;
        }}
        
        .scenario-name {{
            font-weight: bold;
            color: #2c3e50;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Relatório de Execução BDD - Detalhado</h1>
        
        <div class="timestamp">
            <strong>Data/Hora da Execução:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}<br>
            <strong>Tempo Total de Execução:</strong> {tempo_total_str} (mm:ss)
        </div>
        
        <div class="summary-box">
            <div class="summary-item">
                <span class="summary-number">{total_entries}</span>
                <span class="summary-label">Entries Executados</span>
            </div>
            <div class="summary-item">
                <span class="summary-number">{total_cenarios}</span>
                <span class="summary-label">BDDs/Cenários Realizados</span>
            </div>
            <div class="summary-item">
                <span class="summary-number">{cenarios_falha}</span>
                <span class="summary-label">BDDs com Falha</span>
            </div>
            <div class="summary-item">
                <span class="summary-number">{cenarios_timeout}</span>
                <span class="summary-label">BDDs Timed-Out</span>
            </div>
            <div class="summary-item">
                <span class="summary-number">{cenarios_sucesso}</span>
                <span class="summary-label">BDDs com Sucesso</span>
            </div>
        </div>
    """
    
    if entries_falhas:
        html += f"""
        <h2 class="section-title">
            <span class="badge badge-fail">{len(entries_falhas)}</span> 
            Entries com BDDs Falhos ({cenarios_falha} BDDs falharam)
        </h2>
        <table>
            <tr>
                <th width="20%">Entry</th>
                <th width="15%">Status</th>
                <th width="20%">Cenários Falhos/Sucesso</th>
                <th width="35%">Erros Detalhados</th>
                <th width="10%">Hora</th>
            </tr>"""
        
        for entry in entries_falhas:
            erros_str = ""
            if entry.get('erros_detalhados'):
                for erro in entry['erros_detalhados']:
                    mensagem_curta = erro['mensagem'][:150] + '...' if len(erro['mensagem']) > 150 else erro['mensagem']
                    erros_str += f'''
                    <div class="erro-detalhado">
                        <div class="scenario-name">{erro['scenario']}</div>
                        <div><span class="etapa-label">{erro['etapa']}</span></div>
                        <div class="mensagem-erro">{mensagem_curta}</div>
                    </div>'''
            else:
                for falha in entry['lista_falhas'][:3]:
                    erros_str += f'<div class="falha-item">• {falha}</div>'
                if len(entry['lista_falhas']) > 3:
                    erros_str += f'<div class="falha-item">... e mais {len(entry["lista_falhas"]) - 3}</div>'
            
            html += f"""
            <tr>
                <td><strong>{entry['nome']}</strong></td>
                <td><span class="status-fail">❌ FALHA</span></td>
                <td>
                    <span style="color: #e74c3c">{entry['cenarios_falha']} falha(s)</span><br>
                    <span style="color: #27ae60">{entry['cenarios_sucesso']} sucesso(s)</span><br>
                    <small>Total: {entry['total_cenarios']} cenários</small>
                </td>
                <td>{erros_str}</td>
                <td>{entry['hora']}</td>
            </tr>"""
        
        html += "</table>"
    
    if entries_timeout:
        html += f"""
        <h2 class="section-title">
            <span class="badge badge-timeout">{len(entries_timeout)}</span> 
            Entries com Timed-Out/Erro ({cenarios_timeout} BDDs)
        </h2>
        <table>
            <tr>
                <th width="25%">Entry</th>
                <th width="15%">Status</th>
                <th width="40%">Detalhes do Erro</th>
                <th width="20%">Hora</th>
            </tr>"""
        
        for entry in entries_timeout:
            erro_curto = entry['erro'][:100] + '...' if len(entry['erro']) > 100 else entry['erro']
            tipo = "⏱️ TIMED-OUT" if entry['tipo'] == 'TIMEOUT' else "⚠️ ERRO"
            
            html += f"""
            <tr>
                <td><strong>{entry['nome']}</strong></td>
                <td><span class="status-timeout">{tipo}</span></td>
                <td>{erro_curto}</td>
                <td>{entry['hora']}</td>
            </tr>"""
        
        html += "</table>"
    
    if entries_sucesso:
        html += f"""
        <h2 class="section-title">
            <span class="badge badge-success">{len(entries_sucesso)}</span> 
            Entries com Sucesso Total ({cenarios_sucesso} BDDs com sucesso)
        </h2>
        <table>
            <tr>
                <th width="30%">Entry</th>
                <th width="15%">Status</th>
                <th width="20%">BDDs Executados</th>
                <th width="35%">Detalhes</th>
            </tr>"""
        
        for entry in entries_sucesso:
            if entry['total_cenarios'] > 0:
                detalhes = f"{entry['cenarios_sucesso']} BDD(s) executado(s) com sucesso"
                status_text = f"✅ {entry['total_cenarios']} BDDs"
            else:
                detalhes = "Entry executado (sem cenários BDD detectados)"
                status_text = "✅ EXECUTADO"
            
            html += f"""
            <tr>
                <td><strong>{entry['nome']}</strong></td>
                <td><span class="status-success">{status_text}</span></td>
                <td>{entry['total_cenarios']}</td>
                <td>{detalhes}</td>
            </tr>"""
        
        html += "</table>"
    
    if entries_falhas and any(e.get('erros_detalhados') for e in entries_falhas):
        html += f"""
        <h2 class="section-title">
            📋 Resumo de Erros por Etapa
        </h2>
        <table>
            <tr>
                <th width="30%">Etapa</th>
                <th width="30%">Cenário</th>
                <th width="40%">Mensagem de Erro</th>
            </tr>"""
        
        erros_por_etapa = {'Given': [], 'When': [], 'Then': []}
        
        for entry in entries_falhas:
            if entry.get('erros_detalhados'):
                for erro in entry['erros_detalhados']:
                    etapa = erro['etapa']
                    if etapa in erros_por_etapa:
                        erros_por_etapa[etapa].append({
                            'scenario': erro['scenario'],
                            'mensagem': erro['mensagem']
                        })
        
        for etapa, erros in erros_por_etapa.items():
            if erros:
                for i, erro in enumerate(erros):
                    mensagem_curta = erro['mensagem'][:100] + '...' if len(erro['mensagem']) > 100 else erro['mensagem']
                    rowspan = f' rowspan="{len(erros)}"' if i == 0 else ''
                    
                    if i == 0:
                        html += f"""
                        <tr>
                            <td{rowspan}><strong>{etapa}</strong></td>
                            <td>{erro['scenario']}</td>
                            <td>{mensagem_curta}</td>
                        </tr>"""
                    else:
                        html += f"""
                        <tr>
                            <td>{erro['scenario']}</td>
                            <td>{mensagem_curta}</td>
                        </tr>"""
        
        html += "</table>"
    
    html += f"""
        <div class="footer">
            <p>🚀 Relatório gerado automaticamente pelo Executor BDD - Gabriel Pires</p>
            <p>Versão 5.2 | {datetime.now().strftime('%d/%m/%Y')}</p>
        </div>
    </div>
</body>
</html>"""
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        
        messagebox.showinfo("✅ Sucesso", f"Relatório salvo em:\n{filepath}")
        webbrowser.open(filepath)
        
    except Exception as e:
        messagebox.showerror("❌ Erro", f"Erro ao salvar relatório:\n{str(e)}")

# ==============================
# JANELA DE INFORMAÇÕES DO DESENVOLVEDOR
# ==============================

def mostrar_info_desenvolvedor():
    """Exibe janela com informações do desenvolvedor"""
    info_window = tk.Toplevel(root)
    info_window.title("Informações do Desenvolvedor")
    info_window.geometry("450x350")
    info_window.resizable(False, False)
    
    # Centralizar janela
    info_window.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (450 // 2)
    y = (root.winfo_screenheight() // 2) - (350 // 2)
    info_window.geometry(f"500x400+{x}+{y}")
    
    # Frame principal com cor neutra
    main_frame = tk.Frame(info_window, bg="#f5f5f5")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Header com ícone
    header_frame = tk.Frame(main_frame, bg="#e0e0e0", height=80)
    header_frame.pack(fill=tk.X)
    header_frame.pack_propagate(False)
    
    tk.Label(header_frame, text="👨‍💻", font=("Arial", 40), 
             bg="#e0e0e0", fg="#333").pack(pady=10)
    
    # Conteúdo
    content_frame = tk.Frame(main_frame, bg="#f5f5f5")
    content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
    
    # Título
    tk.Label(content_frame, text="Executor BDD - TestSuite Automatizado", 
             font=("Arial", 12, "bold"), bg="#f5f5f5", fg="#333").pack(pady=(0, 15))
    
    # Informações
    info_data = [
        ("👤 Desenvolvedor:", "Gabriel Pires"),
        ("📧 Linkedin:", "https://br.linkedin.com/in/devgabrielpires")
    ]
    
    for label, value in info_data:
        info_frame = tk.Frame(content_frame, bg="#f5f5f5")
        info_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(info_frame, text=label, font=("Arial", 10, "bold"), 
                bg="#f5f5f5", fg="#555", anchor="w", width=20).pack(side=tk.LEFT)
        tk.Label(info_frame, text=value, font=("Arial", 10), 
                bg="#f5f5f5", fg="#666", anchor="w").pack(side=tk.LEFT)
    
    # Descrição
    desc_frame = tk.Frame(content_frame, bg="#e8e8e8", relief=tk.RIDGE, bd=1)
    desc_frame.pack(fill=tk.X, pady=(15, 0))
    
    desc_text = ("Sistema de execução automatizada para testes BDD\n"
                 "em projetos Outsystems, geração de relatórios\n"
                 "HTML detalhados e monitoramento em tempo real.")
    
    tk.Label(desc_frame, text=desc_text, font=("Arial", 9), 
             bg="#e8e8e8", fg="#666", justify=tk.CENTER).pack(pady=10, padx=10)
    
    # Botão fechar
    btn_fechar = tk.Button(content_frame, text="✖ Fechar", 
                          command=info_window.destroy, 
                          bg="#999", fg="white", 
                          font=("Arial", 10, "bold"),
                          relief=tk.FLAT, cursor="hand2",
                          padx=20, pady=8)
    btn_fechar.pack(pady=(15, 0))
    
    # Efeito hover no botão
    def on_enter(e):
        btn_fechar['bg'] = '#777'
    
    def on_leave(e):
        btn_fechar['bg'] = '#999'
    
    btn_fechar.bind("<Enter>", on_enter)
    btn_fechar.bind("<Leave>", on_leave)
    
    # Modal
    info_window.transient(root)
    info_window.grab_set()

# ==============================
# CONFIGURAÇÃO DA INTERFACE
# ==============================

root = tk.Tk()
root.title("Executor BDD - TestSuite Automatizado v5.2")
root.geometry("1000x700")

from tkinter import ttk

# Frame de instruções
frame_instrucoes = tk.LabelFrame(root, text="📋 Instruções de Uso", font=("Arial", 10, "bold"))
frame_instrucoes.pack(pady=10, padx=10, fill=tk.X)

instrucoes_text = """1 - Crie um TXT com os links de cada Entry de BDD - 1 Link Por Linha
2 - Importe o TXT
3 - Execute o BDD
4 - O Status de cada teste será exibido na coluna à Esquerda e os detalhes das Falhas serão exibidos na coluna à Direita
5 - Um relatório final HTML será gerado ao final do processo"""

tk.Label(frame_instrucoes, text=instrucoes_text, justify=tk.LEFT, 
         font=("Arial", 9), fg="#555", anchor="w").pack(pady=5, padx=10, fill=tk.X)

frame_top = tk.Frame(root)
frame_top.pack(pady=10, padx=10, fill=tk.X)

if verificar_playwright():
    status_text = "✅ Playwright instalado"
    status_color = "green"
else:
    status_text = "⚠️ Playwright não instalado"
    status_color = "orange"

tk.Label(frame_top, text=status_text, fg=status_color, 
         font=("Arial", 10, "bold")).pack(side=tk.LEFT)

frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=10)

btn_importar = tk.Button(frame_buttons, text="📁 Importar TXT", 
                        command=importar_txt, width=15)
btn_importar.pack(side=tk.LEFT, padx=5)

btn_iniciar = tk.Button(frame_buttons, text="▶ Executar BDD", 
                       command=iniciar, width=15)
btn_iniciar.pack(side=tk.LEFT, padx=5)

btn_parar = tk.Button(frame_buttons, text="⏹ Parar", 
                     command=parar, width=15, state=tk.DISABLED)
btn_parar.pack(side=tk.LEFT, padx=5)

def btn_instalar_click():
    if instalar_playwright():
        tk.Label(frame_top, text="✅ Playwright instalado", fg="green",
                font=("Arial", 10, "bold")).pack(side=tk.LEFT)

btn_instalar = tk.Button(frame_buttons, text="🔧 Instalar Playwright",
                        command=btn_instalar_click, width=18)
btn_instalar.pack(side=tk.LEFT, padx=5)

btn_info = tk.Button(frame_buttons, text="🤖 Info", 
                     command=mostrar_info_desenvolvedor, width=10)
btn_info.pack(side=tk.LEFT, padx=5)

lbl_status = tk.Label(root, text="Pronto para importar", anchor='w')
lbl_status.pack(fill=tk.X, padx=10, pady=5)

frame_main = tk.PanedWindow(root, orient=tk.HORIZONTAL)
frame_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

frame_links = tk.LabelFrame(frame_main, text="Entries Importados")
frame_main.add(frame_links)

txt_links = scrolledtext.ScrolledText(frame_links, wrap=tk.WORD, 
                                     font=("Consolas", 10))
txt_links.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
txt_links.tag_config('check_gray', foreground='gray')
txt_links.tag_config('check_orange', foreground='orange')
txt_links.tag_config('check_green', foreground='green')
txt_links.tag_config('check_red', foreground='red')

frame_results = tk.LabelFrame(frame_main, text="Resultados (Falhas e Timeouts)")
frame_main.add(frame_results)

root.after(100, lambda: frame_main.sash_place(0, 450, 1))

txt_resultados = scrolledtext.ScrolledText(frame_results, wrap=tk.WORD,
                                          font=("Consolas", 9))
txt_resultados.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

txt_resultados.tag_config('success', foreground='green')
txt_resultados.tag_config('fail', foreground='red')
txt_resultados.tag_config('error', foreground='orange')
txt_resultados.tag_config('warning', foreground='#ff9800')

frame_bottom = tk.Frame(root)
frame_bottom.pack(fill=tk.X, padx=10, pady=5)

tk.Label(frame_bottom, text="v5.2", 
         font=("Arial", 8), fg="#999").pack(side=tk.RIGHT)

root.mainloop()
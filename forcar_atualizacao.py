import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import platform
import sys
import os
import ctypes
import winreg
from threading import Thread
import time

class WindowsUpdateForcer:
    def __init__(self, root):
        self.root = root
        self.root.title("Forçador de Atualização do Windows - Todas as Versões")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        self.root.iconbitmap(self.get_icon()) if hasattr(self, 'get_icon') else None
        
        # Detectar versão do Windows
        self.windows_version = platform.release()
        self.windows_edition = platform.version()
        self.build_number = platform.win32_ver()[1]
        
        # Variáveis de controle
        self.is_running = False
        self.process = None
        
        self.setup_ui()
        self.log_message(f"Windows detectado: {platform.system()} {self.windows_version} (Build {self.build_number})")
        self.detect_windows_version()
        
    def setup_ui(self):
        # Configurar estilo
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar expansão
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        # Título
        title_label = ttk.Label(main_frame, text="Forçador de Atualização do Windows", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Informações do sistema
        info_frame = ttk.LabelFrame(main_frame, text="Informações do Sistema", padding="10")
        info_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        info_frame.columnconfigure(1, weight=1)
        
        ttk.Label(info_frame, text="Versão do Windows:").grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=f"{platform.system()} {self.windows_version} (Build {self.build_number})", 
                 font=("Arial", 9, "bold")).grid(row=0, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="Edição:").grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=self.get_windows_edition(), 
                 font=("Arial", 9, "bold")).grid(row=1, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="Arquitetura:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, text=platform.architecture()[0], 
                 font=("Arial", 9, "bold")).grid(row=2, column=1, sticky=tk.W, pady=2)
        
        # Frame de operações
        ops_frame = ttk.LabelFrame(main_frame, text="Operações de Atualização", padding="10")
        ops_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        ops_frame.columnconfigure(0, weight=1)
        
        # Botões de operação
        self.check_btn = ttk.Button(ops_frame, text="Verificar Atualizações", command=self.check_updates)
        self.check_btn.grid(row=0, column=0, pady=5, sticky=(tk.W, tk.E))
        
        self.download_btn = ttk.Button(ops_frame, text="Baixar Atualizações", command=self.download_updates)
        self.download_btn.grid(row=1, column=0, pady=5, sticky=(tk.W, tk.E))
        
        self.install_btn = ttk.Button(ops_frame, text="Instalar Atualizações", command=self.install_updates)
        self.install_btn.grid(row=2, column=0, pady=5, sticky=(tk.W, tk.E))
        
        self.force_btn = ttk.Button(ops_frame, text="Forçar Atualização Completa", command=self.force_update, style="Accent.TButton")
        self.force_btn.grid(row=3, column=0, pady=5, sticky=(tk.W, tk.E))
        
        self.clean_btn = ttk.Button(ops_frame, text="Limpar Cache do Windows Update", command=self.clean_cache)
        self.clean_btn.grid(row=4, column=0, pady=5, sticky=(tk.W, tk.E))
        
        self.fix_btn = ttk.Button(ops_frame, text="Reparar Windows Update", command=self.fix_windows_update)
        self.fix_btn.grid(row=5, column=0, pady=5, sticky=(tk.W, tk.E))
        
        # Configurar estilo para botão de destaque
        self.style.configure("Accent.TButton", foreground='white', background='#0078D7')
        
        # Área de log
        log_frame = ttk.LabelFrame(main_frame, text="Log de Execução", padding="10")
        log_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_area = scrolledtext.ScrolledText(log_frame, width=80, height=15, font=("Consolas", 9))
        self.log_area.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Barra de progresso
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Barra de status
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Notas importantes
        notes_frame = ttk.LabelFrame(main_frame, text="Notas Importantes", padding="5")
        notes_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        notes_text = ("• Sempre faça backup dos seus dados antes de atualizar\n"
                     "• Mantenha o computador ligado e energizado durante todo o processo\n"
                     "• O tempo de atualização varia conforme a conexão e hardware\n"
                     "• Algumas atualizações exigem múltiplas reinicializações\n"
                     "• Execute como Administrador para melhores resultados")
        
        notes_label = ttk.Label(notes_frame, text=notes_text, justify=tk.LEFT)
        notes_label.grid(row=0, column=0, sticky=tk.W)
        
        # Verificar se é administrador
        self.check_admin_status()
    
    def check_admin_status(self):
        """Verifica se o programa está sendo executado como administrador"""
        try:
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                self.log_message("AVISO: Execute como Administrador para acesso completo às funções")
                self.status_var.set("Execute como Administrador para acesso completo")
            else:
                self.log_message("Executando com privilégios de Administrador")
                self.status_var.set("Privilégios de Administrador detectados")
            return is_admin
        except:
            self.log_message("Não foi possível verificar status de administrador")
            return False
    
    def get_windows_edition(self):
        """Obtém a edição do Windows"""
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            edition, _ = winreg.QueryValueEx(key, "ProductName")
            winreg.CloseKey(key)
            return edition
        except:
            return "Edição não detectada"
    
    def detect_windows_version(self):
        """Detecta a versão específica do Windows e ajusta os comandos"""
        version_map = {
            '7': 'Windows 7',
            '8': 'Windows 8',
            '8.1': 'Windows 8.1',
            '10': 'Windows 10',
            '11': 'Windows 11'
        }
        
        win_version = version_map.get(self.windows_version, f"Windows {self.windows_version}")
        self.log_message(f"Sistema detectado: {win_version}")
        
        # Ajustar comandos baseado na versão
        if self.windows_version in ['7', '8', '8.1']:
            self.log_message("Usando comandos compatíveis com Windows 7/8/8.1")
        else:
            self.log_message("Usando comandos modernos do Windows Update")
    
    def log_message(self, message):
        """Adiciona mensagem à área de log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_area.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_area.see(tk.END)
        self.root.update_idletasks()
    
    def run_command(self, command, timeout=300):
        """Executa comando e retorna resultado"""
        try:
            self.log_message(f"Executando: {command}")
            self.progress.start(10)
            
            # Usar PowerShell para comandos modernos
            if command.startswith("powershell"):
                full_cmd = command
            else:
                full_cmd = f"powershell -Command \"{command}\""
            
            result = subprocess.run(full_cmd, shell=True, capture_output=True, 
                                  text=True, timeout=timeout, encoding='cp850')
            
            self.progress.stop()
            
            if result.stdout:
                self.log_message("Saída:\n" + result.stdout)
            if result.stderr:
                self.log_message("Erros:\n" + result.stderr)
                
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            self.progress.stop()
            self.log_message("Erro: Comando expirou (timeout)")
            return False
        except Exception as e:
            self.progress.stop()
            self.log_message(f"Erro ao executar comando: {str(e)}")
            return False
    
    def run_in_thread(self, func):
        """Executa uma função em thread separada"""
        if self.is_running:
            messagebox.showwarning("Aviso", "Já há uma operação em andamento.")
            return
            
        self.is_running = True
        self.set_buttons_state(False)
        
        def thread_func():
            try:
                func()
            except Exception as e:
                self.log_message(f"Erro na thread: {str(e)}")
            finally:
                self.is_running = False
                self.set_buttons_state(True)
                self.status_var.set("Operação concluída")
        
        thread = Thread(target=thread_func)
        thread.daemon = True
        thread.start()
    
    def set_buttons_state(self, state):
        """Habilita ou desabilita os botões"""
        for btn in [self.check_btn, self.download_btn, self.install_btn, 
                   self.force_btn, self.clean_btn, self.fix_btn]:
            btn.state(["!disabled" if state else "disabled"])
    
    def check_updates(self):
        """Verifica atualizações disponíveis"""
        self.run_in_thread(self._check_updates)
    
    def _check_updates(self):
        self.status_var.set("Verificando atualizações...")
        self.log_message("="*50)
        self.log_message("VERIFICANDO ATUALIZAÇÕES DISPONÍVEIS")
        self.log_message("="*50)
        
        # Comando universal para todas as versões do Windows
        if self.windows_version in ['7', '8', '8.1']:
            success = self.run_command("wuapp.exe")  # Abre o Windows Update
        else:
            success = self.run_command("Get-WindowsUpdate -Online", timeout=600)
        
        if success:
            self.log_message("Verificação de atualizações concluída!")
            self.status_var.set("Verificação concluída - Verifique o Windows Update")
        else:
            self.log_message("Falha na verificação de atualizações")
            self.status_var.set("Falha na verificação")
    
    def download_updates(self):
        """Baixa atualizações disponíveis"""
        self.run_in_thread(self._download_updates)
    
    def _download_updates(self):
        self.status_var.set("Baixando atualizações...")
        self.log_message("="*50)
        self.log_message("BAIXANDO ATUALIZAÇÕES")
        self.log_message("="*50)
        
        if self.windows_version in ['7', '8', '8.1']:
            # Para versões antigas, usa o processo padrão
            self.log_message("Para Windows 7/8/8.1, use o Windows Update padrão para baixar")
            success = self.run_command("wuapp.exe")
        else:
            # Para Windows 10/11
            success = self.run_command("Install-WindowsUpdate -AcceptAll -DownloadOnly", timeout=1200)
        
        if success:
            self.log_message("Download de atualizações concluído!")
            self.status_var.set("Download concluído")
        else:
            self.log_message("Falha no download de atualizações")
            self.status_var.set("Falha no download")
    
    def install_updates(self):
        """Instala atualizações baixadas"""
        self.run_in_thread(self._install_updates)
    
    def _install_updates(self):
        self.status_var.set("Instalando atualizações...")
        self.log_message("="*50)
        self.log_message("INSTALANDO ATUALIZAÇÕES")
        self.log_message("="*50)
        
        if self.windows_version in ['7', '8', '8.1']:
            self.log_message("Para Windows 7/8/8.1, use o Windows Update padrão para instalar")
            success = self.run_command("wuapp.exe")
        else:
            success = self.run_command("Install-WindowsUpdate -AcceptAll", timeout=1800)
        
        if success:
            self.log_message("Instalação de atualizações concluída!")
            self.status_var.set("Instalação concluída - Reinicialização pode ser necessária")
            
            # Perguntar sobre reinicialização
            if messagebox.askyesno("Reinicializar", "Deseja reiniciar o computador agora para concluir a instalação?"):
                self.run_command("shutdown /r /t 30 /c \"Reinicializando para concluir atualizações\"")
        else:
            self.log_message("Falha na instalação de atualizações")
            self.status_var.set("Falha na instalação")
    
    def force_update(self):
        """Força uma atualização completa"""
        self.run_in_thread(self._force_update)
    
    def _force_update(self):
        self.status_var.set("Forçando atualização completa...")
        self.log_message("="*50)
        self.log_message("INICIANDO ATUALIZAÇÃO FORÇADA")
        self.log_message("="*50)
        
        if not messagebox.askyesno("Confirmar", 
                                  "Deseja realmente forçar a atualização completa?\nIsso pode levar muito tempo e exigir reinicialização."):
            return
        
        # Parar serviços do Windows Update
        self.log_message("Parando serviços do Windows Update...")
        self.run_command("net stop wuauserv")
        self.run_command("net stop bits")
        self.run_command("net stop cryptSvc")
        self.run_command("net stop msiserver")
        
        # Limpar cache
        self.log_message("Limpando cache do Windows Update...")
        self.run_command("rmdir /s /q C:\\Windows\\SoftwareDistribution")
        self.run_command("rmdir /s /q C:\\Windows\\System32\\catroot2")
        
        # Reiniciar serviços
        self.log_message("Reiniciando serviços...")
        self.run_command("net start wuauserv")
        self.run_command("net start bits")
        self.run_command("net start cryptSvc")
        self.run_command("net start msiserver")
        
        # Registrar DLLs importantes
        self.log_message("Registrando DLLs do sistema...")
        self.run_command("regsvr32.exe /s atl.dll")
        self.run_command("regsvr32.exe /s urlmon.dll")
        self.run_command("regsvr32.exe /s mshtml.dll")
        self.run_command("regsvr32.exe /s shdocvw.dll")
        self.run_command("regsvr32.exe /s browseui.dll")
        self.run_command("regsvr32.exe /s jscript.dll")
        self.run_command("regsvr32.exe /s vbscript.dll")
        self.run_command("regsvr32.exe /s scrrun.dll")
        self.run_command("regsvr32.exe /s msxml.dll")
        self.run_command("regsvr32.exe /s msxml3.dll")
        self.run_command("regsvr32.exe /s msxml6.dll")
        self.run_command("regsvr32.exe /s actxprxy.dll")
        self.run_command("regsvr32.exe /s softpub.dll")
        self.run_command("regsvr32.exe /s wintrust.dll")
        self.run_command("regsvr32.exe /s dssenh.dll")
        self.run_command("regsvr32.exe /s rsaenh.dll")
        self.run_command("regsvr32.exe /s gpkcsp.dll")
        self.run_command("regsvr32.exe /s sccbase.dll")
        self.run_command("regsvr32.exe /s slbcsp.dll")
        self.run_command("regsvr32.exe /s cryptdlg.dll")
        self.run_command("regsvr32.exe /s oleaut32.dll")
        self.run_command("regsvr32.exe /s ole32.dll")
        self.run_command("regsvr32.exe /s shell32.dll")
        self.run_command("regsvr32.exe /s initpki.dll")
        self.run_command("regsvr32.exe /s wuapi.dll")
        self.run_command("regsvr32.exe /s wuaueng.dll")
        self.run_command("regsvr32.exe /s wuaueng1.dll")
        self.run_command("regsvr32.exe /s wucltui.dll")
        self.run_command("regsvr32.exe /s wups.dll")
        self.run_command("regsvr32.exe /s wups2.dll")
        self.run_command("regsvr32.exe /s wuweb.dll")
        self.run_command("regsvr32.exe /s qmgr.dll")
        self.run_command("regsvr32.exe /s qmgrprxy.dll")
        
        # Redefinir políticas do Windows Update
        self.log_message("Redefinindo políticas do Windows Update...")
        self.run_command("powershell -Command \"Remove-ItemProperty -Path HKLM:\\SOFTWARE\\Policies\\Microsoft\\Windows\\WindowsUpdate -Name * -ErrorAction SilentlyContinue\"")
        self.run_command("powershell -Command \"Remove-ItemProperty -Path HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\WindowsUpdate\\Services\\Default -Name * -ErrorAction SilentlyContinue\"")
        
        # Verificar e reparar arquivos de sistema
        self.log_message("Verificando integridade do sistema...")
        self.run_command("sfc /scannow", timeout=1800)
        
        # Verificar e reparar imagem do sistema
        self.log_message("Verificando imagem do sistema...")
        self.run_command("DISM /Online /Cleanup-Image /RestoreHealth", timeout=2400)
        
        # Forçar verificação de atualizações
        self.log_message("Forçando verificação de atualizações...")
        self.run_command("UsoClient StartScan", timeout=600)
        
        self.log_message("Atualização forçada concluída!")
        self.status_var.set("Atualização forçada concluída")
        
        # Oferecer para verificar atualizações novamente
        if messagebox.askyesno("Concluído", "Atualização forçada concluída. Deseja verificar atualizações agora?"):
            self.check_updates()
    
    def clean_cache(self):
        """Limpa o cache do Windows Update"""
        self.run_in_thread(self._clean_cache)
    
    def _clean_cache(self):
        self.status_var.set("Limpando cache...")
        self.log_message("="*50)
        self.log_message("LIMPANDO CACHE DO WINDOWS UPDATE")
        self.log_message("="*50)
        
        # Parar serviços
        self.run_command("net stop wuauserv")
        self.run_command("net stop bits")
        self.run_command("net stop cryptSvc")
        
        # Limpar diretórios
        self.run_command("rmdir /s /q C:\\Windows\\SoftwareDistribution")
        self.run_command("rmdir /s /q C:\\Windows\\System32\\catroot2")
        
        # Reiniciar serviços
        self.run_command("net start wuauserv")
        self.run_command("net start bits")
        self.run_command("net start cryptSvc")
        
        self.log_message("Limpeza de cache concluída!")
        self.status_var.set("Cache limpo")
    
    def fix_windows_update(self):
        """Repara problemas do Windows Update"""
        self.run_in_thread(self._fix_windows_update)
    
    def _fix_windows_update(self):
        self.status_var.set("Reparando Windows Update...")
        self.log_message("="*50)
        self.log_message("REPARANDO WINDOWS UPDATE")
        self.log_message("="*50)
        
        # Executar solução de problemas Microsoft
        self.log_message("Executando solução de problemas do Windows Update...")
        self.run_command("msdt /id WindowsUpdateDiagnostic")
        
        self.log_message("Reparo do Windows Update concluído!")
        self.status_var.set("Reparo concluído")

def main():
    """Função principal"""
    # Verificar se é Windows
    if platform.system() != "Windows":
        messagebox.showerror("Erro", "Este programa é apenas para sistemas Windows.")
        return
    
    root = tk.Tk()
    app = WindowsUpdateForcer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
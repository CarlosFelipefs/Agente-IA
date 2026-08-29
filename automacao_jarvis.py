import os
import shutil
import webbrowser
import zipfile
import subprocess
import json
import uuid
import time
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
import screen_brightness_control as sbc

class JarvisControl:
    def __init__(self):
        self.shortcuts = {
            "youtube": "https://www.youtube.com",
            "github": "https://www.github.com",
            "chatgpt": "https://chat.openai.com",
            "google": "https://www.google.com",
            "instagram": "https://www.instagram.com"
        }

    # --- Manipulação de Arquivos e Pastas ---

    def cria_pasta(self, caminho):
        try:
            caminho = caminho.strip('\'"')
            caminho = os.path.expanduser(caminho)
            # Se o caminho não for absoluto, salva na Área de Trabalho
            if not os.path.isabs(caminho):
                desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
                caminho = os.path.join(desktop, caminho)
                
            caminho_abs = os.path.abspath(caminho)
            os.makedirs(caminho_abs, exist_ok=True)
            return f"Pasta criada com sucesso no caminho exato: {caminho_abs}"
        except Exception as e:
            return f"Erro ao criar pasta: {str(e)}"

    def deletar_arquivo(self, caminho):
        try:
            caminho = caminho.strip('\'"')
            caminho = os.path.expanduser(caminho)
            if not os.path.isabs(caminho):
                desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
                caminho = os.path.join(desktop, caminho)
                
            caminho = os.path.abspath(caminho)

            if os.path.isfile(caminho):
                os.remove(caminho)
                return f"Arquivo {caminho} deletado."
            elif os.path.isdir(caminho):
                shutil.rmtree(caminho)
                return f"Diretório {caminho} deletado."
            else:
                return f"Caminho não encontrado: {caminho}"
        except Exception as e:
            return f"Erro ao deletar item: {str(e)}"

    def limpar_diretorio(self, caminho):
        try:
            caminho = caminho.strip('\'"')
            if os.path.exists(caminho):
                for item in os.listdir(caminho):
                    item_path = os.path.join(caminho, item)
                    if os.path.isfile(item_path):
                        os.remove(item_path)
                    elif os.path.isdir(item_path):
                        shutil.rmtree(item_path)
                return f"Diretório {caminho} limpo."
            return "Diretório não encontrado."
        except Exception as e:
            return f"Erro ao limpar diretório: {str(e)}"

    def mover_item(self, origem, destino):
        try:
            origem = origem.strip('\'"')
            destino = destino.strip('\'"')
            shutil.move(origem, destino)
            return f"Item movido de {origem} para {destino}."
        except Exception as e:
            return f"Erro ao mover item: {str(e)}"

    def copiar_item(self, origem, destino):
        try:
            origem = origem.strip('\'"')
            destino = destino.strip('\'"')
            if os.path.isdir(origem):
                shutil.copytree(origem, destino)
            else:
                shutil.copy2(origem, destino)
            return f"Item copiado de {origem} para {destino}."
        except Exception as e:
            return f"Erro ao copiar item: {str(e)}"

    def renomear_item(self, caminho, novo_nome):
        try:
            caminho = caminho.strip('\'"')
            novo_nome = novo_nome.strip('\'"')
            diretorio = os.path.dirname(caminho)
            novo_caminho = os.path.join(diretorio, novo_nome)
            os.rename(caminho, novo_caminho)
            return f"Item renomeado para {novo_nome}."
        except Exception as e:
            return f"Erro ao renomear item: {str(e)}"

    def organizar_pasta(self, caminho):
        try:
            caminho = caminho.strip('\'"')
            extensoes = {
                'Imagens': ['.jpg', '.jpeg', '.png', '.gif', '.bmp'],
                'Documentos': ['.pdf', '.doc', '.docx', '.txt', '.xlsx', '.pptx'],
                'Videos': ['.mp4', '.mkv', '.avi', '.mov'],
                'Musicas': ['.mp3', '.wav', '.flac'],
                'Compactados': ['.zip', '.rar', '.7z'],
                'Executaveis': ['.exe', '.msi']
            }

            for item in os.listdir(caminho):
                item_path = os.path.join(caminho, item)
                if os.path.isfile(item_path):
                    ext = os.path.splitext(item)[1].lower()
                    movido = False
                    for pasta, exts in extensoes.items():
                        if ext in exts:
                            pasta_destino = os.path.join(caminho, pasta)
                            os.makedirs(pasta_destino, exist_ok=True)
                            shutil.move(item_path, os.path.join(pasta_destino, item))
                            movido = True
                            break
                    if not movido:
                        pasta_outros = os.path.join(caminho, 'Outros')
                        os.makedirs(pasta_outros, exist_ok=True)
                        shutil.move(item_path, os.path.join(pasta_outros, item))
            return "Pasta organizada com sucesso."
        except Exception as e:
            return f"Erro ao organizar pasta: {str(e)}"

    def compactar_pasta(self, caminho):
        try:
            caminho = caminho.strip('\'"')
            nome_zip = caminho + ".zip"
            shutil.make_archive(caminho, 'zip', caminho)
            return f"Pasta compactada em: {nome_zip}"
        except Exception as e:
            return f"Erro ao compactar pasta: {str(e)}"

    # --- Controle de Sistema ---

    def controle_volume(self, nivel):
        """Define o volume entre 0 e 100"""
        try:
            nivel = max(0, min(100, int(nivel)))
            import comtypes
            comtypes.CoInitialize()
            devices = AudioUtilities.GetSpeakers()
            volume = devices.EndpointVolume
            # O pycaw usa escala de 0.0 a 1.0 (ou decibéis)
            volume.SetMasterVolumeLevelScalar(nivel / 100, None)
            return f"Volume ajustado para {nivel}%."
        except Exception as e:
            return f"Erro ao ajustar volume: {str(e)}"

    def controle_brilho(self, nivel):
        """Define o brilho entre 0 e 100"""
        try:
            nivel = max(0, min(100, int(nivel)))
            sbc.set_brightness(nivel)
            return f"Brilho ajustado para {nivel}%."
        except Exception as e:
            return f"Erro ao ajustar brilho: {str(e)}"

    def abrir_aplicativo(self, nome_app):
        """Abre um aplicativo no sistema pelo nome."""
        try:
            apps = {
                "bloco de notas": "notepad.exe",
                "calculadora": "calc.exe",
                "paint": "mspaint.exe",
                "cmd": "cmd.exe",
                "navegador": "start msedge",
                "word": "start winword",
                "excel": "start excel",
                "powerpoint": "start powerpnt",
                "explorador de arquivos": "explorer.exe",
                "configuracoes": "start ms-settings:"
            }
            comando = apps.get(nome_app.lower())
            if comando:
                if comando.startswith("start "):
                    # Extrai o nome do executável depois de 'start '
                    executavel = comando.replace("start ", "", 1).strip()
                    try:
                        os.startfile(executavel)
                    except FileNotFoundError:
                        # Se startfile falhar (ex: ms-settings:), tentamos o subprocess de forma detachada
                        subprocess.Popen(['cmd', '/c', 'start', '', executavel], shell=True)
                else:
                    # Aplicativos normais (.exe)
                    subprocess.Popen(comando, shell=False)
                return f"Abrindo o aplicativo {nome_app}."
            else:
                # Tenta abrir pelo nome diretamente usando startfile ou fallback com shell
                try:
                    os.startfile(nome_app)
                except Exception:
                    subprocess.Popen(['cmd', '/c', 'start', '', nome_app], shell=True)
                return f"Tentando abrir o aplicativo {nome_app}."
        except Exception as e:
            return f"Erro ao abrir aplicativo: {str(e)}"

    def atalhos_navegacao(self, site):
        try:
            url = self.shortcuts.get(site.lower())
            if url:
                os.startfile(url)
                return f"Abrindo {site}."
            return "Site não cadastrado nos atalhos."
        except Exception as e:
            return f"Erro ao abrir site: {str(e)}"

    def pesquisar_no_google(self, termo):
        try:
            import urllib.parse
            termo_url = urllib.parse.quote_plus(termo)
            url = f"https://www.google.com/search?q={termo_url}"
            os.startfile(url)
            return f"Pesquisando por {termo} no Google."
        except Exception as e:
            return f"Erro ao pesquisar: {str(e)}"

    def energia_pc(self, acao):
        try:
            if acao == "desligar":
                os.system("shutdown /s /t 1")
                return "Desligando o computador."
            elif acao == "reiniciar":
                os.system("shutdown /r /t 1")
                return "Reiniciando o computador."
            elif acao == "bloquear":
                # Rundll32 para bloquear no Windows
                subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
                return "Computador bloqueado."
            return "Ação de energia inválida."
        except Exception as e:
            return f"Erro ao executar comando de energia: {str(e)}"

    # --- Agente de Código por Voz (Configurações, Leitura, Edição e Git) ---

    CAMINHO_CONFIG_CODIGO = os.path.join(
        os.path.expanduser("~"), ".jarvis", "codigo_config.json"
    )

    COMANDOS_BLOQUEADOS = [
        "push", "reset --hard", "rm -rf", "checkout -f",
        "clean -fd", "branch -d", "branch -D", "format",
        "shutdown", "del /f", "del /s",
    ]

    TEMPO_EXPIRACAO_ACAO_SEGUNDOS = 10 * 60  # 10 minutos

    def _garantir_pasta_config(self):
        pasta = os.path.dirname(self.CAMINHO_CONFIG_CODIGO)
        os.makedirs(pasta, exist_ok=True)

    def _carregar_config_codigo(self):
        self._garantir_pasta_config()
        if not os.path.isfile(self.CAMINHO_CONFIG_CODIGO):
            return {}
        try:
            with open(self.CAMINHO_CONFIG_CODIGO, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _salvar_config_codigo(self, config: dict):
        self._garantir_pasta_config()
        with open(self.CAMINHO_CONFIG_CODIGO, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

    def definir_projeto_ativo(self, caminho: str) -> str:
        """Define qual pasta de projeto o agente vai usar para ler/editar código."""
        try:
            caminho = caminho.strip('\'"')
            caminho = os.path.expanduser(caminho)
            caminho_abs = os.path.abspath(caminho)

            if not os.path.isdir(caminho_abs):
                return f"Não encontrei a pasta '{caminho_abs}'. Confere o caminho e tenta de novo."

            config = self._carregar_config_codigo()
            config["projeto_ativo"] = caminho_abs
            self._salvar_config_codigo(config)

            if not hasattr(self, "_acoes_pendentes"):
                self._acoes_pendentes = {}

            return f"Projeto ativo definido para: {caminho_abs}"
        except Exception as e:
            return f"Erro ao definir projeto ativo: {str(e)}"

    def obter_projeto_ativo(self):
        config = self._carregar_config_codigo()
        return config.get("projeto_ativo")

    def _resolver_caminho_seguro(self, caminho_relativo: str) -> str:
        """Garante que o caminho fica DENTRO do projeto ativo (bloqueia ../.. etc)."""
        projeto = self.obter_projeto_ativo()
        if not projeto:
            raise ValueError(
                "Nenhum projeto ativo definido. Diga primeiro qual pasta devo usar."
            )

        projeto_abs = os.path.abspath(projeto)
        alvo_abs = os.path.abspath(os.path.join(projeto_abs, caminho_relativo.strip('\'"')))

        if alvo_abs != projeto_abs and not alvo_abs.startswith(projeto_abs + os.sep):
            raise ValueError(
                "Esse caminho sai da pasta do projeto ativo — bloqueado por segurança."
            )

        return alvo_abs

    def listar_arquivos_projeto(self, subpasta: str = ".") -> str:
        try:
            caminho_abs = self._resolver_caminho_seguro(subpasta)
            if not os.path.isdir(caminho_abs):
                return f"'{subpasta}' não é uma pasta válida dentro do projeto."

            itens = sorted(os.listdir(caminho_abs))
            ignorar = {"node_modules", ".git", "__pycache__", ".venv", "venv"}
            itens = [i for i in itens if i not in ignorar]

            if not itens:
                return f"A pasta '{subpasta}' está vazia."

            return f"Conteúdo de '{subpasta}': " + ", ".join(itens)
        except ValueError as e:
            return str(e)
        except Exception as e:
            return f"Erro ao listar arquivos: {str(e)}"

    def ler_arquivo_projeto(self, caminho_relativo: str) -> str:
        try:
            caminho_abs = self._resolver_caminho_seguro(caminho_relativo)
            if not os.path.isfile(caminho_abs):
                return f"Arquivo '{caminho_relativo}' não encontrado no projeto ativo."

            with open(caminho_abs, "r", encoding="utf-8", errors="ignore") as f:
                conteudo = f.read()

            limite = 6000
            if len(conteudo) > limite:
                conteudo = conteudo[:limite] + "\n\n[...conteúdo truncado, arquivo maior que o limite...]"

            return conteudo
        except ValueError as e:
            return str(e)
        except Exception as e:
            return f"Erro ao ler arquivo: {str(e)}"

    def _rodar_git(self, args: list, cwd: str):
        return subprocess.run(
            ["git"] + args, cwd=cwd, capture_output=True, text=True, timeout=30
        )

    def _e_repositorio_git(self, caminho: str) -> bool:
        return os.path.isdir(os.path.join(caminho, ".git"))

    def criar_checkpoint_git(self, mensagem: str = "checkpoint automático") -> str:
        projeto = self.obter_projeto_ativo()
        if not projeto:
            return "Nenhum projeto ativo — checkpoint ignorado."

        if not self._e_repositorio_git(projeto):
            return (
                "Aviso: essa pasta não é um repositório git, então não dá para "
                "criar um checkpoint. Recomendo rodar 'git init' nela antes de continuar."
            )

        try:
            status = self._rodar_git(["status", "--porcelain"], cwd=projeto)
            if not status.stdout.strip():
                return "Nada para commitar (projeto já estava limpo)."

            self._rodar_git(["add", "-A"], cwd=projeto)
            commit = self._rodar_git(
                ["commit", "-m", f"checkpoint automático: {mensagem}"], cwd=projeto
            )
            if commit.returncode == 0:
                return f"Checkpoint git criado: {mensagem}"
            return f"Checkpoint não foi criado: {commit.stderr.strip()}"
        except Exception as e:
            return f"Erro ao criar checkpoint git: {str(e)}"

    def commit_final_git(self, mensagem: str) -> str:
        """Commit manual, chamado por comando de voz explícito (ex: 'cria um commit')."""
        return self.criar_checkpoint_git(mensagem)

    def _acoes_pendentes_dict(self):
        if not hasattr(self, "_acoes_pendentes"):
            self._acoes_pendentes = {}
        return self._acoes_pendentes

    def _limpar_acoes_expiradas(self):
        pendentes = self._acoes_pendentes_dict()
        agora = time.time()
        expiradas = [
            aid for aid, acao in pendentes.items()
            if agora - acao.get("criada_em", 0) > self.TEMPO_EXPIRACAO_ACAO_SEGUNDOS
        ]
        for aid in expiradas:
            del pendentes[aid]

    def propor_edicao_arquivo(self, caminho_relativo: str, novo_conteudo: str, descricao: str = "") -> str:
        try:
            self._limpar_acoes_expiradas()
            caminho_abs = self._resolver_caminho_seguro(caminho_relativo)

            existe = os.path.isfile(caminho_abs)
            conteudo_atual = ""
            if existe:
                with open(caminho_abs, "r", encoding="utf-8", errors="ignore") as f:
                    conteudo_atual = f.read()

            acao_id = str(uuid.uuid4())[:6]
            self._acoes_pendentes_dict()[acao_id] = {
                "tipo": "edicao",
                "caminho": caminho_abs,
                "conteudo_novo": novo_conteudo,
                "existia": existe,
                "criada_em": time.time(),
            }

            linhas_atual = len(conteudo_atual.splitlines())
            linhas_novo = len(novo_conteudo.splitlines())
            tipo_arquivo = "arquivo existente" if existe else "arquivo novo"

            resumo = descricao.strip() + " " if descricao.strip() else ""
            return (
                f"{resumo}Proposta de edição em '{caminho_relativo}' ({tipo_arquivo}): "
                f"{linhas_atual} linhas atuais para {linhas_novo} linhas novas. "
                f"Código de confirmação: {acao_id}. "
                f"Peça ao usuário para confirmar antes de aplicar."
            )
        except ValueError as e:
            return str(e)
        except Exception as e:
            return f"Erro ao propor edição: {str(e)}"

    def propor_comando(self, comando: str) -> str:
        try:
            self._limpar_acoes_expiradas()
            projeto = self.obter_projeto_ativo()
            if not projeto:
                return "Nenhum projeto ativo definido. Diga qual pasta devo usar primeiro."

            comando_lower = comando.lower()
            for bloqueado in self.COMANDOS_BLOQUEADOS:
                if bloqueado in comando_lower:
                    return (
                        f"Comando bloqueado por segurança (contém '{bloqueado}'). "
                        f"Não vou propor isso nem com confirmação."
                    )

            acao_id = str(uuid.uuid4())[:6]
            self._acoes_pendentes_dict()[acao_id] = {
                "tipo": "comando",
                "comando": comando,
                "cwd": projeto,
                "criada_em": time.time(),
            }

            return (
                f"Proposta de comando: '{comando}' na pasta do projeto ativo. "
                f"Código de confirmação: {acao_id}. "
                f"Peça ao usuário para confirmar antes de executar."
            )
        except Exception as e:
            return f"Erro ao propor comando: {str(e)}"

    def confirmar_acao_pendente(self, codigo_confirmacao: str) -> str:
        try:
            self._limpar_acoes_expiradas()
            codigo_confirmacao = codigo_confirmacao.strip()
            pendentes = self._acoes_pendentes_dict()
            acao = pendentes.pop(codigo_confirmacao, None)

            if not acao:
                return (
                    "Não encontrei essa ação pendente. Ela pode ter expirado "
                    "(10 minutos) ou já ter sido executada."
                )

            if acao["tipo"] == "edicao":
                checkpoint_msg = self.criar_checkpoint_git(
                    f"antes de editar {os.path.basename(acao['caminho'])}"
                )
                os.makedirs(os.path.dirname(acao["caminho"]), exist_ok=True)
                with open(acao["caminho"], "w", encoding="utf-8") as f:
                    f.write(acao["conteudo_novo"])
                return f"Arquivo atualizado com sucesso. ({checkpoint_msg})"

            elif acao["tipo"] == "comando":
                checkpoint_msg = self.criar_checkpoint_git("antes de rodar comando")
                resultado = subprocess.run(
                    acao["comando"],
                    shell=True,
                    cwd=acao["cwd"],
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                saida = resultado.stdout.strip()[-1200:]
                if resultado.returncode != 0:
                    saida += "\n[ERRO] " + resultado.stderr.strip()[-800:]

                return (
                    f"Comando executado (código de saída {resultado.returncode}). "
                    f"({checkpoint_msg}) Resultado: {saida or '(sem saída)'}"
                )

            return "Tipo de ação desconhecido."
        except Exception as e:
            return f"Erro ao confirmar ação: {str(e)}"

    def cancelar_acao_pendente(self, codigo_confirmacao: str) -> str:
        pendentes = self._acoes_pendentes_dict()
        codigo_confirmacao = codigo_confirmacao.strip()
        if codigo_confirmacao in pendentes:
            del pendentes[codigo_confirmacao]
            return "Ação cancelada."
        return "Não encontrei essa ação pendente para cancelar."

if __name__ == "__main__":
    # Teste rápido de caminhos dinâmicos
    user_home = os.path.expanduser('~')
    print(f"Home do usuário detectada: {user_home}")
    jarvis = JarvisControl()
    # jarvis.atalhos_navegacao("github")

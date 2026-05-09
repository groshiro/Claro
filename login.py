import customtkinter as ctk
import psycopg2
import bcrypt
from PIL import Image, ImageTk
from tkinter import messagebox, ttk
import os
import ctypes
import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Configurações globais de aparência
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# --- UTILITÁRIOS ---
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class SistemaClaroDesktop(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Controle de Incidentes - Claro")
        self.geometry("1400x900")
        self.configurar_identidade()

        self.db_config = {
            "host": "dpg-d4rrpu24d50c73b2ia50-a.oregon-postgres.render.com",
            "port": "5432",
            "database": "claro_7re0",
            "user": "usuario",
            "password": "InEB0P4jhfSXIbjEIOD7TJy8ZPcrBB5l"
        }

        self.usuario_logado = None
        self.permissao_logado = None
        self.pagina_atual = 0
        self.itens_por_pagina = 100

        self.mostrar_tela_login()

    def configurar_identidade(self):
        try:
            caminho_ico = resource_path("claro.ico")
            appid = 'claro.gestao.tecnica.v1'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(appid)
            if os.path.exists(caminho_ico):
                self.iconbitmap(caminho_ico)
        except:
            pass

    def conectar_db(self):
        try:
            conn = psycopg2.connect(**self.db_config, sslmode='require')
            conn.set_client_encoding('UTF8')
            return conn
        except Exception as e:
            messagebox.showerror("Erro", f"Conexão falhou: {e}")
            return None

    def colocar_fundo(self):
        try:
            img_pil = Image.open(resource_path("claro-operadora.jpg"))
            self.bg_img_data = ctk.CTkImage(img_pil, size=(1400, 900))
            self.bg_label = ctk.CTkLabel(self, image=self.bg_img_data, text="")
            self.bg_label.place(relwidth=1, relheight=1)
        except:
            self.configure(fg_color="#f2f2f2")

    def mostrar_tela_login(self):
        for widget in self.winfo_children(): widget.destroy()
        self.colocar_fundo()

        self.frame_login = ctk.CTkFrame(self, width=420, height=650, corner_radius=20, fg_color="white", border_width=1,
                                        border_color="#d1d1d1")
        self.frame_login.place(relx=0.5, rely=0.5, anchor="center")
        self.frame_login.pack_propagate(False)

        try:
            img_logo_pil = Image.open(resource_path("claro.png"))
            img_logo_login = ctk.CTkImage(img_logo_pil, size=(120, 50))
            ctk.CTkLabel(self.frame_login, image=img_logo_login, text="").pack(pady=(30, 10))
        except:
            ctk.CTkLabel(self.frame_login, text="CLARO", font=("Segoe UI", 30, "bold"), text_color="#e02810").pack(
                pady=(30, 10))

        ctk.CTkLabel(self.frame_login, text="Bem-vindo!!", font=("Segoe UI", 24, "bold"), text_color="#333").pack(
            pady=(5, 5))

        self.ent_user = ctk.CTkEntry(self.frame_login, placeholder_text="Usuário", width=320, height=50,
                                     corner_radius=10)
        self.ent_user.pack(pady=10, padx=40)
        self.ent_pass = ctk.CTkEntry(self.frame_login, placeholder_text="Senha", show="*", width=320, height=50,
                                     corner_radius=10)
        self.ent_pass.pack(pady=10, padx=40)

        ctk.CTkButton(self.frame_login, text="ENTRAR NO SISTEMA", fg_color="#e02810", hover_color="#b01f0c",
                      font=("Segoe UI", 14, "bold"), width=320, height=55, corner_radius=10,
                      command=self.validar_login).pack(pady=(25, 15), padx=40)

        link_redefinir = ctk.CTkLabel(self.frame_login, text="Esqueceu a senha? Redefinir", font=("Segoe UI", 12),
                                      text_color="#e02810", cursor="hand2")
        link_redefinir.pack();
        link_redefinir.bind("<Button-1>", lambda e: self.abrir_redefinir_senha())

        link_novo_user = ctk.CTkLabel(self.frame_login, text="Criar Novo Usuário", font=("Segoe UI", 12, "bold"),
                                      text_color="#333", cursor="hand2")
        link_novo_user.pack(pady=10);
        link_novo_user.bind("<Button-1>", lambda e: self.abrir_criar_usuario())

    def mostrar_dashboard(self):
        for widget in self.winfo_children(): widget.destroy()
        self.colocar_fundo()

        # Header
        self.header = ctk.CTkFrame(self, height=70, fg_color="#e02810", corner_radius=0)
        self.header.pack(fill="x")
        ctk.CTkLabel(self.header, text=f"LOGADO: {self.usuario_logado} | {self.permissao_logado}",
                     font=("Segoe UI", 16, "bold"), text_color="white").pack(side="left", padx=30)
        ctk.CTkButton(self.header, text="SAIR", command=self.mostrar_tela_login, width=80, fg_color="#333").pack(
            side="right", padx=30)

        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=10)

        # --- ESTATÍSTICAS ---
        self.stats_frame = ctk.CTkFrame(self.main_container, fg_color="white", corner_radius=15)
        self.stats_frame.pack(fill="x", pady=(0, 10))

        self.lbl_total_incid = ctk.CTkLabel(self.stats_frame, text="Contando...", font=("Segoe UI", 32, "bold"),
                                            text_color="#e02810")
        self.lbl_total_incid.pack(side="left", padx=40, pady=20)

        self.chart_container = ctk.CTkFrame(self.stats_frame, fg_color="transparent", height=200)
        self.chart_container.pack(side="right", fill="both", expand=True, padx=20)

        # --- BUSCA ---
        self.search_frame = ctk.CTkFrame(self.main_container, height=60, fg_color="white", corner_radius=10)
        self.search_frame.pack(fill="x", pady=10)
        self.ent_busca = ctk.CTkEntry(self.search_frame, placeholder_text="Busca Global...", width=350)
        self.ent_busca.pack(side="left", padx=15, pady=10)
        ctk.CTkButton(self.search_frame, text="PESQUISAR", command=self.resetar_e_buscar).pack(side="left")

        # --- TABELA ---
        self.table_frame = ctk.CTkFrame(self.main_container, fg_color="white", corner_radius=10)
        self.table_frame.pack(fill="both", expand=True)

        self.configurar_treeview()

        # --- PAGINAÇÃO (AQUI ESTÁ ELA!) ---
        self.pagination_frame = ctk.CTkFrame(self.main_container, height=50, fg_color="white", corner_radius=10)
        self.pagination_frame.pack(fill="x", pady=10)

        self.btn_ant = ctk.CTkButton(self.pagination_frame, text="<< Anterior", width=100, command=self.pagina_anterior)
        self.btn_ant.pack(side="left", padx=20, pady=10)

        self.lbl_paginacao = ctk.CTkLabel(self.pagination_frame, text=f"Página {self.pagina_atual + 1}",
                                          font=("Segoe UI", 12, "bold"), text_color="black")
        self.lbl_paginacao.pack(side="left", expand=True)

        self.btn_prox = ctk.CTkButton(self.pagination_frame, text="Próximo >>", width=100, command=self.proxima_pagina)
        self.btn_prox.pack(side="right", padx=20, pady=10)

        self.atualizar_estatisticas()
        self.carregar_dados_tabela()

    def configurar_treeview(self):
        self.colunas = ("ID", "Incidente", "Evento", "Endereço", "Área", "Região", "Site", "OTDR", "EDIT", "DEL")
        self.tree = ttk.Treeview(self.table_frame, columns=self.colunas, show="headings")
        vsb = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self.table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)

        for col in self.colunas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="center")
        self.tree.bind("<ButtonRelease-1>", self.clique_tabela)

    def atualizar_estatisticas(self):
        conn = self.conectar_db()
        if not conn: return
        try:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM public.controle")
            self.lbl_total_incid.configure(text=f"{cur.fetchone()[0]}\nINCIDENTES")
            cur.execute("SELECT area, COUNT(*) FROM public.controle GROUP BY area ORDER BY COUNT(*) DESC LIMIT 5")
            dados = cur.fetchall()
            if dados: self.gerar_grafico(dados)
        finally:
            conn.close()

    def gerar_grafico(self, dados):
        for widget in self.chart_container.winfo_children(): widget.destroy()
        labels = [d[0] if d[0] else "N/A" for d in dados]
        valores = [d[1] for d in dados]
        fig, ax = plt.subplots(figsize=(4, 2), dpi=100)
        ax.pie(valores, labels=labels, autopct='%1.1f%%', colors=['#e02810', '#333', '#777', '#ccc', '#ff4d4d'])
        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        canvas.draw();
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    def carregar_dados_tabela(self):
        self.tree.delete(*self.tree.get_children())
        termo = self.ent_busca.get().strip()
        offset = self.pagina_atual * self.itens_por_pagina
        conn = self.conectar_db()
        if not conn: return
        try:
            cur = conn.cursor()
            sql = "SELECT id, incidente, evento, endereco, area, regiao, site, otdr FROM public.controle"
            if termo:
                filtro = " WHERE (COALESCE(incidente,'') || COALESCE(site,'') || COALESCE(endereco,'')) ILIKE %s"
                cur.execute(sql + filtro + " LIMIT %s OFFSET %s", (f'%{termo}%', self.itens_por_pagina, offset))
            else:
                cur.execute(sql + " ORDER BY id DESC LIMIT %s OFFSET %s", (self.itens_por_pagina, offset))
            for row in cur.fetchall():
                self.tree.insert("", "end", values=row + ("✎ EDIT", "✖ DEL"))
            self.lbl_paginacao.configure(text=f"Página {self.pagina_atual + 1}")
        finally:
            conn.close()

    def proxima_pagina(self):
        self.pagina_atual += 1
        self.carregar_dados_tabela()

    def pagina_anterior(self):
        if self.pagina_atual > 0:
            self.pagina_atual -= 1
            self.carregar_dados_tabela()

    def resetar_e_buscar(self):
        self.pagina_atual = 0
        self.carregar_dados_tabela()

    def validar_login(self):
        u, p = self.ent_user.get(), self.ent_pass.get()
        conn = self.conectar_db()
        if not conn: return
        cur = conn.cursor()
        cur.execute("SELECT nome, senha_hash, nivel_permissao FROM public.usuario WHERE login = %s", (u,))
        res = cur.fetchone()
        if res and bcrypt.checkpw(p.encode('utf-8'), res[1].encode('utf-8') if isinstance(res[1], str) else res[1]):
            self.usuario_logado, self.permissao_logado = res[0], res[2].upper()
            self.mostrar_dashboard()
        else:
            messagebox.showerror("Erro", "Dados inválidos")
        conn.close()

    def clique_tabela(self, event):
        item = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)
        if not item: return
        val = self.tree.item(item, "values")
        if col == "#9":
            self.abrir_janela_edicao(val)
        elif col == "#10" and self.permissao_logado == "ADMIN":
            if messagebox.askyesno("Confirmar", "Excluir?"): self.excluir_registro(val[0])

    def abrir_redefinir_senha(self):
        janela = ctk.CTkToplevel(self)
        janela.title("Reset")
        janela.geometry("400x300")
        janela.attributes("-topmost", True)
        e_log = ctk.CTkEntry(janela, placeholder_text="Login", width=250);
        e_log.pack(pady=20)
        e_pas = ctk.CTkEntry(janela, placeholder_text="Nova Senha", show="*", width=250);
        e_pas.pack(pady=10)

        def reset():
            h = bcrypt.hashpw(e_pas.get().encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            c = self.conectar_db();
            cur = c.cursor()
            cur.execute("UPDATE public.usuario SET senha_hash=%s WHERE login=%s", (h, e_log.get()))
            c.commit();
            c.close();
            janela.destroy();
            messagebox.showinfo("OK", "Senha Alterada")

        ctk.CTkButton(janela, text="ATUALIZAR", command=reset).pack(pady=20)

    def abrir_criar_usuario(self):
        janela = ctk.CTkToplevel(self)
        janela.title("Novo")
        janela.geometry("400x400")
        janela.attributes("-topmost", True)
        e_nom = ctk.CTkEntry(janela, placeholder_text="Nome", width=250);
        e_nom.pack(pady=10)
        e_log = ctk.CTkEntry(janela, placeholder_text="Login", width=250);
        e_log.pack(pady=10)
        e_pas = ctk.CTkEntry(janela, placeholder_text="Senha", show="*", width=250);
        e_pas.pack(pady=10)

        def save():
            h = bcrypt.hashpw(e_pas.get().encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            c = self.conectar_db();
            cur = c.cursor()
            cur.execute(
                "INSERT INTO public.usuario (nome, login, senha_hash, nivel_permissao) VALUES (%s,%s,%s,'VIEW')",
                (e_nom.get(), e_log.get(), h))
            c.commit();
            c.close();
            janela.destroy();
            messagebox.showinfo("OK", "Usuário Criado")

        ctk.CTkButton(janela, text="CADASTRAR", command=save).pack(pady=20)

    def abrir_janela_edicao(self, valores):
        janela = ctk.CTkToplevel(self)
        janela.title("Editar")
        janela.geometry("500x600")
        janela.attributes("-topmost", True)
        campos = ["Incidente", "Evento", "Endereço", "Área", "Região", "Site", "OTDR"]
        ents = {}
        for i, n in enumerate(campos):
            ctk.CTkLabel(janela, text=n).pack()
            e = ctk.CTkEntry(janela, width=300);
            e.insert(0, valores[i + 1]);
            e.pack();
            ents[n] = e

        def salvar():
            c = self.conectar_db();
            cur = c.cursor()
            sql = "UPDATE public.controle SET incidente=%s, evento=%s, endereco=%s, area=%s, regiao=%s, site=%s, otdr=%s WHERE id=%s"
            cur.execute(sql, (ents["Incidente"].get(), ents["Evento"].get(), ents["Endereço"].get(), ents["Área"].get(),
                              ents["Região"].get(), ents["Site"].get(), ents["OTDR"].get(), valores[0]))
            c.commit();
            c.close();
            janela.destroy();
            self.carregar_dados_tabela();
            self.atualizar_estatisticas()

        ctk.CTkButton(janela, text="SALVAR", command=salvar).pack(pady=20)

    def excluir_registro(self, id_reg):
        c = self.conectar_db();
        cur = c.cursor()
        cur.execute("DELETE FROM public.controle WHERE id=%s", (id_reg,))
        c.commit();
        c.close();
        self.carregar_dados_tabela();
        self.atualizar_estatisticas()


if __name__ == "__main__":
    app = SistemaClaroDesktop()
    app.mainloop()
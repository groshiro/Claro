🛰️ Sistema de Controle de Incidentes - Claro
Este é um sistema desktop robusto desenvolvido para a gestão, monitoramento e análise de incidentes técnicos. O projeto foi construído com foco em performance, segurança de dados e uma interface de usuário moderna inspirada em sistemas web (estilo PHP/Bootstrap).

🚀 Funcionalidades
Painel de Estatísticas (Dashboard): Visualização em tempo real do total de incidentes e gráficos de pizza (Matplotlib) com o Top 5 das áreas mais afetadas.

Gestão de Incidentes (CRUD): Visualização, edição e exclusão de registros com interface intuitiva.

Controle de Acesso: Sistema de login seguro com criptografia de senhas (bcrypt) e níveis de permissão (ADMIN/VIEW).

Busca Global Avançada: Filtro inteligente que vasculha todas as colunas do banco de dados simultaneamente.

Paginação de Dados: Navegação eficiente para lidar com grandes volumes de registros (30k+).

Interface Moderna: Desenvolvida com CustomTkinter para oferecer um visual Dark/Light moderno e responsivo.

🛠️ Tecnologias Utilizadas
Linguagem: Python 3.x

Interface Gráfica: CustomTkinter

Banco de Dados: PostgreSQL (Hospedado no Render)

Gráficos: Matplotlib

Segurança: Bcrypt (Hashing de senhas)

Manipulação de Imagens: Pillow (PIL)

Executável: PyInstaller (Empacotamento para Windows)

📦 Como rodar o projeto
Clone o repositório:

Bash
git clone https://github.com/seu-usuario/sistema-claro.git
Instale as dependências:

Bash
pip install customtkinter psycopg2-binary bcrypt Pillow matplotlib
Configure as imagens:
Certifique-se de que os arquivos claro.ico, claro.png e claro-operadora.jpg estão na pasta raiz do projeto.

Execute o sistema:

Bash
python login.py
🖼️ Preview da Interface
📝 Estrutura do Banco de Dados
O sistema utiliza duas tabelas principais no PostgreSQL:

public.usuario: Armazena credenciais e níveis de acesso.

public.controle: Armazena os dados técnicos dos incidentes (Incidente, Evento, Site, OTDR, etc).

✒️ Autor
Gilson Roberto Oshiro
www.linkedin.com/in/gison-roberto-oshiro-26b7b3163

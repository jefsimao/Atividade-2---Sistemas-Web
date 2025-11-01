🚚 Simulador Acadêmico de Logística
Este projeto simula, de forma didática, o fluxo básico de um sistema logístico: desde o recebimento de pedidos até a definição da melhor rota e atualização do status. Foi desenvolvido como exercício acadêmico com foco em clareza e manipulação de dados via arquivos JSON.

🧰 Pré-requisitos
- Python 3.10 ou superior
- Terminal compatível (PowerShell, Bash, etc.)
- Nenhuma biblioteca externa necessária

🗂 Estrutura do Projeto
|  |  | 
| functions/recebe_pedido.py |  | 
| functions/processa_rotas.py |  | 
| functions/atualiza_status_pedido.py |  | 
| scripts/simular.py |  | 
| scripts/lib/distancia.py |  | 
| data/events/ |  | 



▶️ Execução do Simulador
No terminal, acesse a pasta do projeto e execute:
python scripts/simular.py reset   # Limpa os dados simulados
python scripts/simular.py         # Executa o fluxo completo: pedido → rota → status


Exemplo de saída:
{
  "r1": {"ok": true,  "pedidoId": "p-0100"},
  "r2": {"ok": true,  "pedidoId": "p-0100", "rota": "R-PREMIUM-GALPAO-CENTRO"},
  "r3": {"ok": true,  "pedidoId": "p-0100", "status": "EM_ROTA"}
}


Execução por etapas:
python scripts/simular.py reset
python scripts/simular.py recebe   # Usa events/pedido.recebido.json
python scripts/simular.py rotas    # Calcula rota para o pedido na fila
python scripts/simular.py status   # Atualiza status com events/pedido.status.json



📍 Como a Rota é Determinada
- O sistema identifica o cliente e suas coordenadas em data/dynamodb/bancoClientes.json
- Lê os galpões disponíveis em data/dynamodb/bancoGalpoes.json
- Calcula a distância euclidiana:
dist=\sqrt{(lat_1-lat_2)^2+(lon_1-lon_2)^2}- Seleciona o galpão mais próximo
- Define o tipo de rota com base no valor do pedido:
- Acima de 150 → R-PREMIUM
- Até 150 → R-ECONOMICA
- Combina o tipo com o nome do galpão: exemplo R-PREMIUM-GALPAO-CENTRO
Toda a lógica de cálculo está em scripts/lib/distancia.py, e a integração ocorre em functions/processa_rotas.py.

📦 Arquivos Gerados
- data/filas/*.json: simula as filas de pedidos
- data/notificacoes/filaNotificacoes.json: registra notificações
- data/logs/TabelaLogs.json: armazena logs do processo
- data/dynamodb/bancoLogistico.json: guarda status, rota e galpão dos pedidos

🧪 Dicas para Testes
- Para simular outro tipo de rota, edite events/pedido.processado.json
- Para alterar posições geográficas, modifique bancoClientes.json e bancoGalpoes.json
- Os scripts da pasta functions/ podem ser executados diretamente no VS Code ou PowerShell, com caminho já configurado.
function temperature_client_node_mqtt()
clear
clc
% MATLAB Wi-Fi Cliente Node com Fechamento Limpo
clear client;

node_ip = "tcp://192.168.0.101"; 
node_port = 1883;
node_client_id = "matlab-pi";

fprintf("Tentando se conectar ao servidor NodeRed em %s:%d...\n", node_ip, node_port);
client = mqttclient(node_ip, Port=node_port,ClientID=node_client_id);
fprintf("Conectado com sucesso!\n");

subscribe(client,"teste/PI");
subscribe(client,"teste/PI/comando");
subscribe(client,"teste/PI/setpoint"); 


% =========================================================================
% CONFIGURAÇÃO DO FECHAMENTO LIMPO (onCleanup)
% =========================================================================
% Criamos um objeto que será destruído automaticamente quando o script parar.
% Quando destruído, ele executa a função anônima que limpa a conexão.
cleanupObj = onCleanup(@() limparConexao(client));
% =========================================================================


% Variáveis locais de controle
systemStatus = "OFF";
setpoint = 25.0;
currentTemp = 21.0;
ambientTemp = 21.0;

dt = 1.0;%0.05; % Taxa desejada (20Hz)

fprintf("Loop de controle iniciado. Pressione Ctrl+C para interromper com segurança.\n\n");

while true
    tic; 

    % 1. Executa a física do loop
    if strcmp(systemStatus, "ON")
        heatingRate = 0.1 * (setpoint - currentTemp);
        noise = (rand() - 0.5) * 0.05;
        currentTemp = currentTemp + heatingRate + noise;
    else
        coolingRate = 0.05 * (ambientTemp - currentTemp);
        currentTemp = currentTemp + coolingRate;
    end

    % 2. Envia os dados para o NodeRed
    payload = sprintf('{"setpoint":%.2f,"temperatura":%.2f,"erro":%.2f}', setpoint,currentTemp,setpoint - currentTemp);
    
    write(client, "teste/PI", payload);

    % 3. Verifica se há resposta do NodeRed
    
    response0 = read(client, "Topic","teste/PI/comando"); %lê o tópico do status
    if ~isempty(response0)
        systemStatus = response0.Data;
    else
        disp(response0);
    end
    response = read(client,"Topic","teste/PI/setpoint");
    if ~isempty(response)
        setpoint = str2double(response.Data);
    else
        disp(response)
    end
    
    fprintf("Status: %s | Target: %.1f | Temp: %.2f°C\n", systemStatus, setpoint, currentTemp);

    % Compensa o tempo gasto na rede para manter os 20Hz cravados
    tempoGasto = toc;
    if tempoGasto < dt
        pause(dt - tempoGasto); 
    end
end
end
% =========================================================================
% FUNÇÃO DE LIMPEZA
% =========================================================================
function limparConexao(tcpObj)
fprintf('\n[CLEANUP] Interrupção detectada! Fechando conexão TCP de forma limpa...\n');
try
    % Deleta explicitamente o objeto cliente do ecossistema do MATLAB
    % Isso força o encerramento do Socket TCP a nível de sistema operacional
    delete(tcpObj); 
    fprintf('[CLEANUP] Porta liberada com sucesso no NodeRed!\n');
catch
    fprintf('[CLEANUP] Erro ou conexão já estava fechada.\n');
end
end

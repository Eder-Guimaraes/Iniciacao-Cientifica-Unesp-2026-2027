function temperature_client_nodeLTR701_mqtt()
clear
clc

d = daq("ni");

% Add Channels
ch1 = addinput(d,"Dev5","ai0","Voltage");
ch1.TerminalConfig = "SingleEnded"; %sinal do SENSOR 2

addoutput(d,"Dev5","ao0","Voltage"); %vai para o ACTUATOR 2

addoutput(d,"Dev5","ao1","Voltage"); %vai para o ACTUATOR 1

d.Rate = 100; %frequência de amostragem

% MATLAB Wi-Fi Cliente Node mqtt com Fechamento Limpo
clear client;

node_ip = "tcp://192.168.0.100"; 
node_port = 1883;
node_client_id = "matlab-pi";

fprintf("Tentando se conectar ao servidor Node-RED em %s:%d...\n", node_ip, node_port);
client = mqttclient(node_ip, Port=node_port,ClientID=node_client_id);
fprintf("Conectado com sucesso!\n");

%tópicos do Node-RED para comunicação
subscribe(client,"teste/PI");
subscribe(client,"teste/PI/comando");
subscribe(client,"teste/PI/setpoint");

% =========================================================================
% CONFIGURAÇÃO DO FECHAMENTO LIMPO (onCleanup)
% =========================================================================
% Criamos um objeto que será destruído automaticamente quando o script parar.
% Quando destruído, ele executa a função anônima que limpa a conexão.
cleanupObj = onCleanup(@() limparConexao(client,d));
% =========================================================================

% Variáveis locais de controle
systemStatus = "OFF";
setpoint = 30.0;
Ts = 1/d.Rate;%0.05; % Taxa desejada (20Hz)
tau = 0.012732395447352;
a0 = 1.0 + (2.0*tau/Ts);
a1 = 1.0 - (2.0*tau/Ts);
xf0 = 0.0;
yf0 = 0.0;
Kp = 0.8;
Ki = 0.3;
I = 0.0;
sample_cont = 0;

fprintf("Loop de controle iniciado. Pressione Ctrl+C para interromper com segurança.\n\n");

while true
    tic; 
    Dev5_1 = read(d);
    temp_V = Dev5_1.Dev5_ai0;
    % Substitua a equação abaixo pela equação que converte o sinal da temperatura de Volts
    % para graus Celsius
    temp_C = 10.0*temp_V;
    % filtro passa-baixas
    xf1 = xf0;
    xf0 = temp_C;
    yf1 = yf0;
    yf0 = (xf0+xf1-(a1*yf1))/a0; %y0 é o sinal filtrado de temperatura em graus Celsius
    currentTemp = yf0;

    erro = setpoint - yf0;
    % 1. Executa a física do loop
    if strcmp(systemStatus, "ON")
        % Controlador PI com integrador de Euler
        I = I + (erro*Ki*Ts);
        sinal_controle = (Kp*erro) + I;
        % saturação do sinal de controle
        if sinal_controle > 9.5
            sinal_controle = 9.5;
        end
        if sinal_controle < 0.0
            sinal_controle = 0.0;
        end
        sinal_ventilador = 2.5;
    else
        I = 0.0;
        sinal_controle = 0.0;
        sinal_ventilador = 0.0;
    end
    
    write(d,[sinal_controle sinal_ventilador]);%envia referência para o kit
    sample_cont = sample_cont + 1;
    if sample_cont >= 100
        % 2. Envia os dados para o Node-RED
        payload = sprintf('{"setpoint":%.2f,"temperatura":%.2f,"erro":%.2f}', setpoint,currentTemp,erro);
        
        write(client, "teste/PI", payload);
    
        % 3. Verifica se há resposta do Node-RED
        response0 = read(client, "Topic","teste/PI/comando"); %lê o tópico do status
        if ~isempty(response0)
            systemStatus = response0.Data;
        end
        response = read(client,"Topic","teste/PI/setpoint"); %lê o tópico do setpoint
        if ~isempty(response)
            setpoint = str2double(response.Data);
        end
        sample_cont = 0;
    end

    fprintf("Status: %s | Target: %.1f | Temp: %.2f°C\n", systemStatus, setpoint, currentTemp);

    % Compensa o tempo gasto na rede para manter os 20Hz cravados
    tempoGasto = toc;
    if tempoGasto < Ts
        pause(Ts - tempoGasto); 
    end
end
end
% =========================================================================
% FUNÇÃO DE LIMPEZA
% =========================================================================
function limparConexao(tcpObj,d)
fprintf('\n[CLEANUP] Interrupção detectada! Fechando conexão TCP de forma limpa...\n');
try
    % Reset DC Output
    dcOutput = 0;
    write(d,[dcOutput dcOutput]);
    % Clean Up
    clear d

    % Deleta explicitamente o objeto cliente do ecossistema do MATLAB
    % Isso força o encerramento do Socket TCP a nível de sistema operacional
    delete(tcpObj); 
    fprintf('[CLEANUP] Porta liberada com sucesso no Node.js!\n');
catch
    fprintf('[CLEANUP] Erro ou conexão já estava fechada.\n');
end
end
